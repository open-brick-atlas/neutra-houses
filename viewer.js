import * as T from './three.module.min.js';

const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const vp=$('#viewport'), state=document.documentElement.dataset;
const colors={
 323:0x6bb8bb,0:0x273333,1:0x245792,2:0x498255,3:0x348b91,14:0xf1ad37,15:0xfff9ec,19:0xe9cea2,
 28:0xbb9161,47:0x8bc1c5,70:0x854932,71:0xc2c3bd,72:0x6a7074,288:0x22513d,330:0x9aa052,378:0x839863,
 308:0x48291b,320:0x862f2a
};
const en=document.documentElement.lang==='en';
const tr=(de,english)=>en?english:de;
const names=en?{base:'Base',garden:'Garden',interior:'Furniture',shelf:'Bookcase and sofa',plants:'Plants',bridge:'Bridge',
 walls:'Walls and windows',floor:'Floor',hearth:'Fireplace',cabinet:'Divider',beams:'Structure',roof:'Flat roof',lights:'Skylight',chimney:'Chimney'}:{cabinet:'Schrankwand',base:'Sockel',garden:'Garten',interior:'Einrichtung',shelf:'Regal und Sofa',plants:'Bepflanzung',bridge:'Brücke',
 walls:'Wände und Fenster',floor:'Boden',hearth:'Kamin',beams:'Tragwerk',roof:'Flachdach',lights:'Oberlicht',chimney:'Schornstein'};
const fmt=n=>n.toLocaleString(en?'en-US':'de-DE'), enabled=id=>$('#'+id).getAttribute('aria-pressed')==='true';
const setOn=(id,on)=>$('#'+id).setAttribute('aria-pressed',String(on));
const lid=p=>['roof','chimney','lights'].includes(p.group);
let mode='lift',joint,courses;
const assembly=()=>view==='lift';
const lift=()=>assembly()&&mode==='lift'?Number($('#height').value):0;
const level=p=>p.z+(lid(p)?lift():0);
const course=()=>courses[Number($('#step').value)-1];
const shelf=p=>p.group==='shelf';
const furniture=p=>shelf(p)||p.group==='cabinet'||p.group==='interior';
const behindShelf=p=>p.group==='walls'&&p.y===30&&p.x>=12&&p.x+p.w<=26;
const behindHearth=p=>p.group==='walls'&&p.x===11&&p.y>=21&&p.y+p.d<=31;
const builtIn=p=>shelf(p)||p.group==='hearth';
const divider=()=>view==='cabinet';
const detailView=()=>divider()||view==='shelf'||view==='hearth';
const building=()=>detailView()&&mode==='steps';
const levels={};
const detailCourse=()=>levels[view][Number($('#detailStep').value)-1];
const signature=()=>[view,mode,enabled('roof'),enabled('plants'),enabled('inside'),
 $('#layer').value,$('#step').value,$('#detailStep').value,lift()].join();
const camera=new T.OrthographicCamera(-1,1,1,-1,.1,500), scene=new T.Scene();
const params=new URLSearchParams(location.search);
const presets={
 garden:[-2.57,.54,20,24,3.8,1],entry:[.63,.43,21,30,4,1],plan:[0,Math.PI/2,22,28,0,1.0],
 front:[Math.PI,0,21.5,24,5,1.27],east:[0,0,21.5,24,5,1.27],base:[-.42,.84,22,28,0,1],
 shelf:[Math.PI+.14,.17,19,29.4,4.55,1],shelfSteps:[Math.PI+.31,.55,19,28.5,3.2,1],
 hearth:[1.89,.23,13.4,25,4.6,1],hearthSteps:[2.08,.41,13.4,25,4.6,1],
 cabinet:[-1.36,.135,36,23,4.6,1],kitchen:[1.37,.135,36,23,4.6,1],
 cabinetSteps:[1.98,.37,36,23,4.6,1],
 corner:[2.25,.31,18.5,26,4.6,1],
 lift:[-2.56,.36,22,27,17,1.08],pads:[0,Math.PI/2,22,25,0,1.07],deck:[0,1.25,22,25,9,1.16]
};
let view='garden',az,el,cx,cy,cz,zoom,px,W,H,parts,renderer,pick,display,point,frame=0;
const labels=en?[['Bedroom',5.5,7],['Bath 1',4,17],['Bath 2',4,23.5],['Studio',6,32],['Living',21,25],
 ['Dining',31,23],['Kitchen',39,23],['Carport',36,42],['Terrace',21,15],['Bridge',17,52],['Utility',35,31]]:[['Schlafen',5.5,7],['Bad 1',4,17],['Bad 2',4,23.5],['Atelier',6,32],['Wohnen',21,25],
 ['Essen',31,23],['Küche',39,23],['Carport',36,42],['Terrasse',21,15],['Brücke',17,52],['HWR',35,31]];
const tags=labels.map(([s,x,y])=>{
 const node=document.createElement('span');node.textContent=s;$('#tags').append(node);
 return {node,pos:new T.Vector3(x,3,y)};
});
const visible=p=>view==='base'?p.group==='base'&&p.z<Number($('#layer').value):
 building()?p.group===view&&p.z<=detailCourse():
 mode==='corner'?builtIn(p)||behindHearth(p)||behindShelf(p):
 divider()?p.group==='cabinet':
 view==='hearth'?p.group==='hearth':
 view==='shelf'?shelf(p)||behindShelf(p):
 assembly()?(mode==='deck'?lid(p)&&p.z<=course():mode==='pads'?!lid(p)&&p.group!=='plants':true):
 ((!lid(p)&&!(p.group==='beams'&&view==='plan'))||enabled('roof'))&&
 (!furniture(p)||enabled('inside'))&&(p.group!=='plants'||enabled('plants'));
const position=p=>[p.x+p.w/2,(p.z+p.h/2)*.4,p.y+p.d/2];
const round=p=>['3941','4032a','14769','4073','98138'].includes(p.id);
const projection=v=>{
 const pt=v.clone().project(camera);
 return [(pt.x+1)*W/2,(1-pt.y)*H/2];
};

