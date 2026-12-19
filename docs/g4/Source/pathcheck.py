"""G4 assembly sequence screening, discrete poses, mm. No files outside the working directory."""
import sys
from pathlib import Path as P
sys.dont_write_bytecode=True

from build123d import *
from pathlib import Path as P
import json,math
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GProp import GProp_GProps
import hashlib
dock=P('output/G4_DOCK.step')
dock_digest=hashlib.sha256(dock.read_bytes()).hexdigest()
u=import_step(dock)
parts={a.label:a for g in u.children for a in g.children}
def get(*prefixes):
 return [a for label,a in parts.items() if label.startswith(prefixes)]
def same(*pre):
 a=get(*pre)
 assert len(a)==1
 return a[0]
def rot(a,x=0,y=0,z=0):
 b=a.moved(Location((x,y,z)));b.label=a.label
 return b
def bounds(a):return (*a.bounding_box().min,*a.bounding_box().max)
checks=[]
def path(name,movable,fixed,axis,offsets):
 n=0;issues=[]
 assert movable and fixed,(name,len(movable),len(fixed))
 mb=[bounds(a) for a in movable]
 idx='xyz'.index(axis)
 bbs=[bounds(a)for a in fixed]
 for k in offsets:
    for piece,bb0 in zip(movable,mb):
        q=None;b=list(bb0);b[idx]+=k;b[idx+3]+=k
        for a,bb in zip(fixed,bbs):
            if any(min(b[i+3],bb[i+3])-max(b[i],bb[i])<1e-6 for i in range(3)):continue
            if q is None:q=rot(piece,**{axis:k})
            op=BRepAlgoAPI_Common(q.wrapped,a.wrapped);op.Build();assert op.IsDone()
            m=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),m);n+=1
            if abs(m.Mass())>1e-6:issues.append((piece.label,a.label,k,round(abs(m.Mass()),6)))
 print(name,n,'pairs',len(issues),'issues',issues[:3],flush=True)
 checks.append(dict(test=name,axis=axis,positions_mm=offsets,boolean_pairs=n,interferences=issues))
assert len(get('A17'))==1 and len(get('A19'))==2
lo=same('L01')
split='L04'
a,d=lo,same('L04')
group=get('H11','L03','X')
assert len(get('X'))==1 and len(parts)==101 and len(get('B09'))==6
neg=[-5,-2,-1,-.80,-.60,-.45,-.35,-.25,-.20,-.15,-.125,-.10,-.075,-.05,-.025,-.005,0.]
pos=[-k for k in neg]
path('A17 axial feed from inlet',get('A17'),get('A01'),'z',[-72,-65,-60,-50,-40,-35,-25,-20,-15,-9,-7,-6,-5,-4,-3,-2,-1,-.50,-.20,-.10,-.05,-.02,-.01,0.])
path('A19 units from rear before A08 and A93',get('A19'),get('A01','A17','A91','A92','E9','H91'),'z',[5,3,2,1,.7,.5,.35,.2,.1,.05,.01,0.])
path('A08 and A93 after floor',get('A08','A93'),get('A19','A17'),'z',[6,5,4,3,2,1.5,1,.8,.6,.5,.4,.3,.2,.15,.12,.1,.07,.05,.03,.01,0])
path('L group into liner',get('L','X','H11'),get('A17','A01','A02','A03','A09','A15'),'y',neg)
path('A15 seat from contact side before FPC',get('A15'),get('A01','A17','A02','A03','A09'),'y',neg)
path('Latch L03 H11 module into upper seat',group,[a],'y',neg)
path('lower cap over module',[d],[a]+group,'y',neg)
needles=get('J','B_J','B09')
for label in ['B05','B06']:
    path(label+' axial slide on pins',get(label),needles+get('B01','B04','F01'),'y',pos)
    print(label,[(s,round(min(same(label).distance_to(i)for i in needles if i.label.endswith(s)),4))for s in ('body','tip','land')])
