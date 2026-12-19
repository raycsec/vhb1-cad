"""Check the split assembly path in G4_LOCK local coordinates.
python guide_access.py ../G4_LOCK.step
Discrete rigid-body tests at installed H11 length. No spring fit or thermal model.
"""
from pathlib import Path
import csv,sys,itertools,hashlib
from build123d import import_step,Location
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
src=Path(sys.argv[1]);out=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
out.mkdir(parents=True,exist_ok=True)
root=import_step(src)
def leaves(a):
    if not a.children: yield a
    for c in a.children:yield from leaves(c)
parts={p.label[:3]:p for p in leaves(root) if p.label[:3] in ('X01','L01','L04','L03','H11')}
assert len(parts)==5
assert abs(parts['L04'].bounding_box().max.Y+10.71)<1e-4,'Use the standalone module in local coordinates.'
def volume(u,v):
    op=BRepAlgoAPI_Common(u.wrapped,v.wrapped);op.Build()
    if not op.IsDone():raise RuntimeError('Intersection failed')
    props=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),props)
    return abs(props.Mass())
shuttle=['X01','L03','H11']
table=[['阶段','距就位面 mm','移动件','参考件','重叠体积 mm³','超过阈值','STEP SHA256']]
digest=hashlib.sha256(src.read_bytes()).hexdigest()
for label,mobile,fixed in [('总成入 L01',shuttle,['L01']),('扣合 L04',['L04'],['L01']+shuttle)]:
    for depth in [2.,1.4,1.,.8,.6,.4,.3,.26,.25,.20,.16,.12,.10,.08,.05,.02,.01,.005,.0]:
        for a,b in itertools.product(mobile,fixed):
            v=volume(parts[a].moved(Location((0,-depth,0))),parts[b])
            table.append([label,depth,a,b,round(v,10),int(v>1e-6),digest])
with (out/'guide_access.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table)
print('tested',len(table)-1,'interferences',sum(r[5]for r in table[1:]))
print('peak',max(table[1:],key=lambda r:r[4]))

