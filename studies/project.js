// Same orthographic WebGL renderer as the comparison viewer, with local assembly coordinates.
const palette={15:'#fffdf4',28:'#d1bea1',72:'#51585a',70:'#845439',47:'#8eb7be',3:'#319499',378:'#8aab8e',99:'#d75525',98:'#cdcec6'}
;(()=>{
const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)]
const en=document.documentElement.lang==='en', tr=(a,b)=>en?b:a
const lang=Number(en), model=atlasModel, k=model.name==='kemper'
const choice=(selector,active)=>all(selector).forEach(el=>{
 if(el===active)el.setAttribute('aria-current','true')
 else el.removeAttribute('aria-current')
})
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(!!on))
const otherTab=e=>e.metaKey||e.ctrlKey||e.altKey||e.shiftKey
for(const link of all('.gardenChoice a'))link.onclick=e=>{
 if(otherTab(e))return
 e.preventDefault()
 const image=$('.garden img')
 image.src=link.href
 image.alt=link.dataset.alt
 choice('.gardenChoice a',link)
}
const dialog=$('#lightbox'),scroll=dialog.querySelector('.scroll'),large=$('#largeSheet')
let mag=1
function magnify(value){
 const x=(scroll.scrollLeft+scroll.clientWidth/2)/Math.max(1,scroll.scrollWidth)
 const y=(scroll.scrollTop+scroll.clientHeight/2)/Math.max(1,scroll.scrollHeight)
 mag=Math.max(1,Math.min(8,value))
 large.width=Math.floor(Math.min(scroll.clientWidth,1.5*scroll.clientHeight)*mag)
 large.style.marginTop=Math.max(0,(scroll.clientHeight-large.width/1.5)/2)+'px'
 scroll.scrollLeft=x*scroll.scrollWidth-scroll.clientWidth/2
 scroll.scrollTop=y*scroll.scrollHeight-scroll.clientHeight/2
 $('#larger').disabled=mag===8;$('#smaller').disabled=mag===1
}
function openDrawing(e){
 if(otherTab(e)||!dialog.showModal)return
 e.preventDefault()
 large.src=this.href||$('#sheet').src
 large.alt=this.querySelector('img')?.alt||$('#sheet').alt
 $('#boxTitle').textContent=large.alt
 dialog.showModal();magnify(scroll.clientWidth<600?2:1);scroll.scrollTo(0,0)
}
for(const el of all('#openSheet,#enlarge,.interiorSheet'))el.onclick=openDrawing
$('#smaller').onclick=()=>magnify(mag/Math.SQRT2)
$('#larger').onclick=()=>magnify(mag*Math.SQRT2)
$('#closeBox').onclick=()=>dialog.close()
for(const el of all('#sheets a,#variants a'))el.onclick=e=>{
 if(otherTab(e))return
 e.preventDefault()
 const isPlan=el.closest('#sheets')
 choice(isPlan?'#sheets a':'#variants a',el)
 const img=$(isPlan?'#sheet':'#elevationDrawing')
 img.src=el.href
 img.alt=isPlan?el.firstElementChild.textContent+' · '+el.lastElementChild.textContent:el.textContent
 if(isPlan){
  $('#sheetName').textContent=img.alt
  $('#svgFile').href=$('#openSheet').href=el.href
 }
}
let canvas=$('#stage canvas'),gpu=null
const query=new URLSearchParams(location.search)
if(!query.has('canvas')){
 try{gpu=makeRenderer(canvas)}catch(err){
   console.warn(err)
   const fallback=canvas.cloneNode()
   canvas.replaceWith(fallback);canvas=fallback
 }
}
const ctx=gpu?null:canvas.getContext('2d')
document.documentElement.dataset.renderer=gpu?'webgl':'canvas'
const step=$('#step'), cut=$('#cut'), lift=$('#lift')
const height=Math.max(...model.parts.map(p=>p[2]+p[5]))
const terrain=new Set(model.terrain.map(i=>model.parts[i]))
const siteHeight=Math.max(...Array.from(terrain,p=>p[2]+p[5]))
let showTerrain=true
cut.max=height
const modules=new Map(model.details.map(d=>[d.id,d]))
const course=$('#course')
const courses=[...new Set(model.parts.filter(p=>p[8]).map(p=>p[2]))].sort((a,b)=>a-b)
course.max=courses.length
const floors=new Map(model.levels.map((r,i)=>[r[0],i]))
let inside=true,plants=true,mode,detail,context,roof,labels,level,studs=!!gpu,angle,tilt,zoom,deck,pads,selected=null,hit=null
const keys=pieces=>new Set(pieces.map(p=>p.join()))
const interior=keys([...model.details.flatMap(d=>d.steps.flat()),...model.studySeat])
const contact=new Set()
for(const [x,y,z,w,d,,,,top] of model.parts)if(top){
 for(let i=x;i<x+w;i++)for(let j=y;j<y+d;j++)contact.add(i+128*j+16384*z)
}
function touches([x,y,z,w,d,h]){
 for(let i=x;i<x+w;i++)for(let j=y;j<y+d;j++)if(contact.has(i+128*j+16384*(z+h)))return true
 return false
}
const atRoof=keys(model.parts.filter(p=>!p[8]&&touches(p)))
function camera(){
 angle=k?-.54:.52;tilt=.43;zoom=1
 if(detail){angle=detail.front==='north'?2.63:.51;tilt=.55}
 if(mode==='entry')angle=k?3.53:-1.98
 if(mode==='south'||mode==='west'){angle=mode==='west'?Math.PI/2:0;tilt=0}
 if(level>=0||mode==='plan'||context||pads||mode==='base'){angle=0;tilt=Math.PI/2}
}
function selectView(next,number,locate=false){
 mode=next;detail=modules.get(mode);level=floors.get(mode)??-1;context=!!detail&&locate
 roof=mode!=='plan'&&level<0;labels=level>=0||mode==='plan'
 pads=false;deck=false;cut.disabled=false;lift.value=12;course.value=course.max
 if(mode==='garden'){inside=plants=showTerrain=true}
 if(mode==='terrain'){showTerrain=plants=true}
 cut.max=mode==='base'?3:mode==='terrain'?siteHeight:height
 cut.value=level>=0?model.levels[level][3]:(['cut','base','terrain'].includes(mode)&&number)||cut.max
 if(detail){
  step.max=detail.steps.length
  step.value=Math.max(1,Math.min(+step.max,number||+step.max))
 }
 camera();update()
}
function saveView(){
 if(location.protocol==='file:')return
 const url=new URL(location.href)
 for(const key of ['view','step','context'])url.searchParams.delete(key)
 if(mode!=='garden')url.searchParams.set('view',mode)
 if(['cut','base','terrain'].includes(mode))url.searchParams.set('cut',cut.value)
 else url.searchParams.delete('cut')
 if(detail)url.searchParams.set('step',step.value)
 if(context)url.searchParams.set('context',1)
 history.replaceState(null,'',url)
 window.dispatchEvent(new Event('atlasview'))
}
function update(){
 selected=null;$('#detail').hidden=true
 for(const el of all('[data-view]'))pressed(el,el.dataset.view===mode)
 const liftMode=mode==='lift'
 $('#buildSteps').hidden=!detail;$('#roofs').hidden=!liftMode
 $('#houseTools').hidden=!!detail||liftMode
 $('#floorTools').hidden=!!detail||liftMode||mode==='base'
 for(const id of ['roof','rooms','inside','plants','terrain'])$('#'+id).hidden=mode==='base'||mode==='terrain'
 $('#plants').disabled=!showTerrain
 $('#layers').hidden=!deck;$('#distance').hidden=deck||pads
 $('#studs').hidden=!gpu
 for(const [id,b] of Object.entries({roof,studs,plants:plants&&showTerrain,terrain:showTerrain,inside,rooms:labels,deck,pads,context}))pressed($('#'+id),b)
 if(detail){
  $('#stepTitle').textContent=step.value+' / '+step.max+' · '+detail.labels[+step.value-1][lang]
  $('#prev').disabled=step.value==='1';$('#next').disabled=step.value===step.max
 }
 saveView();draw()
}
const colors={3:['Dunkeltürkis','Dark turquoise'],15:['Weiß','White'],28:['Dunkelbeige','Dark tan'],47:['Transparent','Clear'],70:['Rotbraun','Reddish brown'],72:['Dunkelgrau','Dark grey'],378:['Sandgrün','Sand green']}
function inspect(part){
 selected=part||null
 $('#detail').hidden=!part
 if(part){
  const [x,y,z,w,d,h,col,id]=part
  $('#detail strong').textContent='LDraw '+id+' · '+colors[col][lang]
  $('#detail span').textContent=w+' × '+d+' · '+h+tr(' Platten',' plates')+' · XYZ '+[x,y,z].join(' / ')
 }
 draw()
}
// Keep controls and links current off screen, but defer the GPU work until
// the viewer approaches the viewport. The drawings remain usable without it.
let pendingFrame,nearby=!('IntersectionObserver' in window)
if(!nearby){
 const visibility=new IntersectionObserver(([entry])=>{
  nearby=entry.isIntersecting
  if(nearby)draw()
  else cancelAnimationFrame(pendingFrame)
 },{rootMargin:'400px 0px'})
 visibility.observe(canvas)
}
function draw(){
 const ratio=Math.min(2,devicePixelRatio),W=Math.round(canvas.clientWidth*ratio),H=Math.round(canvas.clientHeight*ratio)
 if(!W||!H)return
 if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
 const c=Math.cos(angle),s=Math.sin(angle),t=Math.sin(tilt),v=Math.cos(tilt)
 const isolated=detail&&!context
 const assembly=detail?.steps.flat()
 const shown=detail?.steps.slice(0,+step.value).flat()
 const accent=keys(context?shown:[])
 const complete=keys(context?assembly:[])
 const source=isolated?shown:model.parts.filter(p=>{
  if(mode==='terrain')return (terrain.has(p)||p[2]<3)&&p[2]+p[5]<=+cut.value
  if(context){
   // The top course of the cabinet and chimney extends beyond the plan cut.
   if(complete.has(p.join()))return accent.has(p.join())
   return p[2]<(k?18:42)&&!p[8]
  }
  if(mode==='lift')return pads?!p[8]:deck?p[8]&&p[2]<=courses[+course.value-1]:true
  if(terrain.has(p)&&(!showTerrain||(!plants&&p[6]===378)))return false
  if(!inside&&interior.has(p.join()))return false
  return p[2]+p[5]<=+cut.value&&(roof||!p[8])
 })
 const scene=isolated?assembly:model.parts
 const lower=[0,1,2].map(i=>Math.min(...scene.map(p=>p[i])))
 const [w,d,z]=lower.map((a,i)=>Math.max(...scene.map(p=>p[i]+p[i+3]))-a)
 const up=mode==='lift'&&!pads&&!deck?+lift.value:0
 const h=((mode==='terrain'?siteHeight:z)+up+.6)*.4
 const pieces=source.map(p=>{
  const [x,y,u,a,b,f,color,id,top]=p
  const mark=p===selected||accent.has(p.join())||pads&&atRoof.has(p.join())
  return [x-lower[0],y-lower[1],u-lower[2]+up*top,a,b,f,mark?99:context?98:color,id,top]
 })
 const scale=zoom*Math.min((W-2*Math.min(55*ratio,W*.12))/(w*Math.abs(c)+d*Math.abs(s)),H*.90/((w*Math.abs(s)+d*Math.abs(c))*t+h*v))
 const point=(x,y,u)=>[W/2+scale*((x-w/2)*c+(y-d/2)*s),H/2+scale*(((y-d/2)*c-(x-w/2)*s)*t-(u*.4-h/2)*v)]
 const compass=$('.compass')
 compass.hidden=!!isolated
 compass.style.top=(canvas.offsetTop+8)+'px'
 $('#north').setAttribute('transform','rotate('+(-angle*180/Math.PI)+')')
 const measure=$('#measure'),studsWide=[1,2,5,10,20,50].filter(n=>n*scale/ratio<Math.min(105,canvas.clientWidth*.3)).pop()
 measure.hidden=!studsWide
 if(studsWide){
  measure.style.top=(canvas.offsetTop+8)+'px'
  measure.firstElementChild.style.width=studsWide*scale/ratio+'px'
  measure.lastElementChild.textContent=studsWide<5?studsWide*40+' cm':studsWide*.4+' m'
 }
 cancelAnimationFrame(pendingFrame)
 if(nearby)pendingFrame=requestAnimationFrame(()=>{
 if(gpu){
  const key=[mode,context,step.value,studs,roof,cut.value,deck,course.value,pads,inside,plants,showTerrain,up,selected].join('|')
  gpu(pieces,key,w,d,h,c,s,t,v,scale,W,H,studs)
 }else{
  ctx.clearRect(0,0,W,H)
  const face=(pts,fill)=>{
   ctx.beginPath();for(const p of pts)ctx.lineTo(...p);ctx.closePath()
   ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle='#22393840';ctx.lineWidth=.48*ratio;ctx.stroke()
  }
  const depth=([x,y,,a,b])=>(y+b/2)*c-(x+a/2)*s
  for(const [x,y,u,a,b,f,col] of [...pieces].sort((a,b)=>a[2]+a[5]-b[2]-b[5]||depth(a)-depth(b))){
   const X=x+a,Y=y+b,Z=u+f,i=s>0?x:X,j=c>0?Y:y
   const base=palette[col],rgb=parseInt(base.slice(1),16)
   const dim=m=>'rgb('+[16,8,0].map(k=>Math.round(((rgb>>k)&255)*m)).join(',')+')'
   face([point(i,y,u),point(i,Y,u),point(i,Y,Z),point(i,y,Z)],dim(.69))
   face([point(x,j,u),point(X,j,u),point(X,j,Z),point(x,j,Z)],dim(.87))
   face([point(x,y,Z),point(X,y,Z),point(X,Y,Z),point(x,Y,Z)],base)
  }
 }
 })
 // Pick the nearest axis-aligned brick intersected by the orthographic ray.
 hit=(px,py)=>{
   const a=(px*ratio-W/2)/scale,b=(py*ratio-H/2)/scale
   const start=[w/2+c*a-s*t*b,d/2+s*a+c*t*b,h/2-v*b],dir=[-s*v,c*v,t]
   let front=-Infinity,result
   pieces.forEach((p,index)=>{
     let lo=-Infinity,hi=Infinity
     for(let i=0;i<3;i++){
       const unit=i===2?.4:1
       const x=p[i]*unit-start[i],X=x+p[i+3]*unit
       if(Math.abs(dir[i])<1e-8){if(x>0||X<0)return;continue}
       const A=x/dir[i],B=X/dir[i]
       lo=Math.max(lo,Math.min(A,B));hi=Math.min(hi,Math.max(A,B))
     }
     if(lo<=hi&&hi>front){result=source[index];front=hi}
   })
   return result
 }
 $('#pins').replaceChildren()
 if(labels&&!detail&&mode!=='base'&&mode!=='lift'){
   const index=level>=0?level:Math.max(0,model.levels.filter(l=>l[3]<=+cut.value).length-1)
   const boxes=[]
   for(const [x,y,text] of model.rooms[index]){
     const [a,b]=point(x,y,index?model.levels[index-1][3]+5:4)
     const el=document.createElement('span')
     el.textContent=text.split('|')[lang];el.style.left=a/ratio+'px';el.style.top=(canvas.offsetTop+b/ratio)+'px'
     $('#pins').append(el)
     const box=el.getBoundingClientRect(),area=canvas.getBoundingClientRect()
     if(box.left<area.left||box.right>area.right-36||box.bottom>area.bottom||box.top<area.top||
       boxes.some(r=>r.left<box.right&&r.right>box.left&&r.top<box.bottom&&r.bottom>box.top))el.remove()
     else boxes.push(box)
   }
 }
 const count=detail?shown.length:source.length
 $('#count').textContent=(detail?detail.title[lang]+' · ':'')+count.toLocaleString(en?'en-US':'de-DE')+tr(' Teile',' pieces')+
   (mode==='base'?' · '+cut.value+' / 3':mode==='lift'?pads?' · '+atRoof.size+tr(' Auflagerteile',' supports'):deck?' · '+course.value+' / '+course.max:' · '+up+tr(' Platten Hub',' plates lifted'):!detail?' · '+cut.value+' / '+cut.max+tr(' Platten',' plates'):'')
}
for(const el of all('[data-view]'))el.onclick=()=>selectView(el.dataset.view)
$('#showTerrain').onclick=e=>{
 if(otherTab(e))return
 e.preventDefault()
 selectView('terrain')
 location.hash='modell';$('#modell').scrollIntoView()
}
for(const el of all('[data-focus],[data-locate]'))el.onclick=e=>{
 if(otherTab(e))return
 e.preventDefault()
 selectView(el.dataset.focus||el.dataset.locate,el.dataset.focus?1:null,!!el.dataset.locate)
 location.hash='modell';$('#modell').scrollIntoView()
}
$('#roof').onclick=()=>{
 roof=!roof
 if(roof){cut.value=height;if(level>=0){level=-1;mode='plan'}}
 update()
}
$('#inside').onclick=()=>{inside=!inside;update()}
$('#plants').onclick=()=>{plants=!plants;update()}
$('#terrain').onclick=()=>{showTerrain=!showTerrain;update()}
course.oninput=update
for(const el of all('[data-roof]'))el.onclick=()=>{
 selectView('lift')
 if(el.dataset.roof==='deck'){course.value=1;$('#deck').click()}
 if(el.dataset.roof==='pads')$('#pads').click()
 location.hash='modell';$('#modell').scrollIntoView()
}
$('#studs').onclick=()=>{studs=!studs;update()}
$('#rooms').onclick=()=>{labels=!labels;update()}
$('#context').onclick=()=>{context=!context;camera();update()}
$('#deck').onclick=()=>{deck=!deck;pads=false;camera();update()}
$('#pads').onclick=()=>{pads=!pads;deck=false;camera();update()}
$('#prev').onclick=()=>{step.stepDown();update()}
$('#next').onclick=()=>{step.stepUp();update()}
$('#dismiss').onclick=()=>inspect(null)
$('#home').onclick=()=>selectView('garden')
step.oninput=update
lift.oninput=()=>{if(deck||pads){deck=pads=false;camera()}update()}
cut.oninput=()=>{if(mode!=='base'&&mode!=='terrain'){level=-1;mode='cut'}update()}
function size(m){zoom=Math.min(5,Math.max(.5,zoom*m));draw()}
$('#plus').onclick=()=>size(1.25)
$('#minus').onclick=()=>size(.8)
$('#expand').onclick=()=>{pressed($('#expand'),document.body.classList.toggle('big'));draw()}
let drag,span
const fingers=new Map()
function spacing(){
 const [a,b]=fingers.values()
 return Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))
}
canvas.onpointerdown=e=>{
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY})
 if(fingers.size===1)drag={x:e.clientX,y:e.clientY,a:angle,b:tilt}
 else{drag=null;span=spacing()}
 canvas.setPointerCapture(e.pointerId)
}
canvas.onpointermove=e=>{
 if(!fingers.has(e.pointerId))return
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY})
 if(fingers.size===2){const next=spacing();size(next/span);span=next;return}
 if(!drag)return
 const dx=e.clientX-drag.x,dy=e.clientY-drag.y
 if(Math.hypot(dx,dy)>4){drag.moved=true;angle=drag.a+dx/100;tilt=Math.max(0,Math.min(Math.PI/2,drag.b+dy/100));draw()}
}
canvas.onpointerup=e=>{if(drag&&!drag.moved){canvas.focus({preventScroll:true});const box=canvas.getBoundingClientRect();inspect(hit(e.clientX-box.left,e.clientY-box.top))}drag=null}
canvas.onlostpointercapture=canvas.onpointercancel=e=>{fingers.delete(e.pointerId);drag=null}
canvas.onkeydown=e=>{
 if(e.key==='Home')selectView('garden')
 else if(e.key==='+'||e.key==='-')size(e.key==='+'?1.25:.8)
 else if(e.key.startsWith('Arrow')){
   angle+=({ArrowLeft:-.15,ArrowRight:.15})[e.key]||0
   tilt=Math.min(Math.PI/2,Math.max(0,tilt+(({ArrowUp:.1,ArrowDown:-.1})[e.key]||0)));draw()
 }else return
 e.preventDefault()
}
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('big'))$('#expand').click()})
window.addEventListener('resize',()=>{if(dialog.open)magnify(mag);draw()})
const view=query.get('view')
const first=view==='cut'||all('[data-view]').some(el=>el.dataset.view===view)?view:'garden'
selectView(first,+query.get(['cut','base','terrain'].includes(first)?'cut':'step'),query.get('context')==='1')
new ResizeObserver(draw).observe(canvas)
})()
