import FreeCAD as App,Part, Sketcher, json
from pathlib import Path
file=Path(__file__).parent/'A3.FCStd'
folder=file.parent
f=open(folder/'final-check.log','w',encoding='utf8')
def say(*a):print(*a,file=f,flush=True)
def reload():
    doc=App.openDocument(str(file))
    for o in doc.Objects:
        if o.TypeId.startswith('Sketcher') or o.TypeId=='Part::Fillet':o.touch()
    doc.recompute()
    return doc
doc=reload()
def stat(s):
    bad=[o.Name for o in doc.Objects if 'Invalid' in o.State or 'Error' in o.State]
    leaves=[o for o in doc.Objects if o.Visibility and o.TypeId!="App::DocumentObjectGroup" and hasattr(o,"Shape")]
    ok=[o.Name for o in leaves if not o.Shape.isNull() and o.Shape.isValid() and len(o.Shape.Solids)==1]
    say(s, len(leaves),len(ok),bad,doc.SeatRound003.Shape.Volume,doc.PadRound.Shape.Volume)
    if len(ok)!=len(json.loads((folder/'colors.json').read_text())) or bad:raise ValueError('Failed '+s)
stat('Original')
say('Range',Part.makeCompound([o.Shape for o in doc.Objects if o.Visibility and o.TypeId!="App::DocumentObjectGroup" and hasattr(o,"Shape")]).optimalBoundingBox())
for o in doc.Objects:
    if o.Visibility and o.TypeId!="App::DocumentObjectGroup" and hasattr(o,"Shape"):
        say(o.Label,'Volume',o.Shape.Volume)
say('Fillets',sum(o.TypeId=='Part::Fillet'for o in doc.Objects),'Sketches',sum(o.TypeId=='Sketcher::SketchObject' for o in doc.Objects))
say('Guide radii',[(c.Name,c.Value) for c in doc.TrackProfile.Constraints if c.Type=='Radius'])
for name,r in [('ContactLedgeRound',.26),('RampFlankRound',.26),('PadRound',.065),('HousingRound',.45),('TrackRound',.09),('TipRound',.27),('SeatRound',.04)]:
    o=doc.getObject(name);old=o.Edges
    o.Edges=[(i,r,r) for i,a,b in old]
    doc.recompute();stat(name+' '+str(r))
    o.Edges=old;doc.recompute()
for key in ('Shoulder','HookLower','FootUpper'):
    sk=doc.TrackProfile
    i=next(i for i,c in enumerate(sk.Constraints) if c.Name==key)
    old=sk.Constraints[i].Value
    sk.setDatum(i,App.Units.Quantity(str(old+.025)+' mm'));doc.recompute();say('radius readback',key,sk.Constraints[i].Value,sk.Geometry[next(j for j,g in enumerate(sk.Geometry) if j=={'Shoulder':1,'HookLower':13,'FootUpper':17}[key])].Radius);stat(key)
    sk.setDatum(i,App.Units.Quantity(str(old)+' mm'));doc.recompute()
sk=doc.BeadProfile
old=sk.Constraints[0].Value
for d in [old-.040,old]:
    sk.setDatum(0,App.Units.Quantity(str(d)+' mm'));doc.recompute()
    assert abs(sk.Geometry[0].Radius*2-d)<1e-6
    assert abs(sk.Geometry[0].Center.x-sk.Geometry[0].Radius-9.85)<1e-6
    ring=next(o for o in doc.Objects if o.Visibility and o.Label.startswith('04  ') and hasattr(o,'Shape'))
    say('Seal profile, pitch, volume',sk.Constraints[0].Value,sk.Constraints[1].Value,ring.Shape.Volume)
    stat('WireDia '+str(d))
App.closeDocument(doc.Name)
say('PASS')
f.close()
