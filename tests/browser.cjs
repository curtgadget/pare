// Isolated browser/bridge tests; never sends a message to a real chat.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {chromium} = require(process.env.PARE_PLAYWRIGHT_MODULE || 'playwright-core');
const root = path.resolve(__dirname, '..');
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'pare-browser-'));
const hostCSS = '<style>:root{--font-size-base:16px;--foreground:#222;--muted-foreground:#555;--destructive:#a00}body{font:16px system-ui;margin:16px}button,input,textarea{font:inherit}.form-control{box-sizing:border-box}table{border-collapse:collapse}td,th{text-align:left;vertical-align:top;padding:8px}pre{white-space:pre-wrap}button{padding:8px}p,h1,h2{margin:0}</style>';

function build(name, surface='chatgpt') {
  const dest = path.join(scratch, `${name}-${surface}.html`);
  execFileSync('python3', [path.join(root,'scripts/build_page.py'),path.join(root,`examples/${name}.json`),dest,'--surface',surface]);
  return fs.readFileSync(dest,'utf8');
}

(async () => {
  const browser = await chromium.launch({headless:true, ...(process.env.PARE_BROWSER_EXECUTABLE ? {executablePath:process.env.PARE_BROWSER_EXECUTABLE} : {})});
  try {
    const page = await browser.newPage();
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    const decisions=build('decisions'), preview=build('preview'), today=build('today');
    async function show(html, state=null, mode='success') {
      await page.goto('about:blank');
      await page.evaluate(({state,mode})=>{
        window.calls=[];window.saved=[];
        window.openai={widgetState:state ? {modelContent:state} : null,
          setWidgetState:async value=>{window.saved.push(value);},
          sendFollowUpMessage:async value=>{
            window.calls.push(value);
            if(mode==='reject')throw Error('bridge rejected');
            if(mode==='pending')await new Promise(resolve=>{window.release=resolve;});
          }};
      },{state,mode});
      await page.setContent(hostCSS+html);
    }
    async function chooseAll() {
      for (const f of await page.locator('fieldset').all()) await f.locator('input[type=radio]').first().check();
    }
    await show(decisions);await chooseAll();
    const first=page.locator('fieldset').first();
    await first.locator('input[value=other]').check();
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.equal(await page.evaluate(()=>window.calls.length),0,'Other requires text');
    await first.locator('textarea').fill('Keep my wording “exactly” 🌱');
    await page.locator('.p-row input').first().check();
    const saved=await page.evaluate(()=>window.saved.at(-1).modelContent);
    await show(decisions,saved);
    assert.equal(await first.locator('textarea').inputValue(),'Keep my wording “exactly” 🌱');
    assert.equal(await first.locator('input[value=other]').isChecked(),true);
    assert.equal(await page.locator('.p-row input').first().isChecked(),true);
    assert.equal(await page.evaluate(()=>window.saved.length),0,'Restoring does not write state');
    await first.locator('textarea').fill('New edit');
    await page.evaluate(state=>window.dispatchEvent(new CustomEvent('openai:set_globals',{detail:{globals:{widgetState:{modelContent:state}}}})),saved);
    assert.equal(await first.locator('textarea').inputValue(),'New edit','Late state cannot overwrite current typing');
    await show(decisions,{...saved,pageKey:'older-revision'});
    assert.equal(await first.locator('textarea').inputValue(),'','Stale page choices are ignored');
    await show(decisions,saved,'pending');
    await page.getByRole('button',{name:'Send my answers'}).evaluate(b=>{b.click();b.click();});
    assert.equal(await page.evaluate(()=>window.calls.length),1,'Double submit is suppressed');
    assert.equal(await page.getByRole('button',{name:'Send my answers'}).isDisabled(),true);
    await page.evaluate(()=>window.release());
    await page.getByText('Your answer is ready to send to this chat.').waitFor();
    await show(decisions,saved,'reject');
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.match(await page.getByRole('textbox',{name:'Your answers',exact:true}).inputValue(),/Keep my wording/);
    assert.equal(await page.getByRole('button',{name:'Send my answers'}).isDisabled(),false);
    await page.evaluate(()=>{window.openai.sendFollowUpMessage=async value=>window.calls.push(value);});
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.equal(await page.evaluate(()=>window.calls.length),2,'Rejected send can be retried');
    // Today opens the decision page; its note comes back with the answers, through both chat bridges.
    await show(decisions);
    assert.equal(await page.locator('#pare-today').evaluate(el=>el.tagName),'SECTION','Today is not a fieldset');
    assert.equal(await page.evaluate(()=>!!(document.getElementById('pare-today').compareDocumentPosition(document.querySelector('fieldset'))&Node.DOCUMENT_POSITION_FOLLOWING)),true,'Today comes before the decisions');
    assert.equal(await page.locator('#pare-today .p-prob').count(),3);
    assert.match(await page.locator('#pare-today').innerText(),/Answered by question 2/);
    assert.match(await page.locator('#pare-today').innerText(),/Not in this run: /);
    assert.match(await page.locator('#pare-today').innerText(),/Not checked\./);
    assert.match(await page.locator('fieldset').first().innerText(),/Answers problem 2/);
    await chooseAll();
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.doesNotMatch(await page.evaluate(()=>window.calls[0].prompt),/Today note:/,'An empty note sends no line');
    await page.getByRole('textbox',{name:'Anything wrong or missing in this picture?'}).fill('Step 2 only runs on phones');
    const todaySaved=await page.evaluate(()=>window.saved.at(-1).modelContent);
    assert.equal(todaySaved.todayNote,'Step 2 only runs on phones');
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.match(await page.evaluate(()=>window.calls[1].prompt),/\nToday note: Step 2 only runs on phones\n/);
    await show(decisions,todaySaved);
    assert.equal(await page.getByRole('textbox',{name:'Anything wrong or missing in this picture?'}).inputValue(),'Step 2 only runs on phones','The note is restored');
    await show(build('decisions','default'));
    await page.evaluate(()=>{window.openai=undefined;window.sendPrompt=value=>window.calls.push({prompt:value});});
    await chooseAll();
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.doesNotMatch(await page.evaluate(()=>window.calls[0].prompt),/Today note:/);
    await page.getByRole('textbox',{name:'Anything wrong or missing in this picture?'}).fill('The tour can be skipped');
    await page.getByRole('button',{name:'Send my answers'}).click();
    assert.match(await page.evaluate(()=>window.calls[1].prompt),/\nToday note: The tour can be skipped\n/,'Claude bridge carries the note');
    // The today page alone: the picture and nothing to press or type into.
    await show(today);
    assert.equal(await page.locator('#pare-today .p-prob').count(),3);
    assert.equal(await page.locator('button,textarea,input').count(),0,'The today page has no controls');
    assert.equal(await page.locator('.p-dealt').count(),0,'The today page says nothing about decisions');
    await show(preview);
    await page.getByRole('button',{name:'Change this first',exact:true}).click();
    await page.getByRole('button',{name:'Send this change',exact:true}).click();
    assert.equal(await page.evaluate(()=>window.calls.length),0,'Change requires a note');
    await page.locator('#pare-change-note').fill('Keep phase 3 held');
    await page.getByRole('button',{name:'Send this change',exact:true}).click();
    assert.match(await page.evaluate(()=>window.calls[0].prompt),/Answer: change first/);
    await page.locator('.p-save input').uncheck();
    await page.getByRole('button',{name:'Go ahead and build',exact:true}).click();
    assert.match(await page.evaluate(()=>window.calls[1].prompt),/Save plan files: no/);
    await page.evaluate(()=>{window.openai=undefined;});
    await page.getByRole('button',{name:'Go ahead and build',exact:true}).click();
    assert.match(await page.getByRole('textbox',{name:'Your answers',exact:true}).inputValue(),/Answer: go ahead/);
    await show(build('preview','default'));
    await page.evaluate(()=>{window.openai=undefined;window.sendPrompt=value=>window.calls.push({prompt:value});});
    await page.getByRole('button',{name:'Go ahead and build',exact:true}).click();
    assert.match(await page.evaluate(()=>window.calls[0].prompt),/Answer: go ahead/,'Claude bridge remains functional');
    const plan=path.join(scratch,'plan.md'),state=path.join(scratch,'run.json'),handoff=path.join(scratch,'handoff.json'),html=path.join(scratch,'handoff.html');
    fs.writeFileSync(plan,'Approved plan');
    execFileSync('python3',[path.join(root,'scripts/run_state.py'),'init',state,'--phases','2','--repository','example/repo']);
    execFileSync('python3',[path.join(root,'scripts/run_state.py'),'handoff',state,'--phase','1','--page',handoff]);
    execFileSync('python3',[path.join(root,'scripts/build_page.py'),handoff,html,'--surface','chatgpt']);
    await show(fs.readFileSync(html,'utf8'));
    assert.equal(await page.evaluate(()=>window.calls.length),0,'Handoff never dispatches on render');
    await page.getByRole('button',{name:'Start phase 1 in a fresh chat'}).click();
    assert.match(await page.evaluate(()=>window.calls[0].prompt),/Request: Start phase 1 in a fresh chat/);
    for (const [name,content] of [['preview',preview],['decisions',decisions],['today',today],['look',build('look')],['handoff',fs.readFileSync(html,'utf8')]]) {
      await show(content);
      if(name==='handoff')await page.locator('summary').click();
      for(const width of [320,360,736]) {
        await page.setViewportSize({width,height:1000});
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,`${name} overflow at ${width}`);
        await page.screenshot({path:path.join(scratch,`${name}-${width}.png`),fullPage:true});
      }
    }
    assert.deepEqual(errors,[]);
    console.log(`Browser checks passed; screenshots in ${scratch}`);
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
