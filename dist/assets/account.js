(function(){
  'use strict';
  var root=document.getElementById('account'); if(!root)return;
  var csrf=null, user=null, t0=Date.now(), mailFailed=false;
  function h(sel,attrs,kids){var p=sel.split('.'),e=document.createElement(p[0]||'div');if(p.length>1)e.className=p.slice(1).join(' ');
    if(attrs!=null&&(typeof attrs!=='object'||Array.isArray(attrs)||attrs.nodeType)){kids=attrs;attrs=null;}
    for(var k in attrs||{}){if(k.slice(0,2)==='on')e.addEventListener(k.slice(2),attrs[k]);else if(attrs[k]===true)e.setAttribute(k,'');else if(attrs[k]!==false&&attrs[k]!=null)e.setAttribute(k,attrs[k]);}
    [].concat(kids==null?[]:kids).forEach(function(c){if(c!=null&&c!==false)e.appendChild(c.nodeType?c:document.createTextNode(String(c)));});return e;}
  function api(a,body){var o={credentials:'same-origin',cache:'no-store',headers:{}};if(body){o.method='POST';o.headers['Content-Type']='application/json';if(csrf)o.headers['X-CSRF']=csrf;o.body=JSON.stringify(body);}
    return fetch('/api/account.php?a='+a,o).then(function(r){return r.json().catch(function(){return{ok:false,error:'The server did not answer properly.'};});},function(){return{ok:false,error:'No connection. Check your internet and try again.'};});}
  function field(label,input,hint){return h('label.f',[h('span',label),input,hint?h('small',hint):null]);}
  function inp(name,type,attrs){var a={name:name,type:type||'text'};for(var k in attrs||{})a[k]=attrs[k];return h('input',a);}
  function form(kids,action,extra,done){var f=h('form.acct-form',{novalidate:false},kids.concat([h('p.msg',{role:'alert'})]));
    f.addEventListener('submit',function(ev){ev.preventDefault();var d={},m=f.querySelector('.msg'),b=f.querySelector('button[type=submit]');m.textContent='';[].forEach.call(f.elements,function(el){if(el.name)d[el.name]=el.type==='checkbox'?el.checked:el.value;});
      var x=typeof extra==='function'?extra(d):extra;if(x===false)return;for(var k in x||{})d[k]=x[k];b.disabled=true;
      api(action,d).then(function(j){b.disabled=false;if(!j.ok){m.textContent=j.error||'Something went wrong.';return;}done(j,d);});});return f;}
  function money(v){return 'CA$'+Number(v||0).toLocaleString('en-CA',{minimumFractionDigits:2,maximumFractionDigits:2});}
  function day(s){if(!s)return '—';var d=new Date(s+'T12:00:00');return isNaN(d)?'—':d.toLocaleDateString('en-CA',{month:'short',day:'numeric',year:'numeric'});}
  function show(){root.replaceChildren.apply(root,[].slice.call(arguments).filter(Boolean));}
  var STATUS={sent:'Open',partial:'Partly paid',overdue:'Overdue',paid:'Paid','void':'Cancelled',accepted:'Accepted',declined:'Declined',invoiced:'Invoiced',expired:'Expired'};

  function signedOut(tab,note){
    var tabs=h('div.acct-tabs',{role:'tablist'},[['in','Sign in'],['up','Create account']].map(function(t){return h('button'+(tab===t[0]?'.on':''),{type:'button',role:'tab','aria-selected':tab===t[0]?'true':'false',onclick:function(){signedOut(t[0]);}},t[1]);}));
    var f;
    if(tab==='up')f=form([field('Your name',inp('name','text',{required:true,autocomplete:'name'})),field('Email',inp('email','email',{required:true,autocomplete:'email'})),field('Phone',inp('phone','tel',{autocomplete:'tel'}),'Optional'),
      field('Password',inp('password','password',{required:true,minlength:8,autocomplete:'new-password'}),'At least 8 characters, with letters and numbers.'),
      h('label.chk',[inp('marketing','checkbox'),h('span','Email me promotions and seasonal plumbing reminders. You can turn this off at any time.')]),
      h('input',{type:'text',name:'website',tabindex:'-1',autocomplete:'off','aria-hidden':'true',class:'hp'}),
      h('button.btn.btn-dark',{type:'submit'},'Create account')],'register',function(){return{t:Date.now()-t0};},function(j){mailFailed=j.mail===false;boot();});
    else if(tab==='forgot')f=form([h('p','Enter your email. If it has an account, we will send a 6-digit code.'),field('Email',inp('email','email',{required:true,autocomplete:'email'})),h('button.btn.btn-dark',{type:'submit'},'Send code')],'forgot',null,function(j,d){signedOut('reset',d.email);});
    else if(tab==='reset')f=form([h('p','Check your email for the code, then choose a new password.'),field('Email',inp('email','email',{required:true,value:note||'',autocomplete:'email'})),field('6-digit code',inp('code','text',{required:true,inputmode:'numeric',pattern:'[0-9]{6}',maxlength:6,autocomplete:'one-time-code'})),field('New password',inp('password','password',{required:true,minlength:8,autocomplete:'new-password'}),'At least 8 characters, with letters and numbers.'),h('button.btn.btn-dark',{type:'submit'},'Save new password')],'reset',null,function(){boot();});
    else f=form([field('Email',inp('email','email',{required:true,autocomplete:'username'})),field('Password',inp('password','password',{required:true,autocomplete:'current-password'})),h('button.btn.btn-dark',{type:'submit'},'Sign in'),h('button.linkbtn',{type:'button',onclick:function(){signedOut('forgot');}},'Forgot password?')],'login',null,function(){boot();});
    show(h('div.acct-card',[tab==='in'||tab==='up'?tabs:h('button.linkbtn',{type:'button',onclick:function(){signedOut('in');}},'← Back to sign in'),f]),
      h('div.acct-side',[h('h2','With an account you can'),h('ul.ticks',[h('li','See your quotes and invoices in one place'),h('li','Print them or save them as PDF'),h('li','See current promotions for customers')])]));
  }
  function verifyBox(note){
    var f=form([field('6-digit code',inp('code','text',{required:true,inputmode:'numeric',pattern:'[0-9]{6}',maxlength:6,autocomplete:'one-time-code'})),h('button.btn.btn-dark',{type:'submit'},'Confirm email')],'verify',null,function(){boot();});
    return h('div.acct-card.warn',[h('h2','Confirm your email'),h('p',note||('We sent a 6-digit code to '+user.email+'. Enter it here to see your quotes and invoices.')),f,
      h('button.linkbtn',{type:'button',onclick:function(){var b=this;api('resend',{}).then(function(j){b.textContent=j.ok?(j.mail===false?'The email could not be sent. Please call us.':'A new code is on its way. Check spam too.'):j.error;});}},'Send the code again')]);
  }
  function dashboard(note){
    api('data').then(function(j){
      if(!j.ok)return signedOut('in');
      var quotes=j.docs.filter(function(d){return d.kind==='quote';}),invs=j.docs.filter(function(d){return d.kind==='invoice';});
      function table(list,inv){return list.length?h('div.acct-scroll',[h('table.acct-table',[h('thead',[h('tr',[h('th','Number'),h('th','For'),h('th','Date'),h('th',inv?'Due':'Valid until'),h('th.r','Total'),inv?h('th.r','Balance'):null,h('th','Status'),h('th','')])]),
        h('tbody',list.map(function(d){return h('tr',[h('td',[h('b','#'+d.number)]),h('td',d.title||'—'),h('td',day(d.date)),h('td',day(d.due)),h('td.r',money(d.total)),inv?h('td.r',money(d.balance)):null,h('td',[h('span.tag.'+d.status,STATUS[d.status]||d.status)]),h('td',[h('a.btn.btn-dark.sm',{href:d.link,target:'_blank',rel:'noopener'},'View / PDF')])]);}))])]):h('p.empty','Nothing here yet.');}
      var prefs=form([field('Name',inp('name','text',{required:true,value:user.name})),field('Phone',inp('phone','tel',{value:user.phone})),h('label.chk',[inp('marketing','checkbox',{checked:user.marketing}),h('span','Email me promotions and seasonal plumbing reminders.')]),h('button.btn.btn-dark',{type:'submit'},'Save')],'prefs',null,function(){boot('Saved.');});
      var pw=form([field('Current password',inp('current','password',{required:true,autocomplete:'current-password'})),field('New password',inp('new','password',{required:true,minlength:8,autocomplete:'new-password'}),'At least 8 characters, with letters and numbers.'),h('button.btn.btn-dark',{type:'submit'},'Change password')],'password',null,function(){boot('Password changed.');});
      show(h('div.acct-main',[
        h('div.acct-head',[h('div',[h('h2','Hello, '+user.name.split(' ')[0]),h('p',user.email)]),h('button.btn.btn-line.sm',{type:'button',onclick:function(){api('logout',{}).then(function(){csrf=null;boot();});}},'Sign out')]),
        note?h('p.acct-note',{role:'status'},note):null,
        user.verified?null:verifyBox(mailFailed?'We could not send the confirmation email to '+user.email+'. Call us at 289-233-7221 and we will confirm your account, or try “Send the code again”.':null),
        j.promos.length?h('section.acct-sec',[h('h3','Promotions for you'),h('div.promos',j.promos.map(function(p){return h('div.promo',[h('b',p.title),p.text?h('p',p.text):null,p.code?h('p.code',['Code: ',h('strong',p.code)]):null,p.ends?h('small','Until '+day(p.ends)):null]);}))]):null,
        user.verified?h('section.acct-sec',[h('h3','Your invoices'),table(invs,true)]):null,
        user.verified?h('section.acct-sec',[h('h3','Your quotes'),table(quotes,false)]):null,
        user.verified&&!j.docs.length?h('p.empty','Quotes and invoices sent to '+user.email+' will show up here.'):null,
        h('section.acct-sec.two',[h('div',[h('h3','Your details'),prefs]),h('div',[h('h3','Password'),pw])])]));
    });
  }
  function boot(note){api('me').then(function(j){if(!j.ok){show(h('p.empty',j.error));return;}user=j.user;csrf=j.csrf;if(user)dashboard(note);else signedOut('in');});}
  boot();
})();
