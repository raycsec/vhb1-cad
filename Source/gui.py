import FreeCAD as App, FreeCADGui as Gui
from pathlib import Path
import sys,json,traceback
base=Path(__file__).resolve().parent
log=open(base/'native-gui.log','w',encoding='utf-8')
def report(*a):print(*a,file=log,flush=True)
report('begin')
try:
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    report('available',App.GuiUp)
    for directory in [base]:
        doc=App.openDocument(str(directory/'VHB1.FCStd'))
        doc.Label='VHB1   /   A3  ·  四件外壳与连续支架'
        colors=json.loads((base/'colors.json').read_text())
        groups=json.loads((base/'members.json').read_text(encoding='utf-8'))
        for g,mem in groups.items():
            o=doc.addObject('App::DocumentObjectGroup','Module')
            o.Label=g
            o.Group=[doc.getObject(x)for x in mem]
        for o in doc.Objects:
            o.Visibility=o.Name in colors or o.TypeId=="App::DocumentObjectGroup"
            v=o.ViewObject
            if o.Name in colors:
                h=colors[o.Name]
                v.ShapeColor=tuple(int(h[k:k+2],16)/255.0 for k in (0,2,4))
                v.DisplayMode='Shaded'
                v.Deviation=.11
                v.AngularDeflection=8.0
        doc.recompute()
        viewer=Gui.activeDocument().activeView()
        viewer.setCameraOrientation(App.Rotation(App.Vector(1,0,0),App.Vector(0,0,1),App.Vector(.41,-.9,.29),'ZYX'))
        viewer.fitAll()
        dest=directory/'A3.FCStd'
        doc.saveAs(str(dest))
        report(str(dest),dest.stat().st_size,[o.Name for o in doc.Objects if o.Visibility])
        App.closeDocument(doc.Name)
except Exception:
    report(traceback.format_exc())
report('end')
log.close()

