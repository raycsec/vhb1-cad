"""Reload the STEP and GLB, check the correspondence independently of the mesher."""
from build123d import import_step,Vertex
from pathlib import Path
from collections import Counter
import numpy as np,struct,json,csv,hashlib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRep import BRep_Tool
j=lambda f:json.loads(Path(f).read_text('utf8'))
def read(n):return list(csv.reader(open(n+'.csv',encoding='utf-8-sig')))[1:]
step=import_step('A3.step');data=j('face_map.json');top=j('topology.json')
buf=Path('A3_PBR.glb').read_bytes()
n=struct.unpack_from('<I',buf,12)[0];g=json.loads(buf[20:20+n]);base=n+28
def arr(k):
    a=g['accessors'][k];b=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],a['count']*(3 if a['type']=='VEC3'else 1),offset=base+b.get('byteOffset',0)+a.get('byteOffset',0))
surfaces={(r[0],int(r[1])):r for r in read('faces')}
edges={(r[0],int(r[1])):r for r in read('edges')}
points={(r[0],int(r[1])):r for r in read('vertices')}
stats=[];lengths=[];diag=[];deg=0
for m,s in zip(g['meshes'],[s for group in step.children for s in group.children],strict=True):
    k=s.label.split('_')[0];d=data[k];ff=s.faces()
    assert m['name']==s.label and len(ff)==len(d['f'])
    used=set()
    for prim,ranges in zip(m['primitives'],d['p'],strict=True):
        xyz=arr(prim['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1000,-1000,1000]
        ids=arr(prim['indices']).reshape(-1,3);t=0
        for end,i in ranges:
            row=surfaces.pop((k,i));assert i not in used and end-t==int(row[-2])
            used.add(i);f=ff[i-1];assert f.geom_type.name==row[2] and abs(f.area-float(row[4]))<1e-5
            tri=xyz[ids[t:end]];u=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            centroids=tri.mean(axis=1);a=int(np.argmax(np.linalg.norm(u,axis=1)))
            dist=[f.distance_to(Vertex(*centroids[z])) for z in sorted({a,0,len(tri)//2,len(tri)-1})]
            diag.append([k,i,end-t,len(dist),round(max(dist),8)])
            lengths+=dist;t=end
        assert t==len(ids)
    assert len(used)==len(ff)
    adj=Counter(e for r in (data[k]['f'])for e in r[3])
    for i,v in enumerate(s.vertices(),1):
        xyz=list(map(float,points.pop((k,i))[2:5]));assert v.is_valid and adj[i] and np.linalg.norm(np.array(xyz)-list(v.center()))<.000002
    for i,e in enumerate(s.edges(),1):
        row=edges.pop((k,i));assert e.is_valid and abs(float(row[3])-e.length)<.000001
        if BRep_Tool.Degenerated_s(e.wrapped):deg+=1
    stats.append(k)
assert not points and not edges and not surfaces and len(stats)==len(data)==94
with open('face_samples.csv','w',encoding='utf-8-sig',newline='') as out:
    csv.writer(out).writerows([['实体','面','网格三角数','抽样数','样点到 STEP 裁剪面最大间距 mm']]+diag)
q=dict(parts=len(stats),faces=len(diag),edges=top['edges'],vertices=top['vertices'],degenerated_edges=deg,triangle_centres=len(lengths),p95_mm=np.percentile(lengths,95),max_mm=max(lengths),worst=sorted(diag,key=lambda r:-r[-1])[:5],GLB=hashlib.sha256(buf).hexdigest())
assert q['GLB']==top['GLB_SHA256']
print(q)
Path('mapping_check.json').write_text(json.dumps(q,indent=2))
