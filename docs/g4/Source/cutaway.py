from g4 import *
import base64
def enc(a):return base64.b64encode(a.tobytes()).decode()
cut=box(-.15,2.05,-12,-7.78,58.2,62.80)
src=import_step(out/'G4_LOCK.step')
display=[];step=[]
for group in src.children:
 for o in group.children:
    n=o.label
    if not n.startswith(('P','J01','J02','B','F01','01__','A17')):continue
    if n.endswith('tip'):part=o
    else:
        part=o.intersect(cut)
        if part is None or not len(part.solids()):continue
        part=Compound(children=list(part.solids()))
    assert part.is_valid
    part.label=n;part.color=o.color
    step.append(part)
    v,t=part.tessellate(.003,.08)
    display.append([n,enc(np.array([list(q)for q in v],dtype='<f4')),enc(np.array(t,dtype='<u2'))])
print([w[0]for w in display])
export_step(Compound(children=step,label='Section J01 J02'),out/'G4_PINS_SECTION.step')
assert all(x.is_valid for x in import_step(out/'G4_PINS_SECTION.step').solids())
P('section.json').write_text(json.dumps(display))


