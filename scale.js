(() => {
 const el=id=>document.getElementById(id);
 const input=el('scale'), presets=document.querySelectorAll('button[data-scale]');
 const locale=document.documentElement.lang;
 const fmt=(x,k=0,max=3)=>x.toLocaleString(locale,{minimumFractionDigits:k,maximumFractionDigits:max});
 const frame=el('frame');
 const {studs,plates,label}=frame.dataset;

 function draw(x,y,z){
  // Isometric projection. One plate course equals 0.4 stud pitches.
  const u=570/(x+y), v=u/Math.sqrt(3), h=z*.4*v*2;
  const p=(a,b,c=0)=>[43+u*(a+b),248+v*(a-b)-h*c];
  const A=p(0,0),B=p(x,0),C=p(x,y),D=p(0,y);
  const E=p(0,0,1),F=p(x,0,1),G=p(x,y,1),H=p(0,y,1);
  const line=(a,b)=>'M'+a+'L'+b;
  let grid='',ticks='';
  for(let i=1;i<x;i++)grid+=line(p(i,0),p(i,y));
  for(let i=1;i<y;i++)grid+=line(p(0,i),p(x,i));
  for(let i=1;i<z;i++)ticks+=line(p(x,y,i/z),p(x,y,i/z).map((q,j)=>q+(j?0:6)));
  frame.setAttribute('aria-label',label.replace('{x}',x).replace('{y}',y).replace('{z}',z));
  frame.innerHTML=`
  <g stroke="#1b5b51" stroke-width="2" fill="none">
    <polygon points="${A} ${B} ${C} ${D}" fill="#e2ece2" stroke="none"/>
    <path d="${grid}" opacity=".37" stroke-width=".8"/>
    <path d="M${A}L${D}L${C} ${line(D,H)}" stroke-dasharray="6 6" stroke-width="1.4"/>
    <path d="M${A}L${B}L${C}L${G}L${F}L${E}Z" fill="#629786" fill-opacity=".09"/>
    <path d="M${E}L${H}L${G} ${line(B,F)}"/>
    <path d="${ticks}" stroke-width="1"/>
  </g>
  <g stroke="var(--red)" fill="none">
    <path d="M${A}l-24 41.57 M${B}l-24 41.57 M${B}l24 41.57 M${C}l24 41.57 M${C}h46 M${G}h46"/>
    <path d="${line(A,B)}" transform="translate(-16 27.71)"/>
    <path d="${line(B,C)}" transform="translate(16 27.71)"/>
    <path d="${line(C,G)}" transform="translate(33 0)"/>
  </g>
  <g fill="var(--red)" text-anchor="middle" font-family="Arial" font-size="21">
    <text transform="translate(${p(x/2,0)}) rotate(30)" y="61">${x} ${studs}</text>
    <text transform="translate(${p(x,y/2)}) rotate(-30)" y="61">${y} ${studs}</text>
    <text transform="translate(${p(x,y,.5)}) translate(70 0) rotate(-90)">${z} ${plates}</text>
  </g>`;
 }
 function update(){
  const raw=input.value.trim().replace(',','.'), n=Number(raw);
  const valid=/^\d+(\.\d{1,3})?$/.test(raw)&&n>=10&&n<=250;
  input.setAttribute('aria-invalid',!valid);
  el('warning').textContent=valid?'':input.dataset.error;
  if(!valid)return;
  presets.forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.scale)===n));
  el('stud').textContent=fmt(n*8);
  el('plate').textContent=fmt(n*3.2,0,4);
  el('ratio').textContent='1 ∶ '+fmt(n);
  const counts=[];
  [804,677,126].forEach((inch,i)=>{
    // Tenths of a millimetre and thousandths of the denominator keep ties exact.
    const step=i===2?32:80, d=Math.round(n*1000), target=inch*254000;
    const count=Math.floor((target+step*d/2)/(step*d)), real=count*step;
    counts.push(count);
    const error=(real*d-target)/(10*d);
    const cells=el('results').rows[i].cells;
    cells[2].textContent=fmt(target/(10*d),3);
    cells[3].textContent=count+' '+(i===2?plates:studs);
    cells[4].textContent=fmt(real/10);
    cells[5].textContent=(error>0?'+':error<0?'−':'')+fmt(Math.abs(error),3);
  });
  draw(...counts);
 }
 presets.forEach(b=>b.onclick=()=>{input.value=fmt(Number(b.dataset.scale));update()});
 input.oninput=update;
 update();
 el('controls').hidden=false;
 el('diagram').hidden=false;
})();