function dataPanel(r){
 const {house,roof,core,interface:connection}=r.modules;
 joint=connection;
 // The LDraw exporter starts a step at each distinct lower surface.
 const heights=filter=>[...new Set(parts.filter(filter).map(p=>p.z))].sort((a,b)=>a-b);
 courses=heights(lid);
 for(const g of ['shelf','hearth'])levels[g]=heights(p=>p.group===g);
 levels.cabinet=r.cabinet.step_ends;
 $('#step').max=courses.length;
 const row=(s,v)=>'<div><dt>'+s+'</dt><dd>'+v+'</dd></div>';
 const of=tr(' von ',' of '),unit=tr(' Noppen',' studs'),total=tr(' Teile',' parts');
 const walls=parts.filter(p=>p.group==='walls'),base=parts.filter(p=>p.group==='base');
 const span=(set,k,d)=>Math.max(...set.map(p=>p[k]+p[d]))-Math.min(...set.map(p=>p[k]));
 const size=(set,f)=>fmt(span(set,'x','w')*f)+' × '+fmt(span(set,'y','d')*f);
 const high=Math.max(...parts.filter(p=>p.group==='roof').map(p=>p.z+p.h))-Math.min(...walls.map(p=>p.z));
 $('#modules').innerHTML=row(tr('Haus und Garten','House and garden'),fmt(house.parts)+total)+
   row(tr('Dach mit Oberlichtern und Kamin','Roof, skylights and chimney'),fmt(roof.parts)+total)+
   row(tr('Tragende Platten im Dach','Roof core plates'),fmt(core.parts))+
   row(tr('Klemmverbindung','Attachment'),joint.pads.length+' × 2'+unit);
 $('#joint').textContent=tr('Der Hubweg hat im Raster eine Noppe Abstand zur Baumkrone. Ob sich das Dach ohne Verbiegen oder Lösen einzelner Steine abheben lässt, muss ein Probebau zeigen.',
  'The roof clears the tree by one stud on the grid. A physical build is needed to check for bending and loose parts when lifting it.');
 $('#anchors').textContent=joint.pads.length+tr(' Halteplatten · ',' pads · ')+joint.studs+unit;
 $('#metrics').innerHTML=row(tr('Gebäuderaster ohne Dachüberstand','Building grid excluding eaves'),size(walls,1)+unit)+
 row(tr('Höhe bis Dachfläche','Height to roof surface'),high+tr(' Platten · ',' courses · ')+fmt(high*3.2)+' mm')+
 row(tr('Modell mit Gelände','Model with site'),size(base,.8)+' cm')+
 row(tr('Teile · Positionen der Liste','Parts · inventory lines'),fmt(r.parts)+' · '+fmt(r.bom_lines))+
 row(tr('Nur auf Fliesen aufliegende Dachplatten¹','Roof plates resting only on tiles¹'),fmt(joint.resting_only)+of+fmt(joint.lower_plates))+
 row(tr('Teile mit nur einer Kontaktnoppe','Parts attached by a single stud'),fmt(r.single_stud))+
 row(tr('Überbrückte Fugen am Sockel','Bridged joints in the base'),fmt(r.bond.bridged_joints)+of+fmt(r.bond.bridged_joints+r.bond.coincident_joints));
 $('#method').textContent=tr(
  `¹ Jede dieser Platten ist im Dach von oben verbunden. Die untere Dachlage liegt auf insgesamt ${joint.bearing_cells} Rasterfeldern auf. Der Sockel verwendet ${r.bond.parts} Platten. Durch den Versatz in der mittleren Lage sinkt die Zahl deckungsgleicher Fugenabschnitte von ${r.aligned.coincident_joints} auf ${r.bond.coincident_joints}. Über das ganze Modell bleiben ${fmt(r.coincident_joints)} deckungsgleiche Abschnitte.`,
  `¹ Each of these plates connects to the layer above. The roof bears on ${joint.bearing_cells} grid cells. The base uses ${r.bond.parts} plates. Offsetting its middle layer reduces aligned joint segments from ${r.aligned.coincident_joints} to ${r.bond.coincident_joints}. The complete model has ${fmt(r.coincident_joints)} aligned segments.`);
}

// Give each brick a small fillet and flat faces. Barrels and sockets underneath
// are deliberately omitted. The pick ID always refers to the source element.
function bevel(w,h,d,r){
 const g=new T.BoxGeometry(w,h,d,3,3,3),pos=g.attributes.position,n=g.attributes.normal;
 const half=[w/2,h/2,d/2],v=new T.Vector3(),a=new T.Vector3();
 for(let i=0;i<pos.count;i++){
   v.fromBufferAttribute(pos,i);
   for(let j=0;j<3;j++){
     let f=v.getComponent(j),max=half[j];
     a.setComponent(j,Math.sign(f)*(max-r));
     if(Math.abs(f)<max*.8)v.setComponent(j,a.getComponent(j));
   }
   v.sub(a).normalize();n.setXYZ(i,v.x,v.y,v.z);
   a.addScaledVector(v,r);pos.setXYZ(i,a.x,a.y,a.z);
 }
 return g;
}

