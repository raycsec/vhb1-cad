from pathlib import Path as P
import os,json,subprocess,shutil
nod=P('../web3/node_modules').resolve()
if not nod.exists():nod=P('node_modules').resolve()
os.environ['NODE_PATH']=str(nod)
rd=lambda n:P(n).read_text('utf-8-sig')
def js(n):return json.loads(rd(n))
art=['meshes.json','G4_HUB.mesh.json','G4_SOLO.mesh.json','G4_SLIM.mesh.json','cu.json','curve.json','fit.json','G2_FPC.json','G1_path.json']
d=dict(zip(['mesh','stack','solo','slim','cu','curve','fit','board','roll'],map(js,art)))
d['section']=js('section.json')
assert len(d['mesh'])==105 and len(d['board']['pads'])==6
subprocess.run(['node',str(nod/'esbuild/bin/esbuild'),'viewer.js','--bundle','--minify','--outfile=app.js'],check=True)
pub=P('web');pub.mkdir(exist_ok=True)
if P('B01.png').exists():shutil.copyfile('B01.png',pub/'B01.png')
html=rd('template4.html').replace('__DATA__',json.dumps(d,separators=(',',':'),ensure_ascii=False)).replace('__JS__',rd('app.js').replace('</script','<\\/script'))
(pub/'index.html').write_bytes(html.encode())
print('page',len(html))
