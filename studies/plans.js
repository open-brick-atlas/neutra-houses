const pages=/*SHEETS*/
const planAt=(i)=>pages[+en][n][i]
const houseName=()=>n?'Lovell':'Kemper'
function choose(i){
 which=i
 $('#plate').innerHTML=planAt(i)
 $('#plate').scrollTo(0,0)
 Array.from($('#sheets').children).forEach((el,j)=>el.setAttribute('aria-pressed',j===i))
}
function planLabels(){
 const titles=n?[tr('Badeebene','Pool level'),tr('Wohnen','Living'),tr('Eingang','Entrance')]:
 [tr('Erdgeschoss','Ground floor'),tr('Obergeschoss','Upper floor'),tr('Dach','Roof')]
 titles.push(tr('Südansicht','South elevation'),tr('Westansicht','West elevation'),tr('Schnitt A–A','Section A–A'))
 $('#plans').textContent=tr('Planmappe','Drawings')+' · '+houseName()
 $('#sheets').replaceChildren()
 titles.forEach((title,i)=>{
   const el=document.createElement('button')
   el.textContent='0'+(i+1)+'  '+title
   el.onclick=()=>choose(i)
   $('#sheets').append(el)
 })
 $('#print').textContent=tr('Sechs Blätter drucken','Print six sheets')
 $('#expand').textContent=tr('Lupe','Enlarge')
 $('#expand').setAttribute('aria-pressed',$('#plate').classList.contains('big'))
 choose(which)
}
$('#expand').onclick=()=>$('#expand').setAttribute('aria-pressed',$('#plate').classList.toggle('big'))
$('#svg').onclick=()=>{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([planAt(which)],{type:'image/svg+xml'}))
 link.download=houseName()+'-0'+(which+1)+(en?'-en':'-de')+'.svg'
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
}
function printPages(){
 $('#paper').innerHTML=pages[+en][n].join('')
}
$('#print').onclick=()=>{printPages();window.print()}
onbeforeprint=printPages
onafterprint=()=>$('#paper').replaceChildren()
