"""Inspect the exported STEP solids, not viewer geometry. Dimensions in mm."""
from g4 import *
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
from collections import Counter
import hashlib
dock=import_step(out/'G4_DOCK.step')
parts=[x for c in dock.children for x in c.children]
face=[x for x in parts if x.label.startswith(('A17','A19'))]
assert len(face)==3
export_step(Compound(children=face,label='G4_WELL'),out/'G4_WELL.step')
assert len(import_step(out/'G4_WELL.step').solids())==3
def tool(ps):
 r=IntCurvesFace_ShapeIntersector()
 r.Load(Compound(children=ps).wrapped,1e-7)
 def cast(pos,dir,end=17):
    r.Perform(gp_Lin(gp_Pnt(*pos),gp_Dir(*dir)),0,end)
    return sorted(r.WParameter(i+1) for i in range(r.NbPnt()))
 return cast
probe=tool([o for o in face if o.label.startswith('A17')])
body=tool([o for o in cell() if o.label.startswith(('01','02'))])
seat=tool([o for o in parts if o.label.startswith(('A0','A9','A19'))])
holes=[(round(7.5-p['u'],4),round(66.4-p['v'],4))for p in board['pads'] if p['id'].startswith('J')]
def kind(x,y,z):
 if y<0:
    if math.hypot(max(0,abs(x-2.16)-1.81),max(0,abs(z-15.5)-.14))<.901:return 'XM2'
    if 47.419<z<62.861 and -3.251<x<3.651 and window((x,0,z),(0,-1,0)):return 'B07'
 if z>=63.70 and y>0 and abs(x)>14:
    dx=abs(x)-15.65;dy=y-5.70;t=min(1,max(0,(dx*3.65+dy*3.05)/(3.65**2+3.05**2)))
    if math.hypot(dx-3.65*t,dy-3.05*t)<1.301:return 'E91'
 return 'other'
window=tool([shroud.port(box)])
block=tool([x for x in parts if x.label.startswith(('B07','J0','B09'))])
rays=[]
for s in [-1,1]:
 for x in np.arange(-10.20,10.21,.20):rays.append((float(x),0,0,s))
 for a in np.arange(-89.5,90,.999999):rays.append((10.25*s,0,math.cos(math.radians(a))*s,math.sin(math.radians(a))))
data=dict(source='G4_DOCK.step',sha256=hashlib.sha256((out/'G4_DOCK.step').read_bytes()).hexdigest(),units='mm',section_rays=len(rays),probe_centers_XZ=holes,sections=[])
b=Counter();uncovered=[];wall=[]
for z in [2.81,3.8,4.4,4.95,5.28,5.35,8.5,12.,14.6,15.41,15.59,16.4,18.55,22.2,24,27.35,33.75,38.61,44.9,47.9,49.015,50.125,51.255,53.535,54.99,56.735,59.015,60.145,61.255,63.69,63.71,64.24,66.5,68.38,69.98,70.11]:
 seen=Counter();gaps=[];gauge=[]
 for x,y,dx,dy in rays:
    hits=probe((x,y,z),(dx,dy,0))
    if hits:
        seen['wall']+=1
        gauge.append(hits[-1]-hits[0])
        if z<=68.38:
            hit=body((x,y,z),(dx,dy,0))
            if hit:gaps.append(hits[0]-hit[-1])
    else:
        c=kind(x+dx*10.285,dy*10.285,z)
        seen[c]+=1
        if c=='other':uncovered.append((x,y,z,dx,dy))
        if c=='B07':
            b['occupied' if block((x,y,z),(dx,dy,0)) else 'slide_clearance']+=1
        if c=='E91':
            b['shielded' if seat((x,y,z),(dx,dy,0)) else 'unshielded']+=1
 b.update(seen)
 if gaps:assert min(gaps)>-1.e-4,(z,min(gaps))
 data['sections'].append(dict(z=z,hits=dict(seen),min_gap=round(min(gaps),6) if gaps else None,wall_radial_min=round(min(gauge),6)))
print(b,uncovered[:3],flush=True)
data['rays']=len(rays)*len(data['sections']);data['total']=dict(b);data['unexplained']=uncovered
# Check the coverage of the floor, separately from the ejector and stop holes.
front=tool([x for x in face if x.label.startswith('A19a')])
cnt=Counter()
for x in np.arange(-20.46,20.5,.20):
 for y in np.arange(-10.29,10.26,.20):
    if math.hypot(max(0,abs(x)-10.25),y+.035)>10.285:continue
    if front((x,y,69.5),(0,0,1),1):cnt['floor']+=1;continue
    dx=abs(x)-15.65;dy=y-5.70;t=min(1,max(0,(dx*3.65+dy*3.05)/(3.65**2+3.05**2)))
    if math.hypot(dx-3.65*t,dy-3.05*t)<1.211:cnt['E91']+=1
    elif math.hypot(abs(x)-13.10,y-5.80)<1.211:cnt['A93']+=1
    else:cnt['other']+=1
print('floor',cnt)
data['end']=dict(cnt)
data['sleeve_B07_slide_clearance']=.13
data['barrel_bond_radial']=.070
data['B07_gap_to_battery']={}
housing=next(x for x in parts if x.label.startswith('B07'))
front=next(x for x in cell()if x.label.startswith('01__'))
for e in [-14,-7,-3,-1,0,.18,.7,1.34,1.50,1.56]:
    q=move(front,z=e)
    data['B07_gap_to_battery'][e]=round(move(housing,y=(.58 if e==0 else 0)).distance_to(q),6)
    if e==0:data['B07_gap_to_battery']['retracted']=round(housing.distance_to(q),6)
print('shoe to pack gap',data['B07_gap_to_battery'])
for name in ('LOCK','SEAT','EJECT'):
    r=import_step(out/('G4_'+name+'.step'))
    pins=[x for c in r.children for x in c.children if x.label.startswith(('B','J','F','P'))]
    export_step(Compound(children=pins,label='G4_Pin_Cassette_'+name),out/('G4_PINS_'+name+'.step'))
    if name=='LOCK':
        a=next(x for c in r.children for x in c.children if x.label.startswith('X01'))
        export_step(Compound(children=[copy.deepcopy(a.solids()[0])],label='XM2'),out/'XM2_7075_R012.step')
        assert abs(import_step(out/'XM2_7075_R012.step').volume-a.volume)<1e-5

data['description']='CAD sections sampled in fixed A3 nominal location. Relief inside original groove is part of the pack. The ejector guide is checked radially, not for water or dust tightness.'
(out/'wall.json').write_text(json.dumps(data,indent=1))
assert not uncovered and cnt['other']==0


