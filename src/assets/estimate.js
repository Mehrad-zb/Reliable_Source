(function(){
  var d=document, root=d.getElementById('estimator'); if(!root)return;
  var P=null, state={service:null,option:null,addons:{},qty:1,timing:'standard',property:'house',first:false}, step=0;
  var panels=root.querySelectorAll('.est-panel'), tabs=root.querySelectorAll('.est-steps li');
  var $=function(s){return root.querySelector(s);};
  function money(n){return '$'+Math.round(n).toLocaleString('en-CA');}
  function el(tag,cls,html){var e=d.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;return e;}
  function svc(){return P.services.filter(function(s){return s.id===state.service;})[0];}

  function go(n){
    step=n;
    panels.forEach(function(p,i){p.classList.toggle('on',i===n);});
    tabs.forEach(function(t,i){t.classList.toggle('on',i===n);t.classList.toggle('done',i<n);});
    if(n===1)renderDetails();
    update();
    var top=root.getBoundingClientRect().top+window.pageYOffset-90; if(window.pageYOffset>top)window.scrollTo(0,top);
  }

  function renderServices(){
    var box=$('#est-services'); box.innerHTML='';
    P.services.forEach(function(s){
      var l=el('label','opt'); l.innerHTML='<input type="radio" name="service" value="'+s.id+'"><span>'+s.name+'<small>'+s.blurb+'</small></span>';
      l.querySelector('input').addEventListener('change',function(){state.service=s.id;state.option=null;state.addons={};state.qty=1;update();});
      if(state.service===s.id)l.querySelector('input').checked=true;
      box.appendChild(l);
    });
  }

  function renderDetails(){
    var s=svc(), box=$('#est-details'); box.innerHTML='';
    $('#est-q').textContent=s.question;
    var o=el('div','opts one');
    s.options.forEach(function(op){
      var l=el('label','opt'); l.innerHTML='<input type="radio" name="option" value="'+op.id+'"><span>'+op.label+(op.hint?'<small>'+op.hint+'</small>':'')+'</span>';
      var inp=l.querySelector('input'); if(state.option===op.id)inp.checked=true;
      inp.addEventListener('change',function(){state.option=op.id;update();renderQty();});
      o.appendChild(l);
    });
    box.appendChild(o);
    var q=el('div',''); q.id='est-qty'; box.appendChild(q); renderQty();
    if(s.addons&&s.addons.length){
      box.appendChild(el('div','est-sub','Anything else?'));
      var a=el('div','opts one');
      s.addons.forEach(function(ad){
        var l=el('label','opt check'); l.innerHTML='<input type="checkbox" value="'+ad.id+'"><span>'+ad.label+'</span>';
        var inp=l.querySelector('input'); inp.checked=!!state.addons[ad.id];
        inp.addEventListener('change',function(){state.addons[ad.id]=inp.checked;update();});
        a.appendChild(l);
      });
      box.appendChild(a);
    }
    if(s.note){box.appendChild(el('p','note','<br>'+s.note));}
  }
  function renderQty(){
    var s=svc(), q=$('#est-qty'); if(!q)return; q.innerHTML='';
    var op=s.options.filter(function(o){return o.id===state.option;})[0];
    if(!op||!op.per)return;
    var w=el('div','qty','<span>'+op.per+'</span><button type="button" aria-label="Fewer">−</button><output>'+state.qty+'</output><button type="button" aria-label="More">+</button>');
    var b=w.querySelectorAll('button'), out=w.querySelector('output');
    b[0].addEventListener('click',function(){state.qty=Math.max(1,state.qty-1);out.textContent=state.qty;update();});
    b[1].addEventListener('click',function(){state.qty=Math.min(20,state.qty+1);out.textContent=state.qty;update();});
    q.appendChild(w);
  }

  function calc(){
    var s=state.service&&svc(), lines=[], min=0, max=0, quoteOnly=false;
    if(!s)return null;
    var op=s.options.filter(function(o){return o.id===state.option;})[0];
    if(op){
      if(op.quote){quoteOnly=true;lines.push([op.label,'Custom quote']);}
      else{var k=op.per?state.qty:1;min+=op.min*k;max+=op.max*k;lines.push([op.label+(k>1?' × '+k:''),money(op.min*k)+' – '+money(op.max*k)]);}
    }
    (s.addons||[]).forEach(function(ad){if(state.addons[ad.id]){min+=ad.min;max+=ad.max;lines.push([ad.short||ad.label,ad.max?money(ad.min)+' – '+money(ad.max):'Included']);}});
    if(state.first&&max>0){var d1=min*P.fees.firstTimeLabourDiscount,d2=max*P.fees.firstTimeLabourDiscount;min-=d1;max-=d2;lines.push(['First-time customer, 10% off labour (approx.)','− '+money(d1)+' – '+money(d2)]);}
    if(s.diagnosis!==false){min+=P.fees.diagnosis;max+=P.fees.diagnosis;lines.push(['Diagnosis fee',money(P.fees.diagnosis)]);}
    if(state.timing==='after'){min+=P.fees.afterHours;max+=P.fees.afterHours;lines.push(['After-hours fee',money(P.fees.afterHours)]);}
    return {service:s.name,option:op&&op.label,lines:lines,min:min,max:max,quoteOnly:quoteOnly,ready:!!op};
  }
  window.RS_ESTIMATE=function(){var c=calc();return c?{service:c.service,option:c.option,qty:state.qty,timing:state.timing,property:state.property,firstTime:state.first,range:c.quoteOnly?'custom quote':money(c.min)+' - '+money(c.max),lines:c.lines}:null;};

  function update(){
    var c=calc(), r=$('#sum-range'), ul=$('#sum-lines'), t=$('#sum-title');
    $('#next-0').disabled=!state.service;
    $('#next-1').disabled=!(c&&c.ready);
    if(!c||!c.ready){t.textContent=c?c.service:'Your estimate';r.innerHTML='—<small>Choose a service and a few details to see a price range.</small>';ul.innerHTML='';return;}
    t.textContent=c.service;
    r.innerHTML=c.quoteOnly?'Custom quote<small>This job is priced from your drawings. Send your details and we will reply within one business day.</small>':money(c.min)+' – '+money(c.max)+'<small>Estimated range, before HST. The final price is confirmed on site before any work starts.</small>';
    ul.innerHTML='';c.lines.forEach(function(l){var li=el('li','');li.innerHTML='<span>'+l[0]+'</span><span>'+l[1]+'</span>';ul.appendChild(li);});
  }

  root.querySelectorAll('[data-go]').forEach(function(b){b.addEventListener('click',function(){go(+b.dataset.go);});});
  root.querySelectorAll('input[name=timing]').forEach(function(i){i.addEventListener('change',function(){state.timing=i.value;update();});});
  root.querySelectorAll('input[name=property]').forEach(function(i){i.addEventListener('change',function(){state.property=i.value;update();});});
  $('#first-time').addEventListener('change',function(e){state.first=e.target.checked;update();});

  fetch('/assets/prices.json').then(function(r){return r.json();}).then(function(j){
    P=j;
    var q=new URLSearchParams(location.search).get('service');
    if(q&&P.services.some(function(s){return s.id===q;})){state.service=q;}
    renderServices(); update();
    if(state.service)go(1);
  }).catch(function(){$('#est-services').innerHTML='<p>The estimator could not load. Please call 289-233-7221 for a price.</p>';});
})();
