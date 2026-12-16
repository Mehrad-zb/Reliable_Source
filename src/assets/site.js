(function(){
  var d=document, anim=d.documentElement.classList.contains('anim');
  var head=d.querySelector('header.site'), hero=d.getElementById('hero');
  var mb=d.querySelector('.menu-btn'), nav=d.getElementById('nav');
  // light / dark theme: the visitor's choice is remembered on this device
  var tb=d.querySelector('[data-theme]');
  if(tb){var setT=function(l){d.documentElement.classList.toggle('light',l);tb.setAttribute('aria-label',l?'Switch to the dark theme':'Switch to the light theme');tb.setAttribute('aria-pressed',l?'true':'false');};
    setT(d.documentElement.classList.contains('light'));
    tb.addEventListener('click',function(){var l=!d.documentElement.classList.contains('light');setT(l);try{localStorage.setItem('rs-theme',l?'light':'dark');}catch(e){}window.dispatchEvent(new Event('resize'));});}
  if(mb)mb.addEventListener('click',function(){var o=nav.classList.toggle('open');mb.setAttribute('aria-expanded',o?'true':'false');mb.textContent=o?'Close':'Menu';if(o)head.classList.add('solid');});

  if(anim){
    d.querySelectorAll('[data-split]').forEach(function(el){
      var i=0;
      function wrap(node,parent){
        if(node.nodeType===3){
          node.textContent.split(/(\s+)/).forEach(function(t){
            if(!t)return;
            if(/^\s+$/.test(t)){parent.appendChild(d.createTextNode(' '));return;}
            var w=d.createElement('span');w.className='w';
            var s=d.createElement('span');s.textContent=t;s.style.setProperty('--i',i++);
            w.appendChild(s);parent.appendChild(w);
          });
        }else{
          var c=node.cloneNode(false);parent.appendChild(c);
          Array.prototype.slice.call(node.childNodes).forEach(function(n){wrap(n,c);});
        }
      }
      var kids=Array.prototype.slice.call(el.childNodes);el.textContent='';
      kids.forEach(function(n){wrap(n,el);});
    });
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.12,rootMargin:'0px 0px -5% 0px'});
    d.querySelectorAll('[data-split]:not([data-load]),.rv,.rule').forEach(function(el){io.observe(el);});
    requestAnimationFrame(function(){setTimeout(function(){d.querySelectorAll('[data-load]').forEach(function(h){h.classList.add('in');});},120);});
  }

  if(!hero&&head){head.classList.add('always');}

  // photo slider: auto-advances, pauses on hover/focus/hidden tab, swipe + buttons
  d.querySelectorAll('.slider').forEach(function(sl){
    var slides=sl.querySelectorAll('.slide'), n=slides.length, i=0, bar=sl.querySelector('.bar i'), count=sl.querySelector('.count');
    var delay=+sl.dataset.auto||4500, t0=performance.now(), paused=false, auto=anim, seen=false;
    function show(k){
      slides[i].classList.remove('on'); i=(k+n)%n; slides[i].classList.add('on');
      var im=slides[(i+1)%n].querySelector('img[data-src]'); if(im){im.src=im.dataset.src;if(im.dataset.srcset)im.srcset=im.dataset.srcset;im.removeAttribute('data-src');}
      if(count)count.textContent=('0'+(i+1)).slice(-2)+' / '+('0'+n).slice(-2);
      t0=performance.now();
    }
    sl.querySelector('.prev').addEventListener('click',function(){show(i-1);});
    sl.querySelector('.next').addEventListener('click',function(){show(i+1);});
    sl.addEventListener('mouseenter',function(){paused=true;});
    sl.addEventListener('mouseleave',function(){paused=false;t0=performance.now();});
    sl.addEventListener('focusin',function(){paused=true;});
    sl.addEventListener('focusout',function(){paused=false;t0=performance.now();});
    var sx=null;
    sl.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;},{passive:true});
    sl.addEventListener('touchend',function(e){if(sx===null)return;var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40)show(i+(dx<0?1:-1));sx=null;},{passive:true});
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){seen=es[0].isIntersecting;if(seen)t0=performance.now();},{threshold:.3}).observe(sl);else seen=true;
    show(0);
    (function tick(now){
      if(auto&&seen&&!paused&&!d.hidden){var p=(now-t0)/delay;if(bar)bar.style.width=Math.min(100,p*100)+'%';if(p>=1)show(i+1);}
      requestAnimationFrame(tick);
    })(performance.now());
  });

  // simple forms (contact / estimate request)
  d.querySelectorAll('form[data-api]').forEach(function(f){
    var born=Date.now();
    f.addEventListener('submit',function(e){
      e.preventDefault();
      var msg=f.querySelector('.msg'), btn=f.querySelector('button[type=submit]'), data={t:Date.now()-born,page:location.pathname};
      new FormData(f).forEach(function(v,k){data[k]=v;});
      if(f.dataset.extra&&window[f.dataset.extra])data.estimate=window[f.dataset.extra]();
      btn.disabled=true;msg.className='msg';
      fetch(f.dataset.api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
        .then(function(r){return r.json();})
        .then(function(j){if(j.ok){msg.className='msg ok';msg.textContent=f.dataset.ok||'Thank you. We will be in touch shortly.';f.reset();}else{msg.className='msg err';msg.textContent=j.error||'Something went wrong. Please call us instead.';}})
        .catch(function(){msg.className='msg err';msg.textContent='Could not send right now. Please call 289-233-7221.';})
        .then(function(){btn.disabled=false;});
    });
  });

  window.RS={head:head,hero:hero,nav:nav,anim:anim};
  // anonymous page-view count for the admin dashboard (no cookies)
  if(window.top===window)try{fetch('/api/hit.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({p:location.pathname,r:document.referrer}),keepalive:true}).catch(function(){});}catch(e){}
})();