function world(context,canvas){
 renderer=new T.WebGLRenderer({canvas,context,alpha:true,antialias:true,preserveDrawingBuffer:params.has('test')});
 renderer.setPixelRatio(params.has("test") ? 0.6 : Math.min(2,window.devicePixelRatio||1));
 renderer.shadowMap.enabled=!params.has('test');renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.shadowMap.autoUpdate=false;
 scene.add(new T.HemisphereLight(0xfffaf2,0xd4e5e9,1.72));
 const key=new T.DirectionalLight(0xffefcf,2.32);
 key.position.set(-23,76,-16);key.target.position.set(22,0,27);key.castShadow=true;
 Object.assign(key.shadow.camera,{left:-58,right:58,top:58,bottom:-58,near:1,far:200});
 key.shadow.mapSize.set(1536,1536);key.shadow.bias=-.00013;key.shadow.normalBias=.023;
 scene.add(key,key.target);
 const fill=new T.DirectionalLight(0xcfe8ff,.68);fill.position.set(1,.6,1);scene.add(fill);
 const plane=new T.Mesh(new T.PlaneGeometry(340,340),new T.ShadowMaterial({opacity:.16}));
 plane.rotation.x=-Math.PI/2;plane.position.set(22,-.07,28);plane.receiveShadow=true;scene.add(plane);
 const body=new T.MeshStandardMaterial({roughness:.48,metalness:.015});
 const glass=new T.MeshPhongMaterial({transparent:true,opacity:.43,shininess:85,specular:0xffffff,
   side:T.DoubleSide,depthWrite:false});
 const batches=new Map(),covered=new Map();
 const cylinder=new T.CylinderGeometry(.5,.5,1,24);
 const stud=new T.CylinderGeometry(.28,.297,.205,12);
 const boxes=new Map();
 function add(p,k,geom,xyz,scale,cAlpha=false,color=colors[p.color]){
   // Each instance in a batch must share the same visibility in every view.
   const group=builtIn(p)||p.group==='cabinet'?p.group+p.z:behindShelf(p)?'windowWall':behindHearth(p)?'southWall':
     p.group==='base'?'base'+p.z:lid(p)?'deck'+p.z:p.group;
   const id=group+'|'+k+'|'+cAlpha;
   if(!batches.has(id))batches.set(id,{geo:geom(),alpha:cAlpha,stud:k==='stud',inst:[]});
   batches.get(id).inst.push({p,xyz,scale,color});
 }
 function box(p,xyz,w,h,d,alpha=false,color=colors[p.color]){
   const key=[w,h,d].join('x');
   add(p,key,()=>{
     if(!boxes.has(key))boxes.set(key,bevel(w,h,d,.036));
     return boxes.get(key);
   },xyz,[1,1,1],alpha,color);
 }
 for(const p of parts){
   for(let x=p.x;x<p.x+p.w;x++)for(let y=p.y;y<p.y+p.d;y++)covered.set([x,y,p.z].join(),p);
 }
 for(const p of parts){
   const [x,z,y]=position(p),w=p.w-.027,d=p.d-.027,h=p.h*.4-.016;
   if(round(p))add(p,'round',()=>cylinder,[x,z,y],[w,h,d],p.color===47);
   else if(['59349','4215b','87552'].includes(p.id)){
     // Face, top and bottom rails and returns of transparent wall panels.
     const along=p.d===1,t=along?w:d;
     const pane=(u,v,a,b,h0,off,alpha)=>box(p,[x+(along?u:v),z+off,y+(along?v:u)],along?a:b,h0,along?b:a,alpha,alpha?0x84b9c3:0xa0b9b9);
     // Local Z face in LDraw, transformed by the exported quarter-turn.
     const side=(p.id==='59349'?-1:1)*[1,-1,-1,1][p.rotation];
     pane(0,side*.37,t-.18,.13,h-.36,0,true);
     for(const s of [-1,1]){
       pane(s*(t/2-.059),0,.118,.91,h-.36,0,true);
       pane(0,0,t,.96,.18,s*(h/2-.09),true);
     }
   } else box(p,[x,z,y],w,h,d,p.color===47);
   if(p.top)for(let i=p.x;i<p.x+p.w;i++)for(let j=p.y;j<p.y+p.d;j++){
     const up=covered.get([i,j,p.z+p.h].join());
     if(up&&!lid(p)&&!builtIn(p)&&p.group!=='cabinet'&&p.group!=='base'&&up.color!==47&&
        (p.group===up.group||(!lid(up)&&up.group!=='beams'&&up.group!=='plants'&&!furniture(up))))continue;
     add(p,'stud',()=>stud,[i+.5,(p.z+p.h)*.4+.091,j+.5],[1,1,1],p.color===47);
   }
 }
 const seams=new T.Group();
 for(let i=0;i<3;i++){
   const edges=[];
   for(const p of parts.filter(p=>p.group==='base'&&p.z===i)){
     const {x,y,w,d}=p;
     for(const [a,b,c,e] of [[x,y,x+w,y],[x,y,x,y+d],[x+w,y,x+w,y+d],[x,y+d,x+w,y+d]]){
       edges.push(a,(i+1)*.4+.02,b,c,(i+1)*.4+.02,e);
     }
   }
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(edges,3));
   seams.add(new T.LineSegments(g,new T.LineBasicMaterial({color:i===2?0x183738:0xffcc79})));
 }
 scene.add(seams);
 const meshes=[],matrix=new T.Matrix4(),col=new T.Color();
 for(const {geo,alpha,stud,inst} of batches.values()){
   const m=new T.InstancedMesh(geo,alpha?glass:body,inst.length);
   inst.forEach(({xyz,scale,color},i)=>{
     matrix.makeScale(...scale);matrix.setPosition(...xyz);m.setMatrixAt(i,matrix);
     m.setColorAt(i,col.setHex(color));
   });
   m.userData.ids=inst.map(t=>t.p);m.userData.stud=stud;m.receiveShadow=true;m.castShadow=!alpha&&!stud;
   m.frustumCulled=false;meshes.push(m);scene.add(m);
 }
 const edge=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry()),new T.LineBasicMaterial({color:0xfb5e17,depthTest:false}));
 edge.renderOrder=10;edge.visible=false;scene.add(edge);
 const ray=new T.Raycaster();
 pick=(x,y)=>{
   ray.setFromCamera(new T.Vector2(x/W*2-1,1-y/H*2),camera);
   const hit=ray.intersectObjects(meshes.filter(m=>m.visible),false)[0];
   return hit?.object.userData.ids[hit.instanceId];
 };
 point=p=>{
   edge.visible=!!p;
   if(p){edge.position.set(...position(p));if(lid(p))edge.position.y+=lift()*.4;edge.scale.set(p.w+.01,p.h*.4+.01,p.d+.01)}
 };
 let keyState='';
 display=()=>{
   const k=signature();
   if(keyState!==k){
     for(const m of meshes){
       const p=m.userData.ids[0];
       if(lid(p))m.position.y=lift()*.4;
       m.visible=visible(p)&&(!m.userData.stud||p.group!=='base'||(view==='base'&&p.z+1===Number($('#layer').value)));
     }
     plane.position.y=detailView()?4*.4-.01:-.07;
     seams.visible=view==='base';
     seams.children.forEach((s,i)=>s.visible=i+1===Number($('#layer').value));
     renderer.shadowMap.needsUpdate=true;keyState=k;
   }
   renderer.render(scene,camera);
 };
}

