(function(){
  var root=document.getElementById('pare'),data;
  var sending=false;
  try{data=JSON.parse(document.getElementById('pare-data').textContent)}catch(e){data=null}
  function h(tag,props){
    var el=document.createElement(tag),i,k;
    if(props)for(k in props){if(k==='html')el.innerHTML=props[k];else if(k==='text')el.textContent=props[k];else if(k==='cls')el.className=props[k];else el.setAttribute(k,props[k])}
    for(i=2;i<arguments.length;i++)if(arguments[i])el.appendChild(arguments[i]);
    return el;
  }
  function list(items,fn){var ul=h('ul');items.forEach(function(x){ul.appendChild(h('li',{text:fn?fn(x):x}))});return ul}
  function count(n,one,many){return n+' '+(n===1?one:many)}
  function icon(path){return '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+path+'"/></svg>'}
  var DOWN='M8 3v10M4 9l4 4 4-4',RIGHT='M3 8h10M9 4l4 4-4 4';
  if(!data||(!data.decisions&&!data.phases&&!data.handoff&&!data.steps)){root.appendChild(h('p',{cls:'p-muted',text:'Nothing was loaded into this page.'}));return}
  async function deliver(text,out,title){
    if(sending)return;
    sending=true;
    var controls=Array.from(root.querySelectorAll('button,input,textarea'));
    var disabled=controls.map(function(c){var was=c.disabled;c.disabled=true;return was});
    out.textContent='';out.setAttribute('aria-live','polite');
    var status=h('p',{cls:'p-muted',text:'Preparing your answer…'});out.appendChild(status);
    try{
      if(window.openai&&typeof window.openai.sendFollowUpMessage==='function'){
        await window.openai.sendFollowUpMessage({prompt:text,title:title});
        status.textContent='Your answer is ready to send to this chat.';
      }else if(typeof window.sendPrompt==='function'){
        await window.sendPrompt(text);status.textContent='Sent to the chat.';
      }else{throw new Error('No chat bridge')}
    }catch(e){
      status.textContent='Copy this answer into the chat, or retry the button.';
      var box=h('textarea',{readonly:'readonly','aria-label':'Your answers'});
      box.value=text;out.appendChild(box);box.focus();box.select();
      if(navigator.clipboard&&navigator.clipboard.writeText){
        try{await navigator.clipboard.writeText(text);status.textContent='Copied. Paste it into the chat.'}catch(ignore){}
      }
    }finally{controls.forEach(function(c,i){c.disabled=disabled[i]});sending=false}
  }
  if(data.handoff&&!data.phases){
    var next=data.handoff,output=h('div',{cls:'p-out'});
    root.appendChild(h('h2',{text:data.title}));
    root.appendChild(h('p',{text:'Phase '+next.phase+' · Model: '+next.model}));
    root.appendChild(h('p',{text:'Merge: '+next.merge+' · Release: '+next.release}));
    root.appendChild(h('p',{text:'Starts a fresh chat for this phase. Merging and releasing require their own authorization.'}));
    root.appendChild(h('details',null,h('summary',{text:'Review the handoff'}),h('pre',null,h('code',{text:next.prompt}))));
    var start=h('button',{type:'button',text:'Start phase '+next.phase+' in a fresh chat'});
    start.addEventListener('click',function(){deliver('Pare handoff: '+data.title+'\nRequest: Start phase '+next.phase+' in a fresh chat.\n'+next.prompt,output,'Start phase '+next.phase)});
    root.appendChild(start);root.appendChild(output);return;
  }
  var isPlan=!!data.phases,isToday=!data.decisions&&!isPlan&&!!data.steps;
  var decisions=data.decisions||(data.check&&data.check.calls)||[];
  if(document.title==='Pare'&&data.title)document.title=data.title;
  root.appendChild(h('h1',{text:data.title||'Pare'}));
  var lead=data.intro||data.summary;
  if(lead)root.appendChild(h('p',{cls:isPlan?'p-lead':'p-muted',text:lead}));
  var act=null,todayNote=null;
  function and(ns){return ns.length<2?String(ns[0]):ns.slice(0,-1).join(', ')+' and '+ns[ns.length-1]}

  // Today: the look's record, steps in order with each numbered problem under its step.
  // On a decision page each problem also says where it is dealt with, and a note box ends it.
  var rec=isToday?data:(!isPlan&&data.today&&typeof data.today==='object'?data.today:null);
  if(rec&&Array.isArray(rec.steps)){
    var onPage=!isToday,problems=Array.isArray(rec.problems)?rec.problems:[],dealt={};
    if(onPage){
      decisions.forEach(function(d,n){(d.answers||[]).forEach(function(a){(dealt[a]=dealt[a]||{q:[]}).q.push(n+1)})});
      (data.decided||[]).forEach(function(m){(m.answers||[]).forEach(function(a){(dealt[a]=dealt[a]||{q:[]}).mine=true})});
      (data.notInRun||[]).forEach(function(x){(dealt[x.problem]=dealt[x.problem]||{q:[]}).out=x.why});
    }
    function where(n){
      var w=dealt[n],parts=[];if(!w)return '';
      if(w.q.length)parts.push('Answered by '+(w.q.length===1?'question ':'questions ')+and(w.q));
      if(w.mine)parts.push('Decided for you, below');
      if(w.out)parts.push('Not in this run: '+w.out);
      return parts.join(' · ');
    }
    var sec=h('section',{cls:'p-today',id:'pare-today','aria-labelledby':'pare-today-h'});
    sec.appendChild(h('h2',{id:'pare-today-h',text:'Today'}));
    sec.appendChild(h('p',{cls:'p-muted',text:'How it works now, with the problems numbered worst first.'}));
    if(rec.picture)sec.appendChild(h('p',{cls:'p-detail',text:'Picture '+rec.picture+', above this page'}));
    var steps=h('ol',{cls:'p-steps'});
    rec.steps.forEach(function(s){
      var mine=problems.filter(function(p){return p.step===s.id});
      var li=h('li',{cls:mine.length?'p-step p-hurt':'p-step'},h('span',{cls:'p-label',text:s.label}));
      if(s.note)li.appendChild(h('p',{cls:'p-detail',text:s.note}));
      if(mine.length){
        var ul=h('ul',{cls:'p-probs'});
        mine.forEach(function(p){
          var body=h('div',null,h('p',{cls:'p-what',text:p.what}));
          var ev=h('p',{cls:'p-detail',text:'Evidence: '+p.evidence});
          if(p.checked===false)ev.appendChild(h('span',{cls:'p-unchecked',text:' Not checked.'}));
          body.appendChild(ev);
          var w=onPage?where(p.n):'';
          if(w)body.appendChild(h('p',{cls:'p-dealt',text:w}));
          ul.appendChild(h('li',{cls:'p-prob'},h('span',{cls:'p-pn','aria-label':'Problem '+p.n,text:String(p.n)}),body));
        });
        li.appendChild(ul);
      }
      steps.appendChild(li);
    });
    sec.appendChild(steps);
    if(onPage){
      todayNote=h('textarea',{id:'pare-today-note',rows:'2',placeholder:'For example: step 3 only runs for people who turned on sync'});
      sec.appendChild(h('div',{cls:'p-tnote'},h('label',{for:'pare-today-note',text:'Anything wrong or missing in this picture?'}),todayNote));
    }
    root.appendChild(sec);
  }
  if(isToday)return;
  function answersLine(a,tag){return Array.isArray(a)&&a.length?h(tag||'p',{cls:'p-ans',text:(a.length===1?'Answers problem ':'Answers problems ')+and(a)}):null}

  if(isPlan){
    act=h('section',{cls:'p-act',id:'pare-act'});
    if(decisions.length){
      var jump=h('button',{type:'button',cls:'p-jump'},h('span',{text:count(decisions.length,'question needs','questions need')+' your answer'}),h('span',{html:icon(DOWN)}));
      jump.addEventListener('click',function(){
        act.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});
        var first=act.querySelector('input[type=radio]:checked')||act.querySelector('input[type=radio]');
        if(first)first.focus({preventScroll:true});
      });
      root.appendChild(jump);
    }

    var TAG={new:'New',changed:'Changed',moved:'Moved',removed:'Removed'};
    var today=data.today||[],after=data.after||[],rows=Math.max(today.length,after.length);
    if(rows){
      root.appendChild(h('h2',{text:'What changes'}));
      if(data.change)root.appendChild(h('p',{cls:'p-headline',text:data.change}));
      var both=today.length&&after.length,head=h('tr');
      if(today.length)head.appendChild(h('th',{scope:'col',text:'Today'}));
      if(both)head.appendChild(h('th',{cls:'p-arrow'}));
      if(after.length)head.appendChild(h('th',{scope:'col',text:'After this build'}));
      var body=h('tbody');
      function cell(s){
        var td=h('td',{cls:s&&(s.change==='removed'||s.change==='moved')?'p-gone':''});
        if(!s)return td;
        td.appendChild(h('div',{cls:'p-name'},h('span',{cls:'p-label',text:s.label}),TAG[s.change]?h('span',{cls:'p-chip',text:TAG[s.change]}):null));
        if(s.visual)td.appendChild(h('div',{cls:'p-visual',html:s.visual}));
        if(s.note)td.appendChild(h('p',{cls:'p-detail',text:s.note}));
        if(s.problem)td.appendChild(h('p',{cls:'p-problem',text:'Problem: '+s.problem}));
        return td;
      }
      for(var i=0;i<rows;i++){
        var tr=h('tr');
        if(today.length)tr.appendChild(cell(today[i]));
        if(both)tr.appendChild(h('td',{cls:'p-arrow',html:icon(RIGHT)}));
        if(after.length)tr.appendChild(cell(after[i]));
        body.appendChild(tr);
      }
      root.appendChild(h('table',null,h('thead',null,head),body));
    }

    var SIZE={small:'Small',medium:'Medium',large:'Large'};
    root.appendChild(h('h2',{text:'The build, in '+count(data.phases.length,'phase','phases')}));
    var ol=h('ol',{cls:'p-phases'});
    data.phases.forEach(function(p,n){
      var more=(p.done&&p.done.length)||p.relies;
      var main=h('span',null,h('span',{cls:'p-label',text:p.name}));
      if(p.visual)main.appendChild(h('div',{cls:'p-visual',html:p.visual}));
      if(p.gets)main.appendChild(h('p',{cls:'p-detail',text:p.gets}));
      if(p.model)main.appendChild(h('p',{cls:'p-detail',text:'Suggested model: '+p.model}));
      var row=h(more?'summary':'div',{cls:'p-ph'},h('span',{cls:'p-num',text:String(n+1)}),main,SIZE[p.size]?h('span',{cls:'p-chip',text:SIZE[p.size]}):h('span'));
      var li=h('li');
      if(more){
        var box=h('div',{cls:'p-phmore'});
        if(p.done&&p.done.length){box.appendChild(h('p',{cls:'p-detail',text:'Done when'}));box.appendChild(list(p.done))}
        if(p.relies)box.appendChild(h('p',{cls:'p-detail',text:'Relies on: '+p.relies}));
        li.appendChild(h('details',null,row,box));
      }else li.appendChild(row);
      ol.appendChild(li);
    });
    root.appendChild(ol);

    var words=data.wording||[];
    if(words.length){
      root.appendChild(h('h2',{text:'Words people will see'}));
      var wl=h('ul');
      words.forEach(function(x){wl.appendChild(h('li',null,h('span',{cls:'p-muted',text:(x.where||'')+': '}),h('span',{text:x.text||''})))});
      root.appendChild(h('details',null,h('summary',{text:'Read all '+count(words.length,'piece','pieces')+' of wording'}),wl));
    }

    root.appendChild(h('h2',{text:'What the independent check found'}));
    var c=data.check;
    if(!c){root.appendChild(h('p',{cls:'p-muted',text:'Nobody outside this conversation has read the plan yet.'}))}
    else{
      if(c.verdict)root.appendChild(h('p',{text:c.verdict}));
      var fixed=c.fixed||[],skip=c.notDoing||[];
      if(fixed.length)root.appendChild(h('details',null,h('summary',{text:count(fixed.length,'thing','things')+' fixed in the plan'}),list(fixed)));
      if(skip.length)root.appendChild(h('details',null,h('summary',{text:count(skip.length,'thing','things')+' not being done, and why'}),list(skip,function(x){return x.what+(x.why?' '+x.why:'')})));
    }
    if(data.risks&&data.risks.length){root.appendChild(h('h2',{text:'Risks we are accepting'}));root.appendChild(list(data.risks))}

    if(decisions.length){
      act.appendChild(h('h2',{text:'Your call'}));
      act.appendChild(h('p',{cls:'p-muted',text:decisions.length===1?'One thing is left for you to decide. My pick is selected.':'These are left for you to decide. My picks are selected.'}));
    }
  }

  var cards=[],home=act||root;
  decisions.forEach(function(d,n){
    var pick=null;(d.options||[]).forEach(function(o){if(o.recommended)pick=o});
    var fs=h('fieldset',{id:'pare-'+d.id});
    fs.appendChild(h('legend',null,decisions.length>1?h('span',{cls:'p-num',text:String(n+1)}):null,h('span',{text:d.question})));
    if(!isPlan&&rec){var chip=answersLine(d.answers);if(chip)fs.appendChild(chip)}
    if(d.context)fs.appendChild(h('p',{cls:'p-ctx',text:d.context}));
    if(d.previously)fs.appendChild(h('p',{cls:'p-prev',text:'Decided before: '+d.previously}));
    if(d.visual)fs.appendChild(h('div',{cls:'p-visual',html:d.visual}));
    var opts=h('div',{cls:d.look?'p-opts p-look':'p-opts'});
    (d.options||[]).forEach(function(o){
      var input=h('input',{type:'radio',name:'pare-'+d.id,value:o.id});
      if(o.recommended)input.checked=true;
      var lab=h('label',{cls:'p-opt'},input,h('span',{cls:'p-name'},h('span',{cls:'p-label',text:o.label}),o.recommended?h('span',{cls:'p-badge',text:'My pick'}):null));
      if(o.visual)lab.appendChild(h('div',{cls:'p-visual',html:o.visual}));
      else if(o.picture)lab.appendChild(h('p',{cls:'p-detail',text:'Picture '+o.picture+', above this page'}));
      if(o.detail)lab.appendChild(h('p',{cls:'p-detail',text:o.detail}));
      if(o.recommended&&o.why)lab.appendChild(h('p',{cls:'p-why',text:'Why: '+o.why}));
      opts.appendChild(lab);
    });
    fs.appendChild(opts);
    var note=h('textarea',{rows:'1','aria-label':'Something else, or a note for: '+d.question,placeholder:'Say what instead, or add a note'});
    var other=h('input',{type:'radio',name:'pare-'+d.id,value:'other'});
    fs.appendChild(h('div',{cls:'p-else'},h('label',{cls:'p-opt'},other,h('span',{cls:'p-label',text:'Something else'})),note));
    var tag=h('p',{cls:'p-tag'}),err=h('p',{cls:'p-err',role:'alert'});
    fs.appendChild(tag);fs.appendChild(err);
    home.appendChild(fs);
    cards.push({d:d,pick:pick,fs:fs,note:note,tag:tag,err:err});
  });

  var reopen=[];
  if(data.decided&&data.decided.length){
    root.appendChild(h('h2',{text:'Decided for you'}));
    var hint=h('p',{cls:'p-muted',text:'Small choices I made so you would not have to. Tick any you want brought back to you.'});
    hint.style.marginBottom='10px';root.appendChild(hint);
    data.decided.forEach(function(m){
      var box=h('input',{type:'checkbox',value:m.id});
      var body=h('span',null,h('span',{text:m.what}),m.why?h('span',{cls:'p-muted',text:' '+m.why}):null,rec?answersLine(m.answers,'span'):null);
      root.appendChild(h('label',{cls:'p-row'},box,body));
      reopen.push({m:m,box:box});
    });
  }

  var sum=h('p',{'aria-live':'polite'}),out=h('div',{cls:'p-out'}),changeNote=null,changeErr=null,saveBox=null;
  if(isPlan){
    if(decisions.length)act.appendChild(h('hr'));
    act.appendChild(h('h2',{text:'Ready to build?'}));
    sum.className='p-recap';act.appendChild(sum);
    if(data.save){
      saveBox=h('input',{type:'checkbox'});saveBox.checked=true;
      act.appendChild(h('label',{cls:'p-row p-save'},saveBox,h('span',{text:data.save})));
    }
    var go=h('button',{type:'button',cls:'p-big',text:'Go ahead and build'});
    var change=h('button',{type:'button',cls:'p-ghost',text:'Change this first','aria-expanded':'false','aria-controls':'pare-change'});
    changeNote=h('textarea',{id:'pare-change-note',rows:'3',placeholder:'For example: phase 3 can wait until after launch'});
    changeErr=h('p',{cls:'p-err',role:'alert'});
    var send=h('button',{type:'button',text:'Send this change'});
    var panel=h('div',{cls:'p-change',id:'pare-change',hidden:'hidden'},h('label',{for:'pare-change-note',text:'What should change before building?'}),changeNote,send,changeErr);
    go.addEventListener('click',function(){submit('go ahead')});
    change.addEventListener('click',function(){
      var open=panel.hasAttribute('hidden');
      if(open)panel.removeAttribute('hidden');else panel.setAttribute('hidden','hidden');
      change.setAttribute('aria-expanded',String(open));
      if(open)changeNote.focus();
    });
    send.addEventListener('click',function(){submit('change first')});
    act.appendChild(go);act.appendChild(change);act.appendChild(panel);act.appendChild(out);
    root.appendChild(act);
  }else{
    sum.className='p-muted';
    var one=h('button',{type:'button',text:'Send my answers'});
    one.addEventListener('click',function(){submit(null)});
    root.appendChild(h('div',{cls:'p-foot'},sum,one,out));
  }

  function chosen(c){var el=c.fs.querySelector('input[type=radio]:checked');return el?el.value:null}
  function label(c,id){var r='';c.d.options.forEach(function(o){if(o.id===id)r=o.label});return r}
  function refresh(){
    var same=0,changed=0,open=0,picks=[];
    cards.forEach(function(c){
      var v=chosen(c);c.err.textContent='';
      if(!v){open++;c.tag.textContent=c.pick?'':'No pick from me on this one. It is yours to call.'}
      else if(c.pick&&v===c.pick.id){same++;c.tag.textContent=''}
      else{changed++;c.tag.textContent=c.pick?'You changed this from my pick ('+c.pick.label+').':''}
      if(v)picks.push(v==='other'?'something else, as in your note':label(c,v));
    });
    if(changeErr)changeErr.textContent='';
    var text;
    if(isPlan){
      text=count(data.phases.length,'phase','phases')+'.';
      if(picks.length)text+=' '+(picks.length===1?'Your call: ':'Your calls: ')+picks.join('; ')+'.';
      if(open)text+=' '+count(open,'question still needs','questions still need')+' your answer.';
    }else{
      var parts=[];
      if(same)parts.push(same+' as I suggested');
      if(changed)parts.push(changed+' decided by you');
      if(open)parts.push(open+' still to answer');
      text=count(cards.length,'decision','decisions')+(parts.length?': '+parts.join(', '):'')+'.';
    }
    sum.textContent=text;
  }
  var dirty=false;
  function snapshot(){
    return {pageKey:data._pare_page_key,choices:cards.map(function(c){return {id:c.d.id,value:chosen(c),note:c.note.value}}),
      reopen:reopen.filter(function(r){return r.box.checked}).map(function(r){return r.m.id}),
      save:saveBox?saveBox.checked:null,changeNote:changeNote?changeNote.value:'',todayNote:todayNote?todayNote.value:''};
  }
  function restore(state){
    if(dirty||!state||state.pageKey!==data._pare_page_key||!Array.isArray(state.choices))return;
    cards.forEach(function(c){
      var saved=state.choices.find(function(x){return x.id===c.d.id});if(!saved)return;
      Array.from(c.fs.querySelectorAll('input[type=radio]')).forEach(function(input){input.checked=input.value===saved.value});
      if(typeof saved.note==='string')c.note.value=saved.note;
    });
    reopen.forEach(function(r){r.box.checked=Array.isArray(state.reopen)&&state.reopen.includes(r.m.id)});
    if(saveBox&&typeof state.save==='boolean')saveBox.checked=state.save;
    if(changeNote&&typeof state.changeNote==='string')changeNote.value=state.changeNote;
    if(todayNote&&typeof state.todayNote==='string')todayNote.value=state.todayNote;
    refresh();
  }
  function persist(){
    var state=snapshot();
    if(!window.openai||typeof window.openai.setWidgetState!=='function')return;
    // Leave room for the wrapper within the host's 16 KiB limit.
    if(new TextEncoder().encode(JSON.stringify(state)).length>15000)return;
    try{Promise.resolve(window.openai.setWidgetState({modelContent:state,privateContent:null})).catch(function(){})}catch(e){}
  }
  function changed(){dirty=true;refresh();persist()}
  root.addEventListener('change',changed);root.addEventListener('input',changed);refresh();
  restore(window.openai&&window.openai.widgetState&&window.openai.widgetState.modelContent);
  window.addEventListener('openai:set_globals',function(e){restore(e.detail&&e.detail.globals&&e.detail.globals.widgetState&&e.detail.globals.widgetState.modelContent)});

  function submit(answer){
    if(sending)return;
    var bad=null,focus=null,lines=[(isPlan?'Pare plan: ':'Pare answers: ')+(data.title||'')];
    var note=answer==='change first'?changeNote.value.trim():'';
    if(answer)lines.push('Answer: '+answer);
    var told=todayNote?todayNote.value.trim():'';
    if(told)lines.push('Today note: '+told);
    cards.forEach(function(c){
      var v=chosen(c),n=c.note.value.trim(),line;
      if(!v){c.err.textContent='Choose an option first.';if(!bad){bad=c.fs;focus=c.fs.querySelector('input[type=radio]')}return}
      if(v==='other'){
        if(!n){c.err.textContent='Say what you want instead.';if(!bad){bad=c.fs;focus=c.note}return}
        line=c.d.id+' = other · note: '+n;
      }else{
        line=c.d.id+' = '+v+' · '+label(c,v);
        line+=!c.pick?' (no pick given)':v===c.pick.id?' (your pick)':' (changed from: '+c.pick.label+')';
        if(n)line+=' · note: '+n;
      }
      lines.push(line);
    });
    if(answer==='change first'&&!note){changeErr.textContent='Say what you want changed.';if(!bad){bad=changeNote;focus=changeNote}}
    if(bad){bad.scrollIntoView({behavior:'smooth',block:'center'});if(focus)focus.focus({preventScroll:true});return}
    var ids=reopen.filter(function(r){return r.box.checked}).map(function(r){return r.m.id+' ('+r.m.what+')'});
    if(ids.length)lines.push('Reopen: '+ids.join('; '));
    if(answer==='go ahead'&&saveBox)lines.push('Save plan files: '+(saveBox.checked?'yes':'no'));
    if(note)lines.push('Note: '+note);
    var text=lines.join('\n');
    deliver(text,out,isPlan?'Send plan decision':'Send Pare answers');
  }
})();
