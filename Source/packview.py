import json,csv,gzip,base64,subprocess
from pathlib import Path as P
subprocess.run(['node','node_modules/esbuild/bin/esbuild','view.js','--bundle','--minify','--outfile=stage.js'],check=True)
src=P('view.html').read_text(encoding='utf8')
src=src.replace('__JS__',P('stage.js').read_text(encoding='utf8').replace('</script','<\\/script')).replace('__ROWS__',json.dumps(list(csv.reader(open('parts.csv',encoding='utf-8-sig')))[1:],ensure_ascii=False)).replace('__WELDS__',json.dumps(list(csv.reader(open('welds.csv',encoding='utf-8-sig')))[1:],ensure_ascii=False)).replace('__MODEL__',base64.b64encode(gzip.compress(P('A3_PBR.glb').read_bytes(),compresslevel=3)).decode())
src=src.replace('__PLATE07__',base64.b64encode(P('Plate07.png').read_bytes()).decode())
P('A3_classic.html').write_text(src,encoding='utf8')