// Same geometry and controls in browsers without WebGL2. Use the orthographic
// camera and draw only exposed faces, in approximate painter's order.
function software(canvas){
 const ctx=canvas.getContext('2d',{willReadFrequently:true}),proj=(x,z,y)=>projection(new T.Vector3(x,z,y));
 let hits=[],selected;
 const shades=new Map();
 function shade(c,m){
   const k=c+'-'+m;
   if(!shades.has(k))shades.set(k,'#'+new T.Color(c).multiplyScalar(m).getHexString());
   return shades.get(k);
 }
 pick=(x,y)=>hits.slice().reverse().find(([p,path])=>ctx.isPointInPath(path,x,y))?.[0];
 point=p=>selected=p;
 // Never draw a side through a coplanar neighbour. Emit faces from the lowest
 // level upwards, with every exposed cap above the sides of the same course.
 let lastKey='',layers;
 function rebuild(k){
   lastKey=k;layers=[];
   const active=parts.filter(visible),occ=new Map();
   const index=(x,y,z)=>((z*96+y+10)*64+x+8);
   for(const p of active)for(let i=0;i<p.w;i++)for(let j=0;j<p.d;j++)
     for(let z=level(p);z<level(p)+p.h;z++)occ.set(index(p.x+i,p.y+j,z),p);
   const exposureAt=(x,y,z)=>{
     const q=occ.get(index(x,y,z));
     return !q||q.color===47?1:round(q)?2:0;
   };
   for(const p of active){
     const {x,y,w,d,h}=p,z=level(p),top=z+h,cap=[],sides=[];
     for(let i=0;i<w;i++)for(let j=0;j<d;j++)
       if(exposureAt(x+i,y+j,top))cap.push([x+i+.5,y+j+.5]);
     if(!round(p))for(const dx of [-1,1]){
       for(const vertical of [false,true]){
         const len=vertical?d:w,side=vertical?x+(dx>0?w:0):y+(dx>0?d:0);
         // Do not paint a tall back panel over the shelf and dishes in front of it.
         // Keep continuous faces intact, splitting only at changes of exposure.
         const v=side+(dx<0?-1:0);
         const edge=t=>vertical?[side,y+t]:[x+t,side];
         const exposure=j=>Array.from({length:len},(_,u)=>
           vertical?exposureAt(v,y+u,z+j):exposureAt(x+u,v,z+j)).join('');
         for(let j=0;j<h;j++){
           const mask=exposure(j);
           let end=j+1;
           // Round pieces leave the back panel visible in the corners of each course.
           while(end<h&&!mask.includes('2')&&exposure(end)===mask)end++;
           for(const match of mask.matchAll(/[12]+/g)){
             const face={a:edge(match.index),b:edge(match.index+match[0].length),vertical,dx,
                         bottom:z+j,top:z+end};
             if(end===h)sides.push(face);
             else (layers[z+end]??=[]).push({p,cap:[],sides:[face]});
           }
           j=end-1;
         }
       }
     }
     if(sides.length||cap.length||round(p))(layers[top]??=[]).push({p,cap,sides});
   }
 }
 display=()=>{
   ctx.clearRect(0,0,W,H);hits=[];
   const k=signature();
   if(lastKey!==k)rebuild(k);
   const dir=camera.position.clone().sub(new T.Vector3(cx,cz,cy)).normalize();
   const depth=p=>dir.x*(p.x+p.w*.5)+dir.z*(p.y+p.d*.5)+dir.y*(level(p)+p.h/2)*.4;
   const fill=(p,path,paint)=>{
     ctx.fillStyle=paint;ctx.fill(path);ctx.lineWidth=selected===p?2:view==='base'?1:.52;
     ctx.strokeStyle=selected===p?'#fa6b1b':view==='base'?(p.z===2?'#203332':'#ddbf83'):'#233a344d';
     ctx.stroke(path);hits.push([p,path]);
   };
   const polygon=points=>{
     const path=new Path2D();points.forEach(v=>path.lineTo(...proj(...v)));path.closePath();return path;
   };
   const disc=(u,v,r)=>{const a=new Path2D();a.ellipse(u,v,r,r*Math.sin(el),0,0,Math.PI*2);return a};
   // A tall rear pane can span multiple courses in front projection.
   // At eye level paint strictly by depth and omit the edge-on caps.
   for(const course of (el===0?[layers.flat()]:layers)){
     if(!course)continue;
     course.sort((a,b)=>depth(a.p)-depth(b.p));
     if(el<1.56)for(const {p,sides} of course){
       const {x,y,w,d}=p,z=level(p)*.4,t=z+p.h*.4,c=colors[p.color];
       if(round(p)){
         const [u,v]=proj(x+w/2,t,y+d/2),r=w*px*.49,rh=Math.sin(el)*r,L=p.h*.4*px*Math.cos(el);
         const path=new Path2D();path.ellipse(u,v+L,r,rh,0,0,Math.PI);
         path.ellipse(u,v,r,rh,0,Math.PI,2*Math.PI);path.closePath();
         const grad=ctx.createLinearGradient(u-r,v,u+r,v);
         grad.addColorStop(0,shade(c,.52));grad.addColorStop(.7,shade(c,.86));grad.addColorStop(1,shade(c,.59));
         fill(p,path,grad);
       }else for(const {a,b,vertical,dx,bottom,top} of sides){
         const z=bottom*.4,t=top*.4;
         if(dx*(vertical?dir.x:dir.z)<=0)continue;
         const path=polygon([[a[0],z,a[1]],[b[0],z,b[1]],[b[0],t,b[1]],[a[0],t,a[1]]]);
         ctx.globalAlpha=p.color===47 ? .64 : 1;
         fill(p,path,shade(c,vertical ? .56 : .78));ctx.globalAlpha=1;
       }
     }
     if(el===0)continue;
     for(const {p,cap} of course){
       const {x,y,w,d}=p,t=(level(p)+p.h)*.4,c=colors[p.color];
       if(!cap.length)continue;
       const path=round(p)?disc(...proj(x+w/2,t,y+d/2),px*w*.49):
         polygon([[x,t,y],[x+w,t,y],[x+w,t,y+d],[x,t,y+d]]);
       fill(p,path,shade(c,1.04));
       if(p.top&&px>4){
         for(const [i,j] of cap){
           const [u,v]=proj(i,t+.15,j),r=px*.282;
           ctx.fillStyle=shade(c,.78);ctx.fill(disc(u,v+px*.125*Math.cos(el),r));
           ctx.fillStyle=shade(c,1.12);const top=disc(u,v,r);
           ctx.fill(top);ctx.strokeStyle='#30463938';ctx.lineWidth=.46;ctx.stroke(top);
         }
       }
     }
   }
 };
}

