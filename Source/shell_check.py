"""Probe the actual STEP on inner-wall rays. Measurements here test the model, not the object."""
from build123d import import_step,Axis
import json,math
from pathlib import Path
p=json.loads(Path('interior.json').read_text(encoding='utf8'))
h=json.loads(Path('VHB1_dimensions.json').read_text(encoding='utf-8-sig'))['height']
results={}
front=import_step('Shell_half_front.step')
rear=import_step('Shell_half_rear.step')
def surface(part,x,z):
    points=part.intersect(Axis((x,0,z),(0,1,0)))
    return min((v.Y for v in points.vertices()),key=abs)
d1=p['front_ramp_start_d'];d2=p['front_ramp_end_d']
rise=p['front_inner_lip_y']-p['front_inner_flat_y'];slope=rise/(d2-d1)
results['ramp_angle_deg']=round(math.degrees(math.atan(slope)),5)
results['ramp_y_mm']={}
for d in (1.9,2.9,4.0):
    obs=surface(front,0,h-d);expected=p['front_inner_lip_y']-slope*(d-d1)
    assert abs(obs-expected)<1e-5
    results['ramp_y_mm'][str(d)]=round(obs,6)
for key,x,z in [('rail',3.15,65),('lug',4.35,62),('stop',0,56.3),('cross',0,58.28),('web',0,57)]:
    heights=[p['rear_land_y']-surface(rear,u,z)for u in sorted({-x,x})]
    assert all(abs(a-p['jack_'+key+'_height'])<1e-5 for a in heights)
    results[key+'_height_mm']=[round(a,5)for a in heights]
root=import_step('A3.step')
members={s.label.split('_')[0]:s for g in root.children for s in g.children}
for pair in ('01 F01','01 F02','01 W01','02 R01','02 R08','02 R09','02 R10'):
    a,b=pair.split()
    results[pair+'_gap_mm']=round(members[a].distance_to(members[b]),6)
Path('shell_check.json').write_text(json.dumps(results,indent=2))
print(results)
