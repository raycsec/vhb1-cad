"""Index STEP faces, edges and vertices alongside GLB triangle ranges. Millimetres in the assembly frame."""
import csv,json,hashlib
from pathlib import Path
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRep import BRep_Tool
from collections import Counter
def values(p):return [round(v,6) for v in p]
def sheet(name,rows):
    with open(name+'.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
def radius(f):
    a=BRepAdaptor_Surface(f.wrapped)
    if f.geom_type.name=='CYLINDER':return a.Cylinder().Radius()
    if f.geom_type.name=='SPHERE':return a.Sphere().Radius()
    if f.geom_type.name=='TORUS':return a.Torus().MinorRadius()
    return 0
def region(key,b):
    x,y,z=b.center()
    if key=='01':
        if b.size.Z>50 and b.size.Y<.0001 and abs(y+8.6)<.001:return '外侧导槽底面'
        if b.size.Z>50 and b.size.Y<.0001 and abs(y+7.92)<.001:return '内侧四孔平台'
        if b.max.Z>68.39 and b.min.Z>64 and b.min.Y<-8.6 and abs(x)<6:return '外侧入口坡面与外沿'
        if y< -8.39:
            if z>64.4 and abs(x)<6:return '入口斜坡及外沿'
            if z<16 and abs(x)<6 and z>4:return '回钩与锁止槽'
            if z>=45 and -4.1<x<5.7:return '触点槽与导向入口'
            if 1.9<x<5.9 and z>=15:return '长导轨'
        if b.min.Z>63.8 and abs(x)<6 and -8.39<y<-5:
            if b.size.X>5 and b.size.Z>1.85:return '端部坡面'
            if b.size.X>5 and b.size.Z<.35:return '坡面端部过渡'
            if 3.0<abs(x)<5.53 and b.size.Z<3.1:return '斜面侧棱及交接'
            return '四孔台端头'
        if -8.39<y<-7.4 and z>46 and abs(x)<3.4:return '触点内孔'
        if y<-6.2 and abs(x)<6:return '内凸台与电芯腔交界'
    if key=='02':
        if y>5.72 and z>59.5 and abs(x)<2.85 and b.size.X<6:return '充电口及避位'
        if y>7.55 and y<9.21 and abs(x)<5.2 and z>54.8:return '插座定位筋及侧耳'
        if y>7.55 and y<9.21 and abs(x)<4 and 7<z<14.5:return '尾端 U 形筋'
    if key in ('01','02'):
        if z<3.3:return '贴片端肩与密封槽'
        if abs(y)<.16:return '分型接缝'
        return '壳体壁面与转角'
    if key=='R01' and z>58:return '沉板 U 形槽及板边'
    if key=='W01' and abs(y)>6.7:return '支架定位和压头'
    if key=='F01' and abs(y)<7.4:return '软板折返和穿槽'
    if key.startswith('L')and key[1:].isdigit()and z>65:return '跨接片及端部'
    return ''
class Inspect:
 def __init__(self):
    self.all={}
    self.vertices=[['实体','顶点序号','X','Y','Z','BRep容差 mm']]
    self.edges=[['实体','棱序号','曲线类型','长度 mm','圆半径 mm','顶点序号','首端 X','首端 Y','首端 Z','末端 X','末端 Y','末端 Z','退化边','BRep容差 mm']]
    self.faces=[['实体','面序号','曲面类型','曲面半径或环面小半径 mm','面积 mm2','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','棱序号','顶点序号','几何有效','显示三角数','按位置划分的区域']]
 def part(self,s):
    k=s.label.split('_')[0]
    d=self.all[k]={'v':[],'f':[],'p':[]}
    verts=s.vertices();edges=s.edges()
    vid={v:i+1 for i,v in enumerate(verts)}
    eid={e:i+1 for i,e in enumerate(edges)}
    for i,v in enumerate(verts):
        p=values(v.center());d['v'].append(p)
        self.vertices.append([k,i+1,*p,BRep_Tool.Tolerance_s(v.wrapped)])
    for i,e in enumerate(edges):
        typ=e.geom_type.name
        deg=BRep_Tool.Degenerated_s(e.wrapped)
        try:r=round(e.radius,6)if typ=='CIRCLE' else ''
        except Exception:r=''
        points=[*values(e@0),*values(e@1)] if not deg else ['']*6
        self.edges.append([k,i+1,typ,round(e.length,6),r,' '.join(str(vid[v])for v in e.vertices()),*points,deg,BRep_Tool.Tolerance_s(e.wrapped)])
    self.current=d;self.id=k;self.vid=vid;self.eid=eid
 def face(self,i,f,n):
    k=self.id;b=f.bounding_box();rr=round(radius(f),6);kind=f.geom_type.name
    zone=region(k,b);a=round(f.area,7);valid=BRepCheck_Analyzer(f.wrapped).IsValid()
    vv=[self.vid[v]for v in f.vertices()];ee=[self.eid[e]for e in f.edges()]
    assert len(self.current['f'])==i-1 and valid and a>0
    self.current['f'].append([kind,rr,a,vv,zone])
    self.faces.append([k,i,kind,rr or '',a,*values(b.min),*values(b.max),' '.join(map(str,ee)),' '.join(map(str,vv)),valid,n,zone])
 def primitive(self,items,n):
    end=0;rec=[]
    for i,size in items:
        if not size:continue
        end+=size;rec.append([end,i])
    assert end==n
    self.current['p'].append(rec)
 def save(self):
    sheet('vertices',self.vertices);sheet('edges',self.edges);sheet('faces',self.faces)
    Path('face_map.json').write_text(json.dumps(self.all,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    stats={'STEP_SHA256':hashlib.sha256(Path('A3.step').read_bytes()).hexdigest(),'GLB_SHA256':hashlib.sha256(Path('A3_PBR.glb').read_bytes()).hexdigest(),
        'parts':len(self.all),'faces':len(self.faces)-1,'edges':len(self.edges)-1,'vertices':len(self.vertices)-1,'face_types':dict(Counter(a[2]for a in self.faces[1:])),
        'unmeshed_faces':sum(a[-2]==0 for a in self.faces[1:]),'triangles':sum(a[-2]for a in self.faces[1:])}
    Path('topology.json').write_text(json.dumps(stats,indent=2))
    print(stats)