function draw(){
 if(frame)cancelAnimationFrame(frame);frame=0;
 const plan=view==='plan'&&el>1.55&&Math.abs(Math.sin(az))<.2&&!enabled('roof');
 const tall=W<580, spans=[56,72];
 const width=Math.abs(Math.cos(az))*spans[0]+Math.abs(Math.sin(az))*spans[1];
 const depth=Math.abs(Math.cos(az))*spans[1]+Math.abs(Math.sin(az))*spans[0];
 const exploded=assembly()&&mode==='lift';
 const height=depth*Math.sin(el)+(exploded?40:13)*Math.cos(el);
 px=Math.min((W-(tall?27:100))/width,(H-(tall?135:68))/height)*zoom;
 if(detailView()){
   // Keep the frame fixed as the courses rise, including the projecting ledge.
   const [w,d,h]=mode==='corner'?[15,10,6]:divider()?[2,6,6]:view==='hearth'?[3,8,6]:
     building()?[14,3,3.2]:[14,4,6];
   const span=w*Math.abs(Math.cos(az))+d*Math.abs(Math.sin(az));
   const rise=h*Math.cos(el)+(w*Math.abs(Math.sin(az))+d*Math.abs(Math.cos(az)))*Math.sin(el);
   const margin=tall?(building()&&(view==='hearth'||divider())?108:divider()?86:40):140;
   px=Math.min((W-margin)/span,Math.max(90,H-198)/rise)*zoom;
 }
 if(assembly()&&tall)px=Math.min(px,(H-160)/height*zoom);
 const a=W/(2*px),b=H/(2*px);
 Object.assign(camera,{left:-a,right:a,top:b,bottom:-b});
 camera.up.set(-Math.sin(el)*Math.sin(az),Math.cos(el),-Math.sin(el)*Math.cos(az));
 camera.position.set(cx+150*Math.sin(az)*Math.cos(el),cz+150*Math.sin(el),cy+150*Math.cos(az)*Math.cos(el));
 camera.lookAt(cx,cz,cy);camera.updateProjectionMatrix();camera.updateMatrixWorld();
 display();
 drawGuides();
 const angle=90+Math.atan2(Math.sin(az)*Math.sin(el),Math.cos(az))*180/Math.PI;
 $('#north').setAttribute('transform','rotate('+angle+')');
 const unit=detailView()?1:5;
 const span=unit*px>W*.4?unit/4:unit;
 $('#measure span').style.width=(span*px)+'px';
 $('#measure b').textContent=span===5?'2 m':(40*span)+' cm';
 $('#tags').hidden=!plan;
 if(plan)for(const {node,pos} of tags){
   let [x,y]=projection(pos);node.style.left=x+'px';node.style.top=y+'px';
   node.style.fontSize=Math.max(9,Math.min(14,px*1.12))+'px';
   node.hidden=px<5.4||x<22||x>W-25||y<62||y>H-62;
 }
}
// Orange marks are projected from the tested bearing coordinates, also in Canvas mode.
function drawGuides(){
 const layer=$('#guides');
 const hide=!assembly()||(mode==='lift'&&!lift());
 layer.toggleAttribute('hidden',hide);
 if(hide)return;
 const items=[];
 if(mode==='deck'){
   // Trace the upper rims of the parts added in this MPD step.
   const decorate=course()>joint.level+1;
   for(const p of parts){
     if(!lid(p)||p.z!==course())continue;
     const {x,y,w,d}=p,t=(p.z+p.h)*.4;
     const corners=round(p)?Array.from({length:24},(_,i)=>[
       x+w/2*(1+Math.cos(i*Math.PI/12)),y+d/2*(1+Math.sin(i*Math.PI/12))]):
       [[x,y],[x+w,y],[x+w,y+d],[x,y+d]];
     const points=corners.map(([u,v])=>projection(new T.Vector3(u,t,v)).join(',')).join(' ');
     items.push(`<polygon points="${points}"/>`);
   }
   layer.innerHTML=`<g fill="none" stroke="${decorate?'#a23e22':'#193f39'}" stroke-opacity="${decorate ? .7 : .65}" stroke-width="${course()>23?2:.9}">${items.join('')}</g>`;
   return;
 }
 for(const [x,y,w,d] of joint.pads){
   const at=z=>projection(new T.Vector3(x+w/2,z*.4,y+d/2));
   const [u,v]=at(joint.level),[a,b]=at(joint.level+lift());
   if(mode==='lift')items.push(`<path d="M${u} ${v}L${a} ${b}" stroke="#9e3b1f" stroke-width="1.5" stroke-dasharray="4 4"/>`);
   items.push(`<circle cx="${u}" cy="${v}" r="${Math.max(5,Math.min(11,px*.95))}" fill="#f36427a8" stroke="#fff9ee" stroke-width="2"/>`);
 }
 layer.innerHTML=items.join('');
}
function redraw(){if(!frame)frame=requestAnimationFrame(draw)}
function resize(){
 if(vp.clientWidth<120||vp.clientHeight<170)return;
 W=vp.clientWidth;H=vp.clientHeight;
 const canvas=$('canvas');
 if(renderer)renderer.setSize(W,H,false);
 else{canvas.width=W;canvas.height=H}
 draw();
}
const finishes={
 0:['Schwarz','Black'],1:['Blau','Blue'],2:['Grün','Green'],3:['Dunkeltürkis','Dark turquoise'],14:['Gelb','Yellow'],
 15:['Weiß','White'],19:['Beige','Tan'],28:['Dunkelbeige','Dark tan'],47:['Transparent','Clear'],70:['Rotbraun','Reddish brown'],
 71:['Hellblaugrau','Light bluish grey'],72:['Dunkelblaugrau','Dark bluish grey'],288:['Dunkelgrün','Dark green'],
 308:['Dunkelbraun','Dark brown'],320:['Dunkelrot','Dark red'],323:['Aqua','Light aqua'],330:['Olivgrün','Olive green'],378:['Sandgrün','Sand green']
};
const kind=p=>round(p)?tr('Rundteil','Round part'):['87552','59349','4215b'].includes(p.id)?tr('Paneel','Panel'):
 !p.top?tr('Fliese','Tile'):p.h===1?tr('Platte','Plate'):tr('Stein','Brick');
