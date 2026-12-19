from g4 import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
import itertools,time
cache={}
def check(ps,full=True):
 boxes=[p.bounding_box()for p in ps];bad=[];ops=0
 def bb(b):return tuple(round(x,6) for x in (*b.min,*b.max))
 bs=list(map(bb,boxes))
 for i,j in itertools.combinations(range(len(ps)),2):
    a,c=ps[i],ps[j]
    if a.label[0]in 'P0' and c.label[0]in 'P0':continue
    if not full and (a.label[0]in 'P0' or c.label[0]in 'P0'):continue
    if any(min(bs[i][v+3],bs[j][v+3])-max(bs[i][v],bs[j][v])<.000001 for v in range(3)):continue
    k=(a.label,c.label,bs[i],bs[j])
    if k not in cache:
        op=BRepAlgoAPI_Common(a.wrapped,c.wrapped);op.Build();assert op.IsDone()
        m=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),m);cache[k]=abs(m.Mass());ops+=1
    v=cache[k]
    if v>1.e-6:
        bad.append([a.label,c.label,round(v,7)])
        print('!!',bad[-1],flush=True)
 return dict(bad=bad,booleans=ops,parts=len(ps))
if __name__=='__main__':
 for name in ['LOCK','OVER','EJECT','GUIDE']:
    a=stepstate(*loadcases()[name],cell_pack='test'not in sys.argv)
    print(name,len(a),flush=True);print(check(a)['booleans'],flush=True)

