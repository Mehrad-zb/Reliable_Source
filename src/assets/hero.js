(function(){
  var d=document, R=window.RS||{}, head=R.head, hero=R.hero, nav=R.nav, anim=R.anim;
  if(!hero)return;
// scroll-scrubbed hero: the mascot video is drawn frame by frame on a canvas
  var cv=d.getElementById('reel'), ctx=cv.getContext('2d'), bar=d.querySelector('.rail i'), hint=d.querySelector('.hint'),
      sIntro=d.querySelector('.scene.intro'), sList=d.querySelector('.scene.list'), sLast=d.querySelector('.scene.last'),
      items=Array.prototype.slice.call(d.querySelectorAll('.svc-list li'));
  var N=%%COUNT%%, START=0, SRC=window.RS_FRAMES||null, imgs=[], shown=-1, want=0, introDone=false;
  // sharper 1600px frames when the canvas is drawn large (desktop, high-density phones); small set otherwise or on data saver
  var need=cv.getBoundingClientRect().width*Math.min(window.devicePixelRatio||1,2.5), saver=navigator.connection&&navigator.connection.saveData;
  var slow=navigator.connection&&/(^|-)(2g|3g)$/.test(navigator.connection.effectiveType||'');
  var HD=need>1050&&window.innerWidth>=1000&&!saver&&!slow, DIR=HD?'/hero-hd/f-':'/hero/f-';
  if(HD){cv.width=1600;cv.height=900;}
  ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
  function src(i){return SRC?SRC[i]:DIR+('00'+(i+1)).slice(-3)+'.webp';}
  function draw(i){
    var k=i; while(k>=0&&!(imgs[k]&&imgs[k].ok))k--;
    if(k<0||k===shown)return;
    ctx.drawImage(imgs[k],0,0,cv.width,cv.height);shown=k;
  }
  function load(i){
    if(i>=N)return;
    var im=new Image();im.decoding='async';
    im.onload=function(){im.ok=true;if(i<=want)draw(want);load(i+1);};
    im.onerror=function(){load(i+1);};
    im.src=src(i);imgs[i]=im;
  }
  function cl(v){return v<0?0:v>1?1:v}
  function seg(p,a,b){return cl((p-a)/(b-a))}
  function ez(t){return t*t*(3-2*t)}
  function show(el,o,ty){el.style.opacity=o;el.style.visibility=o<.01?'hidden':'visible';el.style.transform=window.innerHeight>window.innerWidth?'translate3d(0,'+(ty*.5)+'px,0)':'translate3d(0,calc(-50% + '+ty+'px),0)';}
  var ticking=false;
  function update(){
    ticking=false;
    var y=window.pageYOffset;
    head.classList.toggle('solid', y>hero.offsetHeight-90 || nav.classList.contains('open'));
    if(!anim)return;
    var total=hero.offsetHeight-window.innerHeight, p=cl(y/total);
    if(introDone){want=Math.round(START+(N-1-START)*seg(p,0,.84));draw(want);}
    bar.style.transform='scaleX('+p+')';
    hint.style.opacity=1-seg(p,0,.04);
    var o1=1-ez(seg(p,.06,.11)); show(sIntro,o1,-(1-o1)*50);
    var li=ez(seg(p,.11,.15)), lo=ez(seg(p,.80,.845)); show(sList,li*(1-lo),(1-li)*40-lo*50);
    var cur=-1;
    items.forEach(function(el,i){var on=p>=.135+i*.088;el.classList.toggle('on',on);if(on)cur=i;});
    items.forEach(function(el,i){el.classList.toggle('cur',i===cur);});
    var f=ez(seg(p,.85,.9)); show(sLast,f,(1-f)*50);
  }
  function req(){if(!ticking){ticking=true;requestAnimationFrame(update);}}
  window.addEventListener('scroll',req,{passive:true});
  window.addEventListener('resize',req);
  if(anim){
    load(0);
    // on load the wolf rises by itself, then scrolling takes over
    var t0=null;
    (function intro(ts){
      if(t0===null)t0=ts;
      var k=Math.min(START,Math.floor((ts-t0)/70));
      if(window.pageYOffset>4){introDone=true;update();return;}
      want=k;draw(k);
      if(k<START||shown<START)requestAnimationFrame(intro);else{introDone=true;update();}
    })(performance.now());
  }
  update();
})();