# Tray stage. +Y is toward the probe tip. The candidate blocks translate in -Y.
# Each cylinder below encloses the corresponding fixed probe in the moving block frame
# from its upper end down through the assembly approach. A stepped body is respected.
b07,b08=same('B07'),same('B08')
liners=[b07,b08]
path('B08 onto B07 feet from the rear',[b08],[b07],'y',[-1,-.5,-.34,-.30,-.25,-.20,-.15,-.10,-.05,-.02,-.01,-.005,0.])
path('B07 and B08 onto B05 on bench',liners,get('B05'),'y',[1,.5,.4,.35,.3,.25,.2,.15,.1,.05,.02,.01,.005,0.])
path('B07 and cap axial insertion, tip first',liners,needles+get('B01','B04','B06','F01'),'y',[4,2.7,2.35,2.,1.5,1.25,.95,.75,.58,.50,.41,.35,.30,.26,.22,.18,.14,.10,.06,.04,.02,.01,0.])
def cylinder_gauges():
    # Extend actual cylindrical surfaces down the insertion axis.
    y0=min(bounding.bounding_box().min.Y for bounding in liners)-.01
    for piece in get('J','B09'):
        bb=piece.bounding_box();center=bb.center()
        for idx,f in enumerate(piece.faces()):
            if f.geom_type!=GeomType.CYLINDER:continue
            zup=f.bounding_box().max.Y
            if zup<=y0:continue
            sa=BRepAdaptor_Surface(f.wrapped).Cylinder()
            origin=sa.Location();radius=sa.Radius()
            assert abs(sa.Axis().Direction().Y())>.99999
            m=Solid.make_cylinder(radius,zup-y0,Plane(origin=(origin.X(),y0,origin.Z()),z_dir=(0,1,0)))
            m.label=piece.label+'_full_stroke_'+str(idx)
            yield m
gauges=list(cylinder_gauges())
path('B07 full axial sweep, stepped probe gauge',liners,gauges,'y',[0.])
bush_clearances=[]
for sleeve in liners:
    c=dict(label=sleeve.label)
    for suffix in ('body','tip','bond'):
        c[suffix+'_swept_gap_mm']=round(min(sleeve.distance_to(i)for i in gauges if '_'+suffix+'_full_stroke_' in i.label),6)
    c['A17_gap_mm']=round(sleeve.distance_to(same('A17')),6)
    c['B05_gap_mm']=round(sleeve.distance_to(same('B05')),6)
    print('sleeve',c,flush=True)
    bush_clearances.append(c)
side=[8,5,4,3.5,3.20,3.14,3.12,3.02,2.95,2.60,2.20,2.05,1.5,1.25,1.1,1.,.9,.75,.6,.4,.2,.15,.10,.05,.02,.01,0.]
initial=get('A17','A19','A01','A02','A03','A09','A10','A11','A12','A13','A14','A15','B','J','F','H11','X','K','R','L','A91','A92','A93')
for sign in [-1,1]:
 def on(*prefixes):return [i for i in get(*prefixes)if sign*i.bounding_box().center().X>0]
 offs=[k*sign for k in side]
 path('A04 side '+str(sign),on('A04'),initial,'x',offs)
 path('C01 side '+str(sign),on('C01'),initial+on('A04','A05','A06'),'x',offs)
 path('A07 side '+str(sign),on('A07'),initial+on('A04','A05','A06','C01'),'x',offs)
path('C02 entry',get('C02','C03'),get('A17','A01','A04','A05','A06','A07','C01'),'z',[-k for k in side])
path('A21 entry',get('A21'),get('A17','A01','A04','A05','A06','A07','C01','C02','C03'),'z',[-10,-9,-8,-7,-6,-5,-4,-3,-2,-1,-.5,-.1,-.01,0])
path('B07 and B08 approach via liner opening and 0.58 return',liners,get('A01','A17','A09','A10','A11'),'y',[-5,-3,-2,-1,-.5,-.2,0.,.05,.10,.15,.20,.24,.28,.32,.36,.40,.44,.48,.52,.56,.58])
path('B module into shell',get('J','B','F'),get('A17','A01','A02','A03','A09','A10','A11','A15'),'y',neg)
summary=dict(dock_parts_count=len(parts),source_sha256=dock_digest,source=dock.name,cover=split,tests=checks)
lock=P('output/G4_LOCK.step')
summary['lock_parts_count']=sum(len(g.children) for g in import_step(lock).children)
assert summary['dock_parts_count']+8==summary['lock_parts_count']
assert dock_digest==hashlib.sha256(dock.read_bytes()).hexdigest()
summary['lock_sha256']=hashlib.sha256(P('output/G4_LOCK.step').read_bytes()).hexdigest()
summary['pose_count']=sum(len(row['positions_mm'])for row in summary['tests'])
summary['exact_boolean_pairs']=sum(row['boolean_pairs']for row in summary['tests'])
summary['interference_count']=sum(len(row['interferences'])for row in summary['tests'])
summary['volume_threshold_mm3']=1e-6
summary['B07']=bush_clearances
summary['scope']='Discrete axial assembly checks in unloaded alignment. No fixture or tolerance model.'
P('build_G4R_checks.json').write_text(json.dumps(summary,indent=1),'utf8')







