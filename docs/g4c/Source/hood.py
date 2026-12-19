"""Produce flat patterns for host aperture and inspect full key envelope against frame."""
from g4 import *
import thin_key,key,enclosure,base_slim,base_final,ezdxf
from check import check
from hub import safe_compare
def pattern(folder,n,o,z):
    sliced=o.intersect(Plane(origin=(0,0,z)))
    outline=[e.moved(Location((0,0,-z)))for e in sliced.edges()]
    export=ExportDXF();export.add_shape(outline);export.write(str(folder/(n+'.dxf')))
    doc=ezdxf.readfile(folder/(n+'.dxf'));assert not doc.audit().errors
    return len(doc.modelspace())
folder=out/'housing';folder.mkdir(exist_ok=True)
report={}
for n,m in [('SOLO',1),('SLIM',0),('HUB',3)]:
    thin=m==0
    g=base_slim.Layout() if thin else base_final.Layout(m)
    ps=enclosure.enclosure(g,thin)
    def name(x):return next(o for o in ps if o.label.startswith(x))
    v={}
    for tagname,label in [('M10','Body'),('M11','Stop'),('M70','Frame')]+([('M14','Foil')]if thin else []):
        r=name(tagname)
        export_step(r,folder/(n+'_'+label+'.step'))
        assert import_step(folder/(n+'_'+label+'.step')).is_valid
    for tagname,label,z in [('M70','Frame_Z050',.5),('M11','Stop_REF_Z120',1.2),('M10','Uprights_REF_Z3450',34.50)]:
        v[label]=pattern(folder,n+'_'+label,name(tagname),z)
    k=thin_key if thin else key
    stem=k.pad(0.,5.80) if thin else k.pad(box,rod,0.,5.80)
    flare=Solid.extrude(Face(stem.faces().sort_by(Axis.Z)[0].outer_wire().offset_2d(.21,kind=Kind.ARC)),(0,0,4.88)).moved(Location((0,0,1.40)))
    whole=tag(k.yoke(box,rod,4.4).fuse(stem,flare).clean(),'C03_Stroke','FF8000')
    a=[]
    k.add_key(lambda sh,n,c:a.append(sh),box,rod,tag)
    lip=Solid.extrude(Face(a[-1].faces().sort_by(Axis.Z)[-1].outer_wire().offset_2d(.21,kind=Kind.ARC)),(0,0,.48))
    raw=tag(a[0].fuse(a[1],lip).clean(),'C03_OnePiece','FF8000')
    export_step(raw,folder/(n+'_C03.step'))
    v['volume']=round(raw.volume,6)
    v['press_tool_xy']=list(enclosure.tool(thin).bounding_box().center())[:2]
    v['key_top']=round(raw.bounding_box().min.Z,5)
    v['module_top']=round(name('M11').bounding_box().min.Z,5)
    v['frame_thickness']=round(name('M70').bounding_box().size.Z,5)
    v['key_sweep_checks']=0
    v['edge_dist']={}
    for y in g.centers:
        gauges=[tag(enclosure.stadium(y,10.9,-20,14),'0_Max_pack','BBBBBB')]
        if m==3:gauges.extend(tag(enclosure.stadium(j,10.9,-20,14),'0_Adj_'+str(j),'BBBBBB')for j in g.centers if j!=y)
        w=move(whole,y=y)
        v['key_sweep_checks']+=safe_compare([w],ps+gauges)
        v['edge_dist'][str(y)]={t:round(w.distance_to(name(t)),6)for t in ['M10','M70']+(['M14']if thin else [])}
        v['pack_sweep_gap']=round(w.distance_to(gauges[0]),6)
        x,y0=v['press_tool_xy']
        tool=tag(rod(x,y0+y,-11,x,y0+y,4.4,1.20),'V20_test','FFFFFF')
        v['key_sweep_checks']+=safe_compare([tool],ps+gauges)
    if thin:
        sh=name('M14').rotate(Axis.X,-90)
        v['shield_nominal']=pattern(folder,n+'_shield_outer',sh,11.94)
        v['shield_pockets']=pattern(folder,n+'_shield_recess',sh,11.90)
    print(n,v,flush=True)
    report[n]=v
(folder/'envelope.json').write_text(json.dumps(report,indent=1))

