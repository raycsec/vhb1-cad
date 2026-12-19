from build123d import *
from pathlib import Path as P
import json,math,numpy as np,ezdxf
q=import_step('Shell_complete.step')
fs=[f for s in q.solids() for f in s.faces()if f.bounding_box().size.Y<1e-5 and abs(f.center().Y)<1e-5]
assert len(fs)==2
touch=fs[0].intersect(fs[1]).faces()
print(len(touch),fs[0].area,fs[1].area,sum(f.area for f in touch))
assert abs(fs[0].area-sum(f.area for f in touch))<.0001
f=touch[0];f.label='Y0 mating face | potential joint only'
export_step(f,'Contact_Y0.step')
def path(w):
    edges=[]
    for e in w.edges():
        count=2 if e.geom_type==GeomType.LINE else max(8,min(150,math.ceil(e.length/.045)+1))
        edges.append(np.array([(p.X,68.40-p.Z) for p in e.positions(np.linspace(0,1,count))]))
    a=edges.pop()
    while edges:
        dist,i,k=min((np.linalg.norm(e[k]-a[-1]),i,k) for i,e in enumerate(edges)for k in (0,-1))
        assert dist<.001
        e=edges.pop(i);a=np.vstack((a,(e if k==0 else e[::-1])[1:]))
    return 'M'+' '.join('%.5f,%.5f'%tuple(x)for x in a[:-1])+'Z'
P('seam.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -22 70 44"><g transform="rotate(-90) translate(-.01 .01) scale(-1 1)"><path d="' + ''.join(path(w)for w in f.wires()) + '" fill="#e0873e" stroke="#763715" stroke-width=".04" fill-rule="evenodd"/></g></svg>')
dx=ExportDXF();dx.add_layer('Y0_MATING_XZ');dx.add_shape(Plane.XZ.to_local_coords(f),layer='Y0_MATING_XZ');dx.write('Contact_Y0.dxf')
x=ezdxf.readfile('Contact_Y0.dxf');assert not x.audit().has_errors
print('DXF',len(x.modelspace()))
P('seam_check.json').write_text(json.dumps(dict(plane='Y=0',front=fs[0].area,rear=fs[1].area,common_mm2=f.area,edges=len(f.edges()),wires=len(f.wires()),exported_face_mm2=import_step('Contact_Y0.step').area)))
