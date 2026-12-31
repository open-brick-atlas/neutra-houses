// The two HTML editions work on their own. An explicit URL takes precedence.
(()=>{
 const url=new URL(location.href), here=document.documentElement.lang;
 const calc=/\/(?:scale|massstab)\.html$/.test(url.pathname);
 const files=calc?{de:'massstab.html',en:'scale.html'}:{de:'index.html',en:'en.html'};
 const valid=s=>s==='de'||s==='en';
 const language=url.searchParams.get('lang');
 const pref=()=>{try{return localStorage.getItem('atlas.language')}catch{return null}};
 const remember=lang=>{try{localStorage.setItem('atlas.language',lang)}catch{}};
 const written=valid(language)?language:here==='en'?'en':null;
 const browser=(navigator.languages||[navigator.language]).map(s=>s.split('-')[0].toLowerCase()).find(valid);
 const saved=pref();
 const lang=written||(valid(saved)?saved:browser||'en');
 if(valid(language))remember(language);
 if(lang!==here){
   const dest=new URL(files[lang],url);
   dest.search=url.search;dest.hash=url.hash;
   location.replace(dest);
   return;
 }
 function update(){
   for(const a of document.querySelectorAll('a[data-lang]')){
     const choice=a.dataset.lang;
     const dest=new URL(files[choice],location.href);
     dest.search=location.search;dest.hash=location.hash;
     dest.searchParams.set('lang',choice);
     a.href=dest.href;
     a.onclick=()=>remember(choice);
   }
 }
 document.addEventListener('DOMContentLoaded',update);
 window.addEventListener('hashchange',update);
 window.addEventListener('atlasview',update);
})();
