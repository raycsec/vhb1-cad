from pathlib import Path as P
import json, gzip, csv, base64, shutil, subprocess, sys
# Build in Web/ after npm ci. The offline page has no network dependencies.
local = P("cad").is_dir()
root=P('.') if local else P('..')
cad=P('cad') if local else root/'Source'
docs=root/'docs'
docs.mkdir(exist_ok=True)
def lines(f):return list(csv.reader(open(f,encoding='utf-8-sig')))[1:]
def read(f):return P(f).read_text(encoding='utf8')
meta={'explain':json.loads(read(cad/'face_sources.json')),'map':json.loads(read(cad/'face_map.json')),'basis':json.loads(read(cad/'part_sources.json')),'sources':json.loads(read('sources.json')),'rows':lines('cad/parts.csv' if local else root/'parts.csv'),'welds':lines('cad/welds.csv' if local else root/'Report/welds.csv'),'art':[[k,read((P("Marks") if local else cad/'Marks')/(k+'.svg'))]for k in ['Li-ion','R39121','BatteryReturn','PSE','PCT','KC','CE','BIS','WEEE','UR','UKCA']]}
P('meta.json').write_text(json.dumps(meta,ensure_ascii=False),encoding='utf8')
subprocess.run(['node','node_modules/esbuild/bin/esbuild','main.js','--bundle','--minify','--outfile=viewer.bundle.js'],check=True)
occt=P('node_modules/occt-import-js/dist')
for s,k in [(cad/'Plate07.png','plate07.png'),(occt/'occt-import-js.js','step.js'),(occt/'license.occt-import-js.txt','license.occt-import-js.txt'),(occt/'license.occt.txt','license.occt.txt'),(P('node_modules/three/LICENSE'),'license.three.txt'),(P('node_modules/lucide/LICENSE'),'license.lucide.txt')]:
    shutil.copyfile(s,docs/k)
for f,k in [((cad if local else root)/'A3_PBR.glb','battery.bin'),(occt/'occt-import-js.wasm','kernel.bin')]:
    if '--quick' not in sys.argv or not (docs/k).exists():(docs/k).write_bytes(gzip.compress(f.read_bytes(),compresslevel=4,mtime=0))
src=read('index.tpl').replace('__STYLE__',read('style.css')).replace('__APP__',read('viewer.bundle.js').replace('</script','<\\/script'))
(docs/'.nojekyll').touch()
(docs/'index.html').write_text(src.replace('__DATA__',''),encoding='utf8')
if '--quick' not in sys.argv:
    embedded=''.join('<script type="application/octet-stream" id="'+k+'">'+base64.b64encode((docs/k).read_bytes()).decode()+'</script>'for k in ['battery.bin','plate07.png','kernel.bin','step.js'])
    (root/'A3_view.html').write_text(src.replace('__DATA__',embedded),encoding='utf8')
