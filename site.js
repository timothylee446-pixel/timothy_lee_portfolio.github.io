(function(){
var root=document.documentElement;

// Draft mode: placeholders for missing files and [bracketed] notes show when previewing locally or with ?drafts in the URL.
// On the live site they stay hidden so visitors only see finished content.
var drafts=/[?&]drafts\b/.test(location.search)||location.protocol==='file:'||/^(localhost|127\.0\.0\.1)$/.test(location.hostname);
if(drafts) root.classList.add('show-drafts');

// Shows a labeled placeholder when an image or video file has not been added yet.
function missing(el){
  var fig=el.closest('figure');
  if(el.dataset.pending){
    var p=document.createElement('div');
    p.className='missing pending';
    p.innerHTML='<span class="pending-icon" aria-hidden="true"></span><strong></strong>';
    p.querySelector('strong').textContent=el.dataset.pending;
    if(drafts) p.appendChild(document.createTextNode('Add file: '+el.dataset.name));
    el.replaceWith(p);
    return;
  }
  if(!drafts){
    if(fig){ fig.hidden=true; var g=fig.parentElement; if(g.classList.contains('gallery')&&!g.querySelector('figure:not([hidden])')) g.hidden=true; }
    else el.hidden=true;
    return;
  }
  var d=document.createElement('div');
  d.className='missing';
  d.innerHTML='<strong>Image coming soon</strong>';
  d.appendChild(document.createTextNode('Add file: '+el.dataset.name));
  el.replaceWith(d);
}
document.querySelectorAll('img[data-name]').forEach(function(img){
  img.addEventListener('error',function(){missing(img)});
  if(img.complete && img.naturalWidth===0) missing(img);
});
document.querySelectorAll('video[data-name]').forEach(function(v){
  v.addEventListener('error',function(){missing(v)});
});

// Looping product clips stay still for visitors who prefer reduced motion.
if(matchMedia('(prefers-reduced-motion: reduce)').matches){
  document.querySelectorAll('.loop video').forEach(function(v){ v.removeAttribute('autoplay'); v.pause(); v.controls=true; });
}

// Card thumbnails fall back to the plain panel behind them.
document.querySelectorAll('img[data-thumb]').forEach(function(img){
  function gone(){ img.remove(); }
  img.addEventListener('error',gone);
  if(img.complete && img.naturalWidth===0) gone();
});

// Highlight the current section in the table of contents.
var tocLinks=[].slice.call(document.querySelectorAll('.toc a'));
if(tocLinks.length && 'IntersectionObserver' in window){
  var heads=tocLinks.map(function(a){ return document.getElementById(a.hash.slice(1)); });
  function setActive(){
    var cur=0;
    heads.forEach(function(h,i){ if(h && h.getBoundingClientRect().top<innerHeight*.35) cur=i; });
    tocLinks.forEach(function(a,i){ a.classList.toggle('active',i===cur); });
  }
  addEventListener('scroll',function(){ requestAnimationFrame(setActive); },{passive:true});
  setActive();
}

// Lightbox for figures on case-study pages.
var imgs=function(){ return [].slice.call(document.querySelectorAll('.prose figure:not([hidden]) img, .cover img')).filter(function(i){ return i.isConnected && i.naturalWidth>0; }); };
if(document.querySelector('.prose') && window.HTMLDialogElement){
  var dlg=document.createElement('dialog'); dlg.className='lb'; dlg.setAttribute('aria-label','Image viewer');
  dlg.innerHTML='<div class="lb-in"><img alt=""><p></p><span class="lb-count"></span></div>'+
    '<button class="lb-close" aria-label="Close">✕</button><button class="lb-prev" aria-label="Previous image">←</button><button class="lb-next" aria-label="Next image">→</button>';
  document.body.appendChild(dlg);
  var big=dlg.querySelector('img'), cap=dlg.querySelector('p'), count=dlg.querySelector('.lb-count'), list=[], idx=0;
  function show(i){
    idx=(i+list.length)%list.length;
    var src=list[idx], fc=src.closest('figure').querySelector('figcaption');
    big.src=src.currentSrc||src.src; big.alt=src.alt;
    cap.textContent=fc?fc.textContent:''; cap.hidden=!fc;
    count.textContent=(idx+1)+' / '+list.length;
    var multi=list.length>1;
    dlg.querySelector('.lb-prev').hidden=!multi; dlg.querySelector('.lb-next').hidden=!multi;
  }
  document.addEventListener('click',function(e){
    var t=e.target;
    if(t.tagName==='IMG' && t.closest('.prose figure, .cover')){
      list=imgs(); var i=list.indexOf(t); if(i<0) return;
      show(i); dlg.showModal();
    }
  });
  dlg.addEventListener('click',function(e){
    if(e.target.closest('.lb-close')||e.target===dlg||e.target.classList.contains('lb-in')) dlg.close();
    else if(e.target.closest('.lb-prev')) show(idx-1);
    else if(e.target.closest('.lb-next')) show(idx+1);
  });
  dlg.addEventListener('keydown',function(e){
    if(e.key==='ArrowLeft') show(idx-1);
    if(e.key==='ArrowRight') show(idx+1);
  });
}

// Side-project pictures load lazily, then all at once as their section comes near, so the swap on hover is instant.
var peek=document.querySelector('[data-peek]');
if(peek && 'IntersectionObserver' in window){
  var po=new IntersectionObserver(function(es){ if(es.some(function(e){return e.isIntersecting;})){ po.disconnect();
    peek.querySelectorAll('img[loading="lazy"]').forEach(function(i){ i.loading='eager'; }); } },{rootMargin:'800px 0px'});
  po.observe(peek);
}

// Projects ring: the section pins while you scroll through it, and the scroll turns the ring one card at a time.
// Reduced motion or no script: the cards stay a plain grid.
(function(){
  var sec=document.querySelector('.ring-sec'); if(!sec) return;
  if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var ring=sec.querySelector('.ring'), stage=sec.querySelector('.ring-stage'), cards=[].slice.call(sec.querySelectorAll('.ring-card'));
  var n=cards.length, countEl=sec.querySelector('[data-ring-i]'); if(!n) return;
  sec.classList.add('ring-on');
  function size(){
    var h=stage.clientHeight, phone=innerWidth<640, cw, ch;
    if(phone){ cw=Math.max(200,Math.min(innerWidth*0.84,(h-190)/0.75)); ch=cw*0.75+190; }
    else { // wide card, photo beside the text, as big as the screen allows
      cw=Math.min(innerWidth*0.66,1120,(h-40)/0.56); ch=cw*0.56; }
    sec.style.setProperty('--cw',cw+'px'); sec.style.setProperty('--ch',ch+'px');
  }
  function span(){ return Math.max(1, sec.offsetHeight-innerHeight); }
  function top(){ return sec.getBoundingClientRect().top+scrollY; }
  // each card holds still for the middle half of its stretch of scroll, then turns to the next
  function target(){
    var p=Math.min(1,Math.max(0,(scrollY-top())/span()))*(n-1), f=Math.floor(p), t=p-f;
    t=Math.min(1,Math.max(0,(t-0.25)/0.5)); t=t*t*(3-2*t);
    return Math.min(n-1,f+t);
  }
  var cur=target(), front=-1, run=false;
  function draw(){
    var t=target(); cur+=(t-cur)*0.14; if(Math.abs(t-cur)<0.001) cur=t;
    ring.style.setProperty('--a',(-cur*360/n)+'deg');
    var fi=Math.round(cur);
    cards.forEach(function(c,i){ var d=Math.abs(i-cur); c.style.opacity=d<0.5?1:Math.max(0.25,1-d*0.4); });
    if(fi!==front){ front=fi; cards.forEach(function(c,i){ c.classList.toggle('is-front',i===fi); c.querySelector('a').tabIndex=0; });
      if(countEl) countEl.textContent=fi+1; }
    if(run) requestAnimationFrame(draw);
  }
  function go(i){ i=Math.max(0,Math.min(n-1,i)); scrollTo({top:top()+span()*i/(n-1)+1, behavior:'smooth'}); }
  sec.querySelectorAll('[data-ring-step]').forEach(function(b){ b.addEventListener('click',function(){ go(front+(+b.dataset.ringStep)); }); });
  cards.forEach(function(c,i){ c.querySelector('a').addEventListener('focus',function(){ if(i!==front) go(i); }); });
  size(); addEventListener('resize',size);
  new IntersectionObserver(function(es){ var on=es[0].isIntersecting; if(on&&!run){ run=true; requestAnimationFrame(draw); } else if(!on) run=false; }).observe(sec);
  draw();
})();
})();
