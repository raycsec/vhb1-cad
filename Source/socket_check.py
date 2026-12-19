"""Read the produced STEP. Verify the through slot, rear clearance and terminal connections."""
from build123d import import_step, Plane, Solid
import json, csv
from pathlib import Path as P
I=json.loads(P('interior.json').read_text(encoding='utf8'))
def box(a,b,c,d,e,f):return Solid.make_box(b-a,d-c,f-e,Plane(origin=(a,c,e)))
def common_volume(a,b):
    cut=a.intersect(b)
    return sum(s.volume for s in cut.solids()) if cut else 0
def inspect(path):
    objs={s.label.split('_')[0]:s for g in import_step(path).children for s in g.children}
    assert len(objs)==94 and 'R07' not in objs
    pcb,case=objs['R01'],objs['R08']
    bounds=pcb.bounding_box()
    y=I['rear_inner'];t=I['rear_thickness'];x=I['jack_case_width']/2
    assert abs(bounds.min.Y-y)<1e-5 and abs(bounds.max.Y-(y+t))<1e-5
    assert len(pcb.solids())==1
    full=box(-x,x,y-.25,y+t+.25,I['jack_slot_root_z']+I['jack_slot_root_r'],67)
    back=box(-2.48,2.48,5.27,y-.001,57.40,66.43)
    checks={'board_thickness_mm':bounds.size.Y,'slot_PCB_volume_mm3':common_volume(pcb,full),'back_PCB_volume_mm3':common_volume(pcb,back),'shield_to_PCB_mm':case.distance_to(pcb)}
    assert checks['slot_PCB_volume_mm3']<1e-8 and checks['back_PCB_volume_mm3']<1e-8
    assert abs(checks['shield_to_PCB_mm']-I['jack_edge_gap'])<1e-5
    for tag in ['R09','R10']:
        for b in ['R01','R08']:
            gap=objs[tag].distance_to(objs[b]);assert gap<1e-6;checks[tag+'_to_'+b+'_mm']=gap
    for z in (60.1,61.8,64.85,66.1):
        sec=pcb.intersect(Plane.XY.offset(z))
        edges=sorted([f.bounding_box()for f in sec.faces()],key=lambda b:b.min.X)
        assert len(edges)==2
        width=edges[1].min.X-edges[0].max.X
        assert abs(width-(2*x+2*I['jack_edge_gap']))<1e-5
        checks['slot_at_Z'+str(z)+'_mm']=width
    return {k:round(v,6)for k,v in checks.items()}
if __name__=='__main__':
    result={s:inspect(s)for s in ['A3.step','A3_marked.step']}
    print(result,flush=True)
    P('socket_check.json').write_text(json.dumps(result,indent=2),encoding='utf8')
