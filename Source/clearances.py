"""Screen every unordered part pair in the plain A3 STEP. Distances are for the unloaded model."""
from build123d import import_step
from itertools import combinations
from pathlib import Path
import json,math,csv
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
assembly=import_step('A3.step')
solids={s.label.split('_')[0]:s for g in assembly.children for s in g.children}
def bbox(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s.wrapped,b,False,True);return b
boxes={k:bbox(s) for k,s in solids.items()}
r=[['零件 A','零件 B','包围盒间距下界 mm','近邻面间距 mm','筛查结果','A X','A Y','A Z','B X','B Y','B Z']]
for i,(a,b)in enumerate(combinations(solids,2)):
 lower=boxes[a].Distance(boxes[b])
 if lower>2.0:r.append([a,b,round(lower,6),'','包围盒间距大于 2 mm']);continue
 q=BRepExtrema_DistShapeShape(solids[a].wrapped,solids[b].wrapped)
 assert q.IsDone() and q.NbSolution()>0
 gap=q.Value()
 r.append([a,b,round(lower,6),round(gap,7),'接触或数值近零' if gap<1e-5 else '有间隙',*[round(t,6)for p in [q.PointOnShape1(1),q.PointOnShape2(1)]for t in p.Coord()]])
assert len(r)==4372
with open('clearances.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(r)
gaps=[x[3]for x in r[1:]if x[3]!='']
summary={'all_pairs':len(r)-1,'examined':len(gaps),'contact':sum(a<1e-5 for a in gaps),'positive':sum(a>=1e-5 for a in gaps),'box_exclusion':len(r)-1-len(gaps),'min_nonzero_mm':min(t for t in gaps if t>=1e-5)}
Path('clearances.json').write_text(json.dumps(summary,indent=2))
print(summary)
