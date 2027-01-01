// Only imported for ?test. Query the active view and model after each interaction.
export function selftest({
 ui:{$,$$,tr,enabled,quantity},
 model:{parts,rooms,pads,shelf,builtIn,furniture,lid},
 W,H,renderer,visible,currentView,lift,at,pickCenter
}){
 const assert=(cond,key)=>{if(!cond)throw Error(key)};
 // Synchronous exceptions in click handlers do not propagate to click().
 let interactionError=null;
 window.addEventListener('error',e=>{interactionError=e.message});
 const cpu=new URLSearchParams(location.search).has('canvas');
 assert(cpu?document.documentElement.dataset.renderer==='canvas':renderer&&renderer.info.render.triangles>1000,'Geometrie');
 assert(W>200&&H>200&&document.body.scrollWidth<=innerWidth+2,'Layout');
 const labels=$$('#haus .facts .ref, .compass span, #count');
 assert(labels.length>=8&&labels.every(el=>parseFloat(getComputedStyle(el).fontSize)>=12),
   'Quellen, Kompass und Teilezähler');
 assert($('.legend').getClientRects().length,'Bedienhinweis');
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
 assert(!enabled('plants')&&at(24.5,31,15)?.id==='87552'&&
        at(20.5,31,8)?.color===70,'Ostfassade');
 $('[data-view=front]').click();
 assert(!enabled('plants')&&at(37.5,19,14)?.id==='4215b','Westfassade');
 $('[data-elevation=shelf]').click();
 assert(currentView()==='shelf'&&at(17.5,29,6.5)?.color===320&&
   at(21.5,29,10.5)?.group==='shelf'&&at(16.5,30,15)?.id==='87552','Bücherregal am Fenster');
 $('#detailSteps').click();
 assert(enabled('detailSteps')&&!$('#detailBuild').hidden&&$('#detailStep').max==='8'&&
   parts.filter(visible).length===5&&parts.filter(visible).every(shelf),'Einbau beginnen');
 for(const [i,n] of [5,11,25,27,31,33,44,46].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Einbau Schritt '+(i+1));
 }
 assert(at(17.5,29,11.5)?.id==='6636','Deckfliese');
 $('#detailView').click();
 assert(at(16.5,30,15)?.id==='87552','Zurück zur Ostwand');
 $('[data-elevation=corner]').click();
 assert(enabled('corner')&&parts.filter(visible).filter(builtIn).length===64&&
   at(18.5,29,6.5)?.group==='shelf'&&at(14,22.5,14)?.group==='hearth','Wohnecke');
 $('[data-view=hearth]').click();
 assert(parts.filter(visible).length===18&&at(13,27.5,7.5)?.id==='3004'&&
   at(13,22.5,7.5)?.group==='hearth'&&at(14.5,23,6)?.id==='87079','Kaminansicht');
 $('#detailSteps').click();
 assert($('#detailStep').max==='9'&&parts.filter(visible).length===1,'Kaminsockel');
 for(const [i,n] of [1,4,9,10,12,15,16,17,18].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Kamin Schritt '+(i+1));
 }
 assert(at(14,23,17)?.id==='3001','Kaminhaube');
 $('#corner').click();
 assert(enabled('corner')&&!$('#detailBuild').getClientRects().length&&
   at(13,27.5,7.5)?.id==='3004','Zurück zur Wohnecke');
 $('[data-elevation=cabinet]').click();
 assert(parts.filter(visible).length===38&&at(35,24,13.5)?.color===19&&
    !at(36,24.5,10),'Schrankwand Esszimmer');
 $('#corner').click();
 assert(enabled('corner')&&at(37,25,13.5)?.color===15&&
    at(37,23.5,13.5)?.id==='3023'&&at(37,23.5,16.5)?.id==='4073'&&
    !at(36,24.5,10),'Küchenseite');
 $('#detailSteps').click();
 for(const [i,n] of [1,10,14,18,19,28,37,38].entries()){
   $('#detailStep').value=i+1;$('#detailStep').dispatchEvent(new Event('input'));
   assert(parts.filter(visible).length===n&&$('#detailProgress').value.includes(quantity(n)),'Schrankwand Schritt '+(i+1));
 }
 $('#detailView').click();
 assert(enabled('detailView')&&at(35,23.5,13.5)?.color===19,'Esszimmer');
 $('[data-view=plan]').click();$('#inside').click();
 assert(!parts.filter(visible).some(furniture),'Einbauten ausblenden');
 $('[data-view=garden]').click();
 $('#roof').click();assert(!enabled('roof')&&parts.filter(visible).length<parts.length,'Dach');
 $('#showPlan').click();assert(!$('#tags').hidden&&pickCenter(),'Grundriss');
 // Small screens can hide tags near the edge. The underlying list must still match A–01.
 const tags=$$('#tags span');
 const ids=tags.map(tag=>tag.dataset.room);
 const texts=tags.map(tag=>tag.textContent.trim());
 assert(tags.length>0&&tags.length===rooms.length&&new Set(ids).size===tags.length&&
   new Set(texts).size===tags.length&&rooms.every(room=>{
     const i=ids.indexOf(room.id);
     return room.id&&i>=0&&texts[i]&&texts[i]===tr(room.de,room.en);
   }),'Raumbezeichnungen');
 if(W>=340&&H>=480){
   const boxes=tags.map(tag=>tag.getBoundingClientRect());
   assert(boxes.every(b=>b.width&&b.height),'Raumbeschriftung im Grundriss');
   assert(boxes.every((a,i)=>boxes.slice(i+1).every(b=>
     a.right<=b.left||b.right<=a.left||a.bottom<=b.top||b.bottom<=a.top)),
     'Überlappende Raumbeschriftungen');
 }
 $('[data-view=base]').click();assert(parts.filter(visible).every(p=>p.group==='base'),'Sockel');
 $('#layer').value=1;$('#layer').dispatchEvent(new Event('input'));assert(parts.filter(visible).every(p=>p.z===0),'Lage');
 $('[data-view=lift]').click();
 const guides=$('#guides');
 assert(!guides.hasAttribute('hidden')&&guides.querySelectorAll('path').length===6&&
   at(10,9,24+lift())?.group==='roof','Dachhub und Auswahl');
 $('#height').value=0;$('#height').dispatchEvent(new Event('input'));
 assert(lift()===0&&guides.hasAttribute('hidden')&&at(10,9,24)?.group==='roof','Dach abgesetzt');
 $('[data-mode=pads]').click();
 assert(guides.querySelectorAll('circle').length===6&&pads.every(([x,y,w,d])=>
   at(x+w/2,y+d/2,21)?.id==='3023'),'Haltepunkte');
 $('[data-mode=deck]').click();
 assert(parts.filter(visible).length===26&&guides.querySelectorAll('polygon').length===26&&
   at(10,9,22)?.z===21,'Untere Dachlage');
 $('#step').value=$('#step').max;$('#step').dispatchEvent(new Event('input'));
 assert(parts.filter(visible).length===251&&parts.every(p=>visible(p)===lid(p))&&
   at(10,9,24)?.z===23,'Dach komplett');
 $('[data-view=garden]').click();
 assert(interactionError===null,interactionError);
}