const quantity=n=>fmt(n)+(n===1?tr(' Teil',' part'):tr(' Teile',' parts'));
const progress=(slider,n)=>tr('Schritt ','Step ')+slider.value+' / '+slider.max+' · '+quantity(n);
function choose(p){
 point(p);$('#detail').hidden=!p;
 if(p){
  $('#partTitle').textContent=names[p.group]+' · '+kind(p)+' '+p.id;
  $('#partText').textContent=p.w+' × '+p.d+' · '+tr(...finishes[p.color])+' (LDraw '+p.color+')';
 }
 redraw();
}
function refresh(){
 choose(null);
 $('#count').textContent=fmt(parts.filter(visible).length)+tr(' von ',' of ')+fmt(parts.length)+tr(' Teilen sichtbar',' parts visible');
 $('#layerText').value=$('#layer').value;
 $('#levels').hidden=view!=='base';$('.options').hidden=view==='base'||assembly()||detailView();
 $('#detailControls').hidden=!detailView();$('#detailBuild').hidden=!building();
 $('#stage').classList.toggle('fitting',detailView());
 setOn('detailView',mode==='wall');setOn('detailSteps',building());setOn('corner',mode==='corner'||mode==='kitchen');
 if(building()){
   const n=parts.filter(visible).length;
   const msg=progress($('#detailStep'),n);
   $('#detailProgress').value=msg;$('#detailStep').setAttribute('aria-valuetext',msg);
 }
 $('#assembly').hidden=!assembly();$('#stage').classList.toggle('assembly',assembly());
 $('#heightControl').hidden=mode!=='lift';$('#stepControl').hidden=mode!=='deck';$('#anchors').hidden=mode!=='pads';
 $('#mm').value=fmt(Math.round(lift()*32)/10)+' mm';
 $('#height').setAttribute('aria-valuetext',$('#mm').value);
 $('#course').value=progress($('#step'),parts.filter(visible).length);
 $('#stage').classList.toggle('deck',assembly()&&mode==='deck');
 $$('[data-mode]').forEach(n=>n.setAttribute('aria-pressed',String(n.dataset.mode===mode)));
 $$('[data-view]').forEach(n=>n.setAttribute('aria-pressed',String(n.dataset.view===view)));
 draw();
}
// Preserve old German links and accept both spellings in either edition.
const urls={garden:['garten','garden'],entry:['eingang','entry'],plan:['grundriss','plan'],base:['sockel','base'],
 lift:['dach','roof'],pads:['auflager','pads'],deck:['dachbau','deck'],east:['ost','east'],front:['west','west'],
 shelf:['regal','shelf'],hearth:['kamin','fireplace'],corner:['wohnecke','corner'],cabinet:['schrank','cabinet'],kitchen:['kueche','kitchen']};
