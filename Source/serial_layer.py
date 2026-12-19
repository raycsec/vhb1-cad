"""Print artwork only. Output planar STEP faces at assembled coordinates, not a machining operation."""
import re,json,xml.etree.ElementTree as ET
from pathlib import Path as P
from build123d import Edge,Wire,Face,Compound,export_step,import_step,Plane,ExportDXF
from svgpathtools import parse_path,Line
import numpy as np
from itertools import groupby
import ezdxf
root=ET.parse('Label_07.svg').getroot()
entry=next(x for x in root.iter()if x.get('id')=='sample-qr')
cfg=json.loads(P('VHB1_dimensions.json').read_text(encoding='utf-8-sig'))
h=cfg['height'];d=cfg['body_thickness'];y=d/2
u,v,w,b=map(float,root.get('viewBox').split())
def xform(text):
    m=np.eye(3)
    for op,values in re.findall(r'([A-Za-z]+)\(([^)]+)\)',text):
        vals=[float(x)for x in values.replace(',',' ').split()]
        a=vals[0];c=vals[1] if len(vals)>1 else (a if op=='scale' else 0)
        assert op in ['scale','translate']
        m=m@(np.diag([a,c,1])if op=='scale'else [[1,0,a],[0,1,c],[0,0,1]])
    return m
def point(z,m):
    a,c,_=m@[z.real,z.imag,1]
    return (float((c-v)*d/b-y),y,float(h-(a-u)*h/w))
def drawn(path,m):
    outlines=[]
    for contour in parse_path(path).continuous_subpaths():
        edges=[]
        for seg in contour:
            pts=[point(z,m)for z in seg.bpoints()]
            if isinstance(seg,Line):
                if pts[0]!=pts[-1]:edges.append(Edge.make_line(*pts))
            else:edges.append(Edge.make_bezier(*pts))
        ring=Wire(edges)
        assert ring.is_closed
        outlines.append(ring)
    outlines.sort(key=lambda k:Face(k).area,reverse=True)
    face=Face(outlines[0],outlines[1:])
    if face.normal_at().Y<0:face=-face
    assert face.is_valid
    return face
def glyphs(elem,T):
    m=T@xform(elem.get('transform',''))
    if elem.get('d'):return [drawn(elem.get('d'),m)]
    return [a for e in elem for a in glyphs(e,m)]
q=xform(entry[0].get('transform'))
cells=[(int(y),int(x))for x,y in re.findall('M([0-9]+) ([0-9]+)h1v1h-1Z',entry[0][0].get('d'))]
faces=[]
for row,pairs in groupby(sorted(cells),key=lambda a:a[0]):
    for _,seq in groupby(enumerate([j for i,j in pairs]),key=lambda a:a[1]-a[0]):
        xs=[v0 for _,v0 in seq]
        faces.append(drawn(f'M{min(xs)} {row}h{len(xs)}v1h-{len(xs)}Z',q))
crc=Compound(children=faces,label='QR matrix 21x21')
text=glyphs(entry[1],np.eye(3))+glyphs(entry[2],np.eye(3))
assert len(text)==14
body=Compound(children=[crc,Compound(children=text,label='Reference ID 11BXK84D76003A')],label='Sample 07 print location')
export_step(body,'QR07.step')
rebuilt=import_step('QR07.step')
assert len(rebuilt.faces())==len(faces)+len(text) and rebuilt.is_valid
assert abs(sum(z.area for z in rebuilt.faces())-sum(z.area for z in faces+text))<1e-5
pl=Plane(origin=(0,y,h),x_dir=(0,0,-1),z_dir=(0,1,0))
dx=ExportDXF()
for name,objects in [('QR',faces),('SERIAL',text)]:
    dx.add_layer(name)
    for f in objects:dx.add_shape(pl.to_local_coords(f),layer=name)
dx.write('QR07.dxf')
assert not ezdxf.readfile('QR07.dxf').audit().has_errors
def raw(vec):return [round(x,6)for x in vec]
a=crc.bounding_box()
result={'id':'11BXK84D76003A','version':1,'grid':[21,21],'faces':len(rebuilt.faces()),'center_mm':raw(a.center()),'size_mm':raw(a.size),'min_mm':raw(a.min),'max_mm':raw(a.max),'DXF_axes':'U=H-Z, V=-X'}
print(result)
P('QR07.json').write_text(json.dumps(result,indent=2),encoding='utf8')
