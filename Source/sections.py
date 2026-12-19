"""Cross sections read from A3.step. The displayed paths are discretized only in the review graphics."""
import numpy as np,json,math,csv
from build123d import *
from pathlib import Path as P
root=import_step('A3.step')
rows=list(csv.reader(open('parts.csv',encoding='utf-8-sig')))[1:]
parts=[s for g in root.children for s in g.children]
def tag(s):return s.label.split('_')[0]
lookup={tag(s):s for s in parts}
assert len(lookup)==len(parts)
bb=[s.bounding_box()for s in parts]
def wirepath(wire):
    lines=[]
    for e in wire.edges():
        count=2 if e.geom_type==GeomType.LINE else max(6,min(200,math.ceil(e.length/.14)+1))
        lines.append(np.array([tuple(p)[:2] for p in e.positions(np.linspace(0,1,count))]))
    seq=lines.pop(0)
    while lines:
        d,i,j=min((np.linalg.norm(seq[-1]-line[k]),i,k) for i,line in enumerate(lines)for k in (0,-1))
        assert d<.001, (d,i,j)
        nxt=lines.pop(i)
        seq=np.vstack([seq,(nxt if j==0 else nxt[::-1])[1:]])
    assert np.linalg.norm(seq[-1]-seq[0])<.001
    return 'M'+' '.join('%.4f,%.4f'%tuple(v)for v in seq[:-1])+'Z'
def draw(z):
    outlines=[]
    for s,b,row in zip(parts,bb,rows):
        if not b.min.Z<z<b.max.Z:continue
        cut=s.intersect(Plane.XY.offset(z))
        if not cut:continue
        color={'E':'#cedbb2','F':'#cedbb2','A':'#727d85','H':'#bf8345','W':'#213e53','J':'#e36c3a','K':'#077d72'}[row[1][0]]
        color={'wrap':'#608437','gold':'#f4b942','fr4':'#ecbc60','tin':'#b9c3ce','amber':'#e5a53f','seat':'#434e56','bond':'#455968','paper':'#edeecf'}.get(row[3],color)
        for f in cut.faces():
            d=''.join(wirepath(w)for w in f.wires())
            outlines.append(f'<path d="{d}" fill="{color}" fill-rule="evenodd" stroke="#1e3745" stroke-width=".015" data-p="{tag(s)}"><title>{row[2]}</title></path>')
    print(z,len(outlines),flush=True)
    return ''.join(outlines)
zs=[2.10,11.58,19.42,26.00,35.25,43.10,47.79,53.75,61.80,64.85,66.83]
slices={str(z):draw(z)for z in zs}
P('slices.json').write_text(json.dumps(slices))
# Linear distances from the actual STEP. Zero distances are mechanical contact, not netlist tests.
contacts=[]
for p in ['W01 CL2','W01 CR2','W01 F02','W01 R01','W01 T01','W01 F01','F01 F02','F01 R01','L1 CL3','L1 CR5','L2 CL5','L3 CR3','L1 R01','L3 R01','L4 F01','L2 L5','L5 L6','L4 L6']+['F01 P%d'%k for k in range(1,5)]+['F01 D%d'%k for k in range(1,6)]+['R01 D%d'%k for k in range(1,6)]+['R08 R09','R08 R10','R09 R01','R10 R01','01 04','02 04','01 03','02 03','01 02']:
    aa,bb=p.split();d=lookup[aa].distance_to(lookup[bb])
    print(p,'%.6f'%d,flush=True)
    contacts.append([aa,bb,round(d,6)])
with open('fit_check.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['实体 1','实体 2','CAD 最小间距 / mm']);w.writerows(contacts)
sph={tag(s):len(s.faces().filter_by(GeomType.SPHERE)) for s in parts if tag(s) in ['L1','L2','L3','L4']}
print(sph,flush=True)
assert sph==dict(L1=12,L2=8,L3=8,L4=4)
assert all(x[2]<.0001 for x in contacts[2:])
assert abs(contacts[0][2]-.1)<.0001 and abs(contacts[1][2]-.1)<.0001
print('PASS')
