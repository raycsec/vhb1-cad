"""Check the visible result after editing the two new fillet features, without saving over the design."""
import FreeCAD as App,Part,json
from pathlib import Path
D=App.openDocument(str(Path('A3.FCStd').resolve()))
def leaf():
 return next(o for o in D.Objects if hasattr(o,'Shape')and o.Visibility and o.Label.startswith('01  '))
front=leaf()
front.Shape.exportBrep(str(Path('control33.brep').resolve()))
def sample():
    D.recompute()
    assert front.Shape.isValid() and len(front.Shape.Solids)==1
    return [front.Shape.Volume,len(front.Shape.Faces)]
base=sample();changes={}
for name in ['ContactLedgeRound','RampFlankRound']:
    f=D.getObject(name)
    org=f.Edges
    f.Edges=[(i,.26,.26)for i,_,_ in org]
    changed=sample()
    assert abs(changed[0]-base[0])>.000001
    f.Edges=org
    restored=sample()
    assert abs(restored[0]-base[0])<.000001
    changes[name]=dict(original=base,at_026=changed,restored=restored)
Path('changecheck.json').write_text(json.dumps(changes,indent=2))
App.closeDocument(D.Name)