let ready=false;
function share(){
 if(!ready||params.has('test'))return;
 const dest=new URL(location.href);
 const key=assembly()||mode==='corner'||mode==='kitchen'?mode:view;
 dest.searchParams.delete(en?'ansicht':'view');
 dest.searchParams.set(en?'view':'ansicht',urls[key][en?1:0]);
 if(building())dest.searchParams.set('step',$('#detailStep').value);
 else dest.searchParams.delete('step');
 dest.hash='';
 history.replaceState(null,'',dest);
 window.dispatchEvent(new Event('atlasview'));
}
function preset(v,sub='lift'){
 view=v==='corner'?'hearth':v==='kitchen'?'cabinet':v;
 mode=v==='corner'||v==='kitchen'?v:detailView()&&sub==='lift'?'wall':sub;
 const key=assembly()||mode==='corner'||mode==='kitchen'?mode:building()?view+'Steps':view;
 [az,el,cx,cy,cz,zoom]=presets[key];
 if(detailView()){
   $('#detailView').textContent=divider()?tr('Esszimmer','Dining'):view==='hearth'?tr('Kamin allein','Fireplace'):tr('Mit Ostfenster','East window');
   $('#corner').textContent=divider()?tr('Küche','Kitchen'):tr('Wohnecke','Room corner');
   $('#detailSteps').textContent=levels[view].length+tr(' Schritte',' steps');
   const slider=$('#detailStep');
   slider.max=levels[view].length;slider.value=1;
   slider.setAttribute('aria-label',divider()?tr('Bauschritt der Schrankwand','Divider assembly step'):view==='hearth'?tr('Bauschritt des Kamins','Fireplace assembly step'):tr('Bauschritt des Bücherregals','Bookcase assembly step'));
 }
 if(assembly()){
   $('#height').value=60;$('#step').value=1;
   if(W<580&&mode==='lift'){el=.43;az=-2.83;zoom=1.02}
   if(W<580&&mode==='deck'){el=1.36;zoom=1.19}
   if(W<580&&mode==='pads'){zoom=.98;cy=27}
 }
 if(W<580&&['garden','entry'].includes(v)){zoom=1.015;el+=.19;az=v==='garden'?-2.79:.39}
 setOn('roof',view!=='plan');setOn('plants',!['plan','front','east'].includes(v));setOn('inside',true);
 $('#layer').value='3';refresh();share();
}
function magnify(n){zoom=T.MathUtils.clamp(zoom*n,.55,4.2);redraw()}
function orbit(x,y){
 az-=x;el=T.MathUtils.clamp(el+y,.025,Math.PI/2);redraw();
}
function pan(x,y){
 cx-=Math.cos(az)*x/px+Math.sin(az)*Math.sin(el)*y/px;
 cy+=Math.sin(az)*x/px-Math.cos(az)*Math.sin(el)*y/px;
 cz+=Math.cos(el)*y/px;redraw();
}
function wire(){
 $$('[data-view]').forEach(b=>b.onclick=()=>preset(b.dataset.view));
 $$('[data-elevation]').forEach(a=>a.onclick=e=>{
   if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
   e.preventDefault();
   preset(a.dataset.elevation);
   vp.focus({preventScroll:true});
   $('#stage').scrollIntoView({block:'center'});
 });
 for(const key of ['plants','inside','roof'])$('#'+key).onclick=()=>{setOn(key,!enabled(key));refresh()};
 for(const id of ['layer','height','step','detailStep'])$('#'+id).oninput=refresh;
 $('#detailStep').oninput=()=>{refresh();share()};
 $('#detailView').onclick=()=>preset(view);
 $('#corner').onclick=()=>preset(view,divider()?'kitchen':'corner');
 $('#detailSteps').onclick=()=>preset(view,'steps');
 $$('[data-mode]').forEach(b=>b.onclick=()=>preset('lift',b.dataset.mode));
 $$('[data-study]').forEach(b=>b.onclick=()=>{
   preset('lift',b.dataset.study);$('#stage').scrollIntoView({block:'center'});
 });
 $('#dismiss').onclick=()=>choose(null);
 $('#plus').onclick=()=>magnify(1.22);$('#minus').onclick=()=>magnify(1/1.22);
 $('#home').onclick=()=>preset(view,mode);
 $('#expand').onclick=()=>{document.body.classList.toggle('big');resize()};
 $('#showPlan').onclick=()=>{preset('plan');$('#stage').scrollIntoView({block:'center'})};
 document.addEventListener('keydown',e=>{if(e.key==='Escape'){document.body.classList.remove('big');choose(null)}});
 vp.onkeydown=e=>{
  const op={ArrowLeft:()=>orbit(-.12,0),ArrowRight:()=>orbit(.12,0),ArrowUp:()=>orbit(0,.1),
    ArrowDown:()=>orbit(0,-.1),'+':()=>magnify(1.2),'-':()=>magnify(1/1.2),Home:()=>preset(view,mode)}[e.key];
  if(op){op();e.preventDefault()}
 };
 vp.onwheel=e=>{if(!e.ctrlKey&&!e.metaKey&&document.activeElement!==vp)return;e.preventDefault();magnify(Math.exp(-e.deltaY*.0012))};
 vp.oncontextmenu=e=>e.preventDefault();
 const touches=new Map();let start=null;
 const gesture=()=>{
   const [a,b]=[...touches.values()];return b?[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])]:[...a,0];
 };
 vp.onclick=()=>vp.classList.add('active');
 vp.onblur=()=>vp.classList.remove('active');
 vp.onpointerdown=e=>{
   if(e.pointerType==='touch'&&!vp.classList.contains('active'))return;
   vp.setPointerCapture(e.pointerId);touches.set(e.pointerId,[e.clientX,e.clientY]);start=touches.size===1?gesture():null;
 };
 vp.onpointermove=e=>{
   if(!touches.has(e.pointerId))return;
   const [x,y,l]=gesture();touches.set(e.pointerId,[e.clientX,e.clientY]);
   const [a,b,r]=gesture();
   if(l||e.shiftKey||e.buttons===2){pan(a-x,b-y);if(l&&r)magnify(r/l)}
   else orbit((a-x)*.008,(b-y)*.007);
   if(start&&Math.hypot(a-start[0],b-start[1])>5)start=null;
 };
 vp.onpointerup=e=>{
   if(start){
     const r=vp.getBoundingClientRect();choose(pick(e.clientX-r.left,e.clientY-r.top));
   }
   start=null;touches.delete(e.pointerId);
 };
 vp.onpointercancel=vp.onlostpointercapture=e=>{start=null;touches.delete(e.pointerId)};
 new ResizeObserver(()=>{if(W!==vp.clientWidth||H!==vp.clientHeight)resize()}).observe(vp);
}
function selftest(){
 const assert=(cond,key)=>{if(!cond)throw Error(key)};
 // Synchronous exceptions in click handlers do not propagate to click().
 let interactionError=null;
 window.addEventListener('error',e=>{interactionError=e.message});
 const cpu=params.has('canvas');
 assert(cpu?state.renderer==='canvas':renderer&&renderer.info.render.triangles>1000,'Geometrie');
 assert(W>200&&H>200&&document.body.scrollWidth<=innerWidth+2,'Layout');
 const sheets=$$('#sheets a');
 assert(sheets.length===7,'Planregister');
 for(const tab of [...sheets,sheets[0]]){
   tab.click();
   assert(tab.matches('[aria-current=true]')&&$('#sheet').src===tab.href&&$('#svgFile').href===tab.href,'Planwechsel');
 }
 $('#enlarge').click();
 const width=$('#largeSheet').width;
 $('#larger').click();
 assert($('#lightbox').open&&$('#largeSheet').width>width&&$('#largeSheet').src===sheets[0].href,'Planlupe');
 $('#closeBox').click();
 assert(!$('#lightbox').open,'Planlupe schließen');
 $('#openCase').click();
 assert($('#lightbox').open&&$('#largeSheet').src===sheets[4].href&&
   $('#largeSheet').alt.includes(tr('Ledersofa','leather sofa')),'Regalblatt öffnen');
 $('#closeBox').click();
 $('#openFire').click();
 assert($('#lightbox').open&&$('#largeSheet').src===sheets[5].href&&
   $('#largeSheet').alt.includes(tr('Gaskamin','Gas fireplace')),'Kaminblatt öffnen');
 $('#closeBox').click();
 $('#openCabinet').click();
 assert($('#lightbox').open&&$('#largeSheet').src===sheets[6].href&&
   $('#largeSheet').alt.includes(tr('Durchreiche','serving hatch')),'Schrankblatt öffnen');
 $('#closeBox').click();
 let buffer;
 if(cpu){
   buffer=$('canvas').getContext('2d').getImageData(0,0,W,H).data;
 }else{
   const gl=renderer.getContext();
   buffer=new Uint8Array(4*gl.drawingBufferWidth*gl.drawingBufferHeight);
   gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,buffer);
   assert(gl.getError()===gl.NO_ERROR,'WebGL');
 }
 let n=0;
 for(let i=3;i<buffer.length;i+=40)if(buffer[i]>200)n++;
 assert(n>buffer.length/1200,'Leere Darstellung');
 const variants=$$('#variants a');
 assert(variants.length===3,'Fassadenvergleich');
 for(const tab of variants){
   tab.click();
   assert(tab.matches('[aria-current=true]')&&$('#elevationDrawing').src===tab.href,'Fassadenwechsel');
 }
 $('[data-view=east]').click();
 const facadePick=(x,y,z)=>pick(...projection(new T.Vector3(x,z*.4,y)));
 assert(!enabled('plants')&&facadePick(24.5,31,15)?.id==='87552'&&
        facadePick(20.5,31,8)?.color===70,'Ostfassade');
 $('[data-view=front]').click();
 assert(!enabled('plants')&&facadePick(37.5,19,14)?.id==='4215b','Westfassade');
 $('[data-elevation=shelf]').click();
 assert(view==='shelf'&&facadePick(17.5,29,6.5)?.color===320&&
   facadePick(21.5,29,10.5)?.group==='shelf'&&facadePick(16.5,30,15)?.id==='87552','Bücherregal am Fenster');
 $('#detailSteps').click();
 assert(enabled('detailSteps')&&!$('#detailBuild').hidden&&$('#detailStep').max==='8'&&
   parts.filter(visible).length===5&&parts.filter(visible).every(shelf),'Einbau beginnen');
 for(const [i,n] of [5,11,25,27,31,33,44,46].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Einbau Schritt '+(i+1));
 }
 assert(facadePick(17.5,29,11.5)?.id==='6636','Deckfliese');
 $('#detailView').click();
 assert(facadePick(16.5,30,15)?.id==='87552','Zurück zur Ostwand');
 $('[data-elevation=corner]').click();
 assert(enabled('corner')&&parts.filter(visible).filter(builtIn).length===64&&
   facadePick(18.5,29,6.5)?.group==='shelf'&&facadePick(14,22.5,14)?.group==='hearth','Wohnecke');
 $('[data-view=hearth]').click();
 assert(parts.filter(visible).length===18&&facadePick(13,27.5,7.5)?.id==='3004'&&
   facadePick(13,22.5,7.5)?.group==='hearth'&&facadePick(14.5,23,6)?.id==='87079','Kaminansicht');
 $('#detailSteps').click();
 assert($('#detailStep').max==='9'&&parts.filter(visible).length===1,'Kaminsockel');
 for(const [i,n] of [1,4,9,10,12,15,16,17,18].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Kamin Schritt '+(i+1));
 }
 assert(facadePick(14,23,17)?.id==='3001','Kaminhaube');
 $('#corner').click();
 assert(enabled('corner')&&!$('#detailBuild').getClientRects().length&&
   facadePick(13,27.5,7.5)?.id==='3004','Zurück zur Wohnecke');
 $('[data-elevation=cabinet]').click();
 assert(parts.filter(visible).length===38&&facadePick(35,24,13.5)?.color===19&&
    !facadePick(36,24.5,10),'Schrankwand Esszimmer');
 $('#corner').click();
 assert(enabled('corner')&&facadePick(37,25,13.5)?.color===15&&
    facadePick(37,23.5,13.5)?.id==='3023'&&facadePick(37,23.5,16.5)?.id==='4073'&&
    !facadePick(36,24.5,10),'Küchenseite');
 $('#detailSteps').click();
 for(const [i,n] of [1,10,14,18,19,28,37,38].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Schrankwand Schritt '+(i+1));
 }
 $('#detailView').click();
 assert(enabled('detailView')&&facadePick(35,23.5,13.5)?.color===19,'Esszimmer');
 $('[data-view=plan]').click();$('#inside').click();
 assert(!parts.filter(visible).some(furniture),'Einbauten ausblenden');
 preset('garden');
 $('#roof').click();assert(!enabled('roof')&&parts.filter(visible).length<parts.length,'Dach');
 $('[data-view=plan]').click();assert(!$('#tags').hidden&&pick(W/2,H/2),'Grundriss');
 $('[data-view=base]').click();assert(parts.filter(visible).every(p=>p.group==='base'),'Sockel');
 $('#layer').value=1;$('#layer').dispatchEvent(new Event('input'));assert(parts.filter(visible).every(p=>p.z===0),'Lage');
 $('[data-view=lift]').click();
 const at=(x,y,z)=>pick(...projection(new T.Vector3(x,z*.4,y)));
 const guides=$('#guides');
 assert(!guides.hasAttribute('hidden')&&guides.querySelectorAll('path').length===6&&
   at(10,9,24+lift())?.group==='roof','Dachhub und Auswahl');
 $('#height').value=0;$('#height').dispatchEvent(new Event('input'));
 assert(lift()===0&&guides.hasAttribute('hidden')&&at(10,9,24)?.group==='roof','Dach abgesetzt');
 $('[data-mode=pads]').click();
 assert(guides.querySelectorAll('circle').length===6&&joint.pads.every(([x,y,w,d])=>
   at(x+w/2,y+d/2,21)?.id==='3023'),'Haltepunkte');
 $('[data-mode=deck]').click();
 assert(parts.filter(visible).length===26&&guides.querySelectorAll('polygon').length===26&&
   at(10,9,22)?.z===21,'Untere Dachlage');
 $('#step').value=$('#step').max;$('#step').dispatchEvent(new Event('input'));
 assert(parts.filter(visible).length===251&&parts.every(p=>visible(p)===lid(p))&&
   at(10,9,24)?.z===23,'Dach komplett');
 preset('garden');
 assert(interactionError===null,interactionError);
 state.test='passed';
}
async function start(){
 const r=await fetch($('#modelFile').href);if(!r.ok)throw Error(tr('Modell fehlt','Missing model'));
 const doc=await r.json();parts=doc.parts;dataPanel(doc.report);
 W=vp.clientWidth;H=vp.clientHeight;
 let canvas=document.createElement('canvas');vp.append(canvas);
 function fallback(){
   renderer=null;
   const fresh=document.createElement('canvas');
   canvas.replaceWith(fresh);canvas=fresh;
   canvas.width=W;canvas.height=H;
   software(canvas);state.renderer='canvas';
 }
 try{
   const gl=params.has('canvas')?null:canvas.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:params.has('test')});
   if(gl){
     world(gl,canvas);renderer.setSize(W,H,false);state.renderer='webgl';
     canvas.addEventListener('webglcontextlost',()=>{fallback();refresh()},{once:true});
   }else fallback();
 }catch{fallback()}
 const target=params.get('ansicht')||params.get('view');
 const selected=Object.keys(urls).find(key=>urls[key].includes(target));
 const isStep=['shelf','hearth','cabinet'].includes(selected)&&params.has('step');
 if(['lift','pads','deck'].includes(selected))preset('lift',selected);
 else preset(selected||'garden',isStep?'steps':'lift');
 if(isStep){$('#detailStep').value=params.get('step');refresh()}
 ready=true;
 wire();
 $('#status').hidden=true;
 if(selected&&!location.hash)$('#stage').scrollIntoView({block:'center'});
 if(params.has('test'))selftest();
}
start().catch(e=>{state.test='failed';$('#status').hidden=false;$('#status').textContent=tr('Ansicht konnte nicht geladen werden. ','Could not load view. ')+e.message;console.error(e)});
