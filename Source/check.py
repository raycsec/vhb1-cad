from build123d import *
import csv,sys, json,itertools,os
from OCP.BRep import BRep_Tool
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
def check(fn):
 root=import_step(fn)
 parts=list(root.solids()) if not fn.startswith('A3') else [s for g in root.children for s in g.children]
 counts=dict(Shell_half_front=1,Shell_half_rear=1,Shell_complete=4,Shell_bare=3,Seal=1,Top_plate=1,Carrier=1,Nickel=6,Main_PCB=37,FPC_FR4=31)
 assert len(parts)==counts.get(os.path.splitext(fn)[0],len(list(csv.reader(open('parts.csv',encoding='utf-8-sig'))))-1)
 tests=0
 coords={id(s):(s.bounding_box().min,s.bounding_box().max) for s in parts}
 print(fn,len(parts),root.bounding_box(),flush=True)
 out=dict(file=fn,size_mm=list(root.bounding_box().size),solid_count=len(parts),parts=[],interference_mm3={})
 for s in parts:
    test=BRepCheck_Analyzer(s.wrapped).IsValid()
    q=dict(part=s.label or str(len(out['parts'])+1),valid=test,faces=len(s.faces()),closed=all(BRep_Tool.IsClosed_s(x.wrapped) for x in s.shells()),volume_mm3=round(s.volume,5),bbox=[list(s.bounding_box().min),list(s.bounding_box().max)])
    print(q['part'],test,q['closed'],q['volume_mm3'],flush=True)
    out['parts'].append(q)
 for a,b in itertools.combinations(parts,2):
    lo1,hi1=coords[id(a)]
    lo2,hi2=coords[id(b)]
    if any(min(u,v)-max(i,j)<1e-6 for i,j,u,v in zip(lo1,lo2,hi1,hi2)):continue
    tests+=1
    c=BRepAlgoAPI_Common(a.wrapped,b.wrapped);c.Build()
    assert c.IsDone(),(a.label,b.label)
    g=GProp_GProps()
    BRepGProp.VolumeProperties_s(c.Shape(),g)
    if abs(g.Mass())>1e-7:
        out['interference_mm3'][a.label+' x '+b.label]=g.Mass()
 out['common_tests']=tests;print(tests,out['interference_mm3'],flush=True)
 open(fn+'.json','w').write(json.dumps(out,indent=2))
 assert all(p['closed'] and p['valid'] and p['volume_mm3']>0 for p in out['parts']) and not out['interference_mm3']
for name in sys.argv[1:]:check(name)


