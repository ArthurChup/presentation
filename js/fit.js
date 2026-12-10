/* Boîtes de texte de taille fixe (sans data-fit="grow") : réduit la taille de police tant que le texte déborde de sa boîte, comme dans l'éditeur */
(function(){
function fit(sec){
  if(!sec) return;
  sec.querySelectorAll('p[style*="height"]:not([data-fit]),h1[style*="height"]:not([data-fit]),h2[style*="height"]:not([data-fit])').forEach(el=>{
    if(el.dataset.fitDone) return;
    const hasH=/(^|;)\s*height\s*:/.test(el.getAttribute('style')||'');
    let fs=parseFloat(getComputedStyle(el).fontSize), n=0;
    const over=()=>el.scrollWidth>el.clientWidth+1||(hasH&&el.scrollHeight>el.clientHeight+1);
    while(over()&&fs>12&&n<200){fs-=1;el.style.fontSize=fs+'px';n++;}
    el.dataset.fitDone='1';
  });
}
window.addEventListener('load',()=>{ if(!window.Reveal) return;
  const go=e=>fit(e.currentSlide); Reveal.on('ready',go); Reveal.on('slidechanged',go);
  if(Reveal.isReady()) fit(Reveal.getCurrentSlide()); });
})();
