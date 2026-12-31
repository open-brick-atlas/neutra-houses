// The links also open each individual sheet without JavaScript.
(()=>{
 const choices = document.querySelectorAll('#sheets a');
 const byId = id => document.getElementById(id);
 const dialog = byId('lightbox'), preview = byId('sheet'), image = byId('largeSheet');
 const pane = dialog.querySelector('.scroll');
 const descriptions = document.documentElement.lang==='en'?[
  'Rooms, section lines and overall dimensions with north to the right',
  'Roof planes, three skylights, chimney and path from the creek',
  'Garden and entrance elevations with heights above the floor',
  'Sections through the living room and two bathrooms with skylights',
  'Bookcase at the east window, leather sofa and model elevation',
  'Gas fireplace, two cabinet fronts and section through the projecting ledge',
  'Dining room divider with a serving hatch, viewed from both sides'
 ]:[
  'Räume, Schnittlinien und Außenmaße mit Norden rechts',
  'Dachflächen, drei Oberlichter, Schornstein und Weg vom Bach',
  'Garten- und Eingangsseite mit Höhen über dem Fußboden',
  'Schnitte durch den Wohnraum und die beiden Bäder mit Oberlichtern',
  'Regal unter dem Ostfenster mit Ledersofa, Bücherreihen und Vergleich zum Modell',
  'Gaskamin, zwei Schrankfronten und ein Schnitt durch die vorspringende Platte',
  'Schrankwand mit Durchreiche vom Esszimmer und von der Küche aus'
 ];
 choices.forEach((choice, index) => {
  choice.onclick = event => {
   if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
   event.preventDefault();
   choices.forEach(item => item.removeAttribute('aria-current'));
   choice.setAttribute('aria-current', 'true');
   const name = choice.firstElementChild.textContent+' · '+choice.querySelector("b").textContent;
   byId('sheetName').textContent = name;
   preview.alt = name+' · '+descriptions[index];
   byId('openSheet').href = byId('svgFile').href = preview.src = choice.href;
  };
 });
 let zoom = 1;
 function scale(next) {
  const x = (pane.scrollLeft + pane.clientWidth / 2) / Math.max(1, pane.scrollWidth);
  const y = (pane.scrollTop + pane.clientHeight / 2) / Math.max(1, pane.scrollHeight);
  zoom = Math.max(1, Math.min(8, next));
  image.width = Math.round(Math.min(pane.clientWidth, pane.clientHeight * 420/297) * zoom);
  image.style.marginTop = Math.max(0, (pane.clientHeight - image.width * 297/420)/2)+'px';
  pane.scrollLeft = x * pane.scrollWidth - pane.clientWidth / 2;
  pane.scrollTop = y * pane.scrollHeight - pane.clientHeight / 2;
  byId('larger').disabled = zoom === 8;
  byId('smaller').disabled = zoom === 1;
 }
 function open(event) {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  image.src = preview.src;
  image.alt = preview.alt;
  byId('boxTitle').textContent = byId('sheetName').textContent;
  dialog.showModal();
  scale(1);
  if (pane.clientWidth < 750) {
   scale(2);
   pane.scrollLeft = 0;
  }
 }
 if (dialog.showModal) {
  byId('enlarge').hidden = false;
  byId('openSheet').onclick = byId('enlarge').onclick = open;
  for (const link of document.querySelectorAll('.interiorSheet')) {
   const sheet = [...choices].find(item => item.href === link.href);
   if (sheet) link.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    sheet.click();
    open(event);
   };
  }
  byId('closeBox').onclick = () => dialog.close();
  byId('larger').onclick = () => scale(zoom * Math.SQRT2);
  byId('smaller').onclick = () => scale(zoom / Math.SQRT2);
  window.addEventListener('resize', () => { if (dialog.open) scale(zoom); });
 }
})();

// Identical drawing frames make changes visible without moving the page.
{
 const variants = document.querySelectorAll('#variants a');
 const drawing = document.getElementById('elevationDrawing');
 const captions = document.documentElement.lang==='en'?[
  'Photo study with three narrow and three wide panes. Estimated sill height about 53 percent.',
  'First model with a wood strip beside the door and six plate courses below the window, or 40 percent.',
  drawing.alt
 ]:[
  'Fotostudie mit drei schmalen und drei breiten Scheiben. Geschätzte Brüstungshöhe rund 53 Prozent.',
  'Erster Entwurf mit Holzstreifen vor der Tür und sechs Plattenlagen Brüstung, entsprechend 40 Prozent.',
  drawing.alt
 ];
 variants.forEach((tab,i) => {
  tab.onclick = event => {
   if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
   event.preventDefault();
   variants.forEach(item => item.removeAttribute('aria-current'));
   tab.setAttribute('aria-current','true');
   drawing.alt = captions[i];
   drawing.src = tab.href;
  };
 });
}
