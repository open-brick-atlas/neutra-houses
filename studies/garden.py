"""Export garden views from the actual parts and the viewer's WebGL renderer.

python -m studies.garden writes the model plates. The watercolours are distinct
editorial illustrations. The manifest ties both to the same reviewed geometry.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
from . import build

HERE = Path(__file__).parent
ROOT = HERE.parent
CAMERAS = {'kemper': (-.22,.245), 'lovell': (.42,.225)}
DRAW = """([rows,azimuth,elevation]) => {
 const surface=document.querySelector('canvas'), draw=makeRenderer(surface)
 if (!draw) throw new Error('WebGL 2 unavailable')
 const {width:W,height:H}=surface
 const c=Math.cos(azimuth),s=Math.sin(azimuth),t=Math.sin(elevation),v=Math.cos(elevation)
 const [w,d,z]=[0,1,2].map(i=>Math.max(...rows.map(p=>p[i]+p[i+3])))
 const h=.4*z
 const scale=Math.min(.945*W/(w*Math.abs(c)+d*Math.abs(s)),.92*H/((w*Math.abs(s)+d*Math.abs(c))*t+h*v))
 draw(rows,'garden',w,d,h,c,s,t,v,scale,W,H,false)
 return surface.toDataURL('image/webp',.94).split(',')[1]
}"""


def palette():
    return next(line for line in (HERE/'project.js').read_text(encoding='utf8').splitlines()
                if line.startswith('const palette='))


def manifest(name,parts):
    def sha(data):
        return hashlib.sha256(data).hexdigest()
    return dict(model=sha(json.dumps(parts,separators=(',',':')).encode()),
                renderer=sha((HERE/'renderer.js').read_bytes()),
                settings=sha((palette()+DRAW).encode()),
                camera=list(CAMERAS[name]), projection=sha((ROOT/name/'modell.webp').read_bytes()),
                illustration=sha((ROOT/name/'garten.webp').read_bytes()))


def render(browser,name,parts):
    tab=browser.new_page()
    try:
        tab.set_content('<canvas width="1860" height="846"></canvas>')
        tab.add_script_tag(content=palette()+'\n'+(HERE/'renderer.js').read_text(encoding='utf8'))
        data=base64.b64decode(tab.evaluate(DRAW,[parts,*CAMERAS[name]]))
        if data[8:12]!=b'WEBP':
            raise ValueError('Expected WebP')
        (ROOT/name/'modell.webp').write_bytes(data)
    finally:
        tab.close()


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_HEADLESS_SHELL'),
              args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
        for name in CAMERAS:
            parts=getattr(build,name)()
            render(browser,name,parts)
            (ROOT/name/'garden.json').write_text(json.dumps(manifest(name,parts),indent=2)+'\n',encoding='utf8')
        browser.close()
