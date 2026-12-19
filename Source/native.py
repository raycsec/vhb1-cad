# coding: utf-8
"""Build a native FreeCAD parameter tree. No add-ons or macros are required to open the resulting document."""
import FreeCAD as App, Part, Sketcher, os, json, math
from pathlib import Path
V=App.Vector;Rot=App.Rotation;Pl=App.Placement
folder=Path(__file__).resolve().parent
os.chdir(folder)
P=json.loads(Path('VHB1_dimensions.json').read_text(encoding='utf-8-sig'))
legacy='flare_radius' not in P
H=P['height'];R=P['body_thickness']/2;C=P['body_width']/2-R;D=P['guide_depth'];Y=-R;F=Y+D
doc=App.newDocument('VHB1');doc.Label='VHB1   •   X2D II   •   3400 mAh'
notes=open('native-build.log','w',encoding='utf8')
def say(*a):print(*a,file=notes,flush=True)
def new(k,n,label):
    o=doc.addObject(k,n);o.Label=label
    return o
def checked(o):
    doc.recompute()
    if o.Shape.isNull() or not o.Shape.isValid() or 'Invalid' in o.State:
        say('ERROR',o.Name,o.State,o.getStatusString());raise ValueError(o.Name)
    return o
def sketch(n,label,segments,pos,tangent=False,names=None):
    s=new('Sketcher::SketchObject',n,label);s.Placement=pos
    indices=[];geos=[];cons=[];nm=[]
    for i,arr in enumerate(segments):
        p=[V(x,y,0) for x,y in arr]
        rev=False
        if len(p)==2:
            g=Part.LineSegment(*p)
            if abs(p[0].x-p[1].x)<1e-7:cons.append(Sketcher.Constraint('Vertical',i))
            if abs(p[0].y-p[1].y)<1e-7:cons.append(Sketcher.Constraint('Horizontal',i))
        else:
            rev=(p[1]-p[0]).cross(p[2]-p[0]).z<0
            if rev:p.reverse()
            g=Part.Arc(*p).toShape()
            g=Part.ArcOfCircle(g.Curve,g.FirstParameter,g.LastParameter)
            if n!='PadProfile' or i==0:
                nm.append((len(cons),names[i] if names else 'Radius_'+str(i)))
                cons.append(Sketcher.Constraint('Radius',i,float(g.Radius)))
        indices.append((2,1) if rev else (1,2));geos.append(g)
    for i in range(len(segments)):
        j=(i+1)%len(segments)
        typ='Tangent' if tangent and (len(segments[i])==3 or len(segments[j])==3) else 'Coincident'
        cons.append(Sketcher.Constraint(typ,i,indices[i][1],j,indices[j][0]))
    if n=='PadProfile':
        cons.extend([Sketcher.Constraint('Distance',1,abs(segments[1][1][1]-segments[1][0][1])),Sketcher.Constraint('DistanceX',0,3,0.0),Sketcher.Constraint('DistanceY',0,3,segments[0][0][1])])
    if n=='TrackProfile':
        for i in [0,6,12,16,22]:
            cons.append(Sketcher.Constraint('DistanceX',i,1,segments[i][0][0]))
        for i in [2,10,14,18,23]:
            cons.append(Sketcher.Constraint('DistanceY',i,1,segments[i][0][1]))
        cons.append(Sketcher.Constraint('DistanceY',6,2,segments[6][1][1]))
        cons.append(Sketcher.Constraint('DistanceX',10,1,segments[10][0][0]))
    s.addGeometry(geos,False);s.addConstraint(cons)
    for i,a in nm:s.renameConstraint(i,a)
    doc.recompute()
    say('Sketch',s.Name,s.State,s.FullyConstrained,len(s.Shape.Edges),len(s.Shape.Wires),s.getStatusString())
    if s.Shape.isNull() or len(s.Shape.Wires)!=1 or not s.Shape.Wires[0].isClosed():raise ValueError(n+' outline')
    return s
def poly(a):
    result=[];pt=a[0]
    for b in a[1:]+a[:1]:
        if isinstance(b[0],tuple):result.append([pt,*b]);pt=b[-1]
        else:result.append([pt,b]);pt=b
    return result
def extr(s,n,vec):
    o=new('Part::Extrusion','Extrude',n);o.Base=s;o.DirMode='Custom';o.Dir=vec;o.Solid=True
    return checked(o)
def rev(s,n,c,axis,ang=360):
    o=new('Part::Revolution','Revolve',n);o.Source=s;o.Base=c;o.Axis=axis;o.Angle=ang;o.Solid=True
    return checked(o)
def mirror(o,n,norm):
    p=new('Part::Mirroring','Mirror',n);p.Source=o;p.Normal=norm;p.Base=V(0,0,0)
    return checked(p)
def uni(components,n):
    o=new('Part::MultiFuse','Fuse',n);o.Shapes=components;o.Refine=True
    return checked(o)
def boolean(a,b,n,t='Cut'):
    o=new('Part::'+t,t,n);o.Base=a;o.Tool=b;o.Refine=True
    return checked(o)
def fil(o,id,label,r,select):
    ed=[(i+1,r,r) for i,e in enumerate(o.Shape.Edges) if select(e.BoundBox,e.CenterOfMass,e)]
    say('Fillet',id,r,len(ed),ed[:4])
    if not len(ed):raise ValueError('No edges found '+id)
    f=new('Part::Fillet',id,label);f.Base=o;f.Edges=ed
    return checked(f)
def stadium(prof,k,n):
    s=sketch(k+'Profile',n+' · 轴向截面',poly(prof),Pl(V(C,0,0),Rot(V(1,1,1),120)))
    end=rev(s,n+' · 右弧端',V(C,0,0),V(0,0,-1),180)
    web=extr(s,n+' · 直段',V(-2*C,0,0))
    return uni([end,web,mirror(end,n+' · 左弧端',V(1,0,0)),mirror(web,n+' · 直段对称',V(0,1,0))],n)
def splitbox(f):
    o=new('Part::Box','Limit','对分基准')
    o.Length=60;o.Width=22;o.Height=95;o.Placement=Pl(V(-30,-22 if f else 0,-5),Rot())
    return checked(o)
profile=[(0,2.1),(R+.35,2.1),(R+.35,2.4),(R,3.15),(R,H),(0,H)]
I=json.loads((folder/'interior.json').read_text(encoding='utf-8-sig'));gl=I['aluminium']+I['adhesive'];rt=I['edge_return'];B=R+P['rim_overhang']
if legacy:profile=[(0,gl),(B-rt,gl),((B-rt*.29289321881,gl+rt*.29289321881),(B,gl+rt)),(B,.84),(B-.10,1.04),(B-.10,1.10),(B-.20,1.2),(R-.40,1.2),(R-.40,1.99),(R-.119,1.99),((R+.058,2.083),(R+.25,2.10)),((R+.32071,2.12929),(R+.35,2.20)),(R+.35,2.333),((R+.343,2.398),(R+.322,2.460)),(R+.028,3.090),((R+.007,3.152),(R,3.217)),(R,H),(0,H)]
stock=stadium(profile,'Stock','主壳毛坯')
say('stock',stock.Shape.BoundBox,stock.Shape.Volume)
for z,key,label in [(H,'top_radius','顶端外缘'),(2.4,'flare_radius','底肩下圆角'),(3.15,'flare_radius','底肩上圆角'),(2.1,'lip_radius','下唇外缘')]:
    if legacy and key!='top_radius':continue
    stock=fil(stock,'HousingRound',label,P[key],lambda b,c,e:abs(c.z-z)<1e-5 and b.ZLength<.001)
front,back=[fil(boolean(stock,splitbox(f),'沿分型面对分','Common'),'PartingRound',('正面' if f else '背面')+' · 分型边圆角',P['seam_radius'],lambda b,c,e:abs(b.YMin)<1e-5 and abs(b.YMax)<1e-5 and c.z>2.11 and c.z<63.0) for f in [True,False]]
trace=json.loads(Path('guide.json').read_text())
g=sketch('TrackProfile','导向槽 · 轮廓与转角半径',[[(x,H-d) for x,d in a]for a in trace],Pl(V(0,Y-1,0),Rot(V(1,0,0),90)),not legacy,
{1:'Shoulder',3:'NeckA',5:'NeckB',7:'CamInside',8:'Tip',9:'ReturnArc',11:'HookUpper',13:'HookLower',15:'FootLower',17:'FootUpper',19:'Step',21:'CamOutside'})
guide=extr(g,'导向槽 · 深度',V(0,D+1,0))
ramp=new('Part::Feature','Entry','入口斜面 · 切削体')
ramp.Shape=Part.read(str(folder/'ramp.step'))
front=boolean(front,uni([guide,ramp],'导向槽刀体'),'导向槽切除')
for yy,key,label in [(F,'guide_floor_radius','槽底圆角'),(Y,'guide_edge_radius','槽口圆角')]:
    front=fil(front,'TrackRound',label,P[key],lambda b,c,e:abs(b.YMin-yy)<1e-5 and abs(b.YMax-yy)<1e-5 and e.Length>14 and 2.5<c.x<6)
say('front',front.Shape.Volume)
def padshape(x,d,w,l,y,h,n):
    a=V(x,y,H-d)
    if abs(w-l)<1e-6:
        o=new('Part::Cylinder','PadCylinder',n);o.Radius=w/2;o.Height=h
        o.Placement=Pl(a,Rot(V(1,0,0),-90))
        return checked(o)
    u=(l-w)/2;r=w/2
    path=poly([(-r,-u),((0,-u-r),(r,-u)),(r,u),((0,u+r),(-r,u))])
    s=sketch('PadProfile',n+' · 长圆',path,Pl(a,Rot(V(1,0,0),90)),True)
    return extr(s,n,V(0,h,0))
pads=[]
for i in range(4):
    pref='round' if i<2 else 'slot'
    x=P[pref+'_x'];d=P[pref+'_first_d']+(i%2)*P[pref+'_pitch']
    w=P['round_dia'] if i<2 else P['slot_width'];l=w if i<2 else P['slot_length']
    n='P'+str(i+1);gap=P['pad_gap'];t=P['pad_thickness'];seat=F+P['pad_recess']
    pocket=padshape(x,d,w+2*gap,l+2*gap,F-.12,seat+t-F+.12,n+' 触点座刀体')
    front=boolean(front,pocket,n+' 触点座')
    front=fil(front,'SeatRound',n+' · 座孔圆角',P['pocket_fillet'],lambda b,c,e:abs(b.YMin-F)<1e-5 and abs(b.YMax-F)<1e-5 and abs(c.x-x)<w*.6 and abs(c.z-H+d)<l*.6 and e.Length<8)
    pad=padshape(x,d,w,l,seat,t,n+' 金属触点')
    pads.append(fil(pad,'PadRound',n+' · 触点修圆',P['pad_fillet'],lambda b,c,e:abs(b.YMin-seat)<1e-5 and abs(b.YMax-seat)<1e-5))
front.Label='01  正面外壳  ·  P4 座孔圆角'
B=R+P['rim_overhang']
cap=stadium([(0,0),(B,0),(B,gl),(0,gl)],'Shoe','03  等厚顶部铝片 · 无凸台')
seal_r=I['seal_diameter']/2
seal_sk=new('Sketcher::SketchObject','BeadProfile','04  圆截面 · 线径与槽底定位')
seal_sk.Placement=Pl(V(C,0,0),Rot(V(1,1,1),120))
seal_sk.addGeometry(Part.Circle(V(R-.40+seal_r,1.595,0),V(0,0,1),seal_r),False)
seal_sk.addConstraint([Sketcher.Constraint('Diameter',0,2*seal_r),Sketcher.Constraint('DistanceX',0,3,R-.4+seal_r),Sketcher.Constraint('DistanceY',0,3,1.595)])
seal_sk.renameConstraint(0,'WireDia')
seal_sk.renameConstraint(1,'PitchR')
seal_sk.renameConstraint(2,'MidZ')
seal_sk.setExpression('Constraints.PitchR', '9.85 mm + Constraints.WireDia / 2')
doc.recompute()
endring=rev(seal_sk,'04  右弧端',V(C,0,0),V(0,0,-1),180)
longring=extr(seal_sk,'04  直段',V(-2*C,0,0))
bead=uni([endring,longring,mirror(endring,'04  左弧端',V(1,0,0)),mirror(longring,'04  对侧直段',V(0,1,0))],'04  圆截面周向密封圈')
x=P['jack_x'];y=P['jack_y'];B=(P['plug_od']+P['bore_clearance_diameter'])/2
W=P['jack_mouth_dia']/2;A=P['jack_counterbore_dia']/2
base=P['jack_depth'];sh=P['jack_mouth_depth'];pinr=P['jack_pin']/2
def socket(a,n):
    loc=V(x,y,H)
    s=sketch('SocketProfile',n+' · 轴向剖面',poly(a),Pl(loc,Rot(V(1,0,0),-90)))
    return rev(s,n,loc,V(0,0,1))
hole=socket([(0,-1),(W,-1),(W,0),(A,.34),(A,base+.25),(0,base+.25)],'插孔刀体')
back=boolean(back,hole,'02  背面外壳  ·  充电孔')
sleeve=socket([(A,sh),(A,base+.25),(0,base+.25),(0,base),(B+.085,base),(B+.085,sh+1.),(B,sh+1.),(B,sh+.19),(B+.19,sh)],'J1  绝缘座')
ring=socket([(B+.085,sh+1.),(B+.085,base),(B,base),(B,sh+1.)],'J2  内衬')
shaft=new('Part::Cylinder','Pin','中心针毛坯')
shaft.Radius=pinr;shaft.Height=base-P['jack_pin_setback'];shaft.Placement=Pl(V(x,y,H-base),Rot())
pin=fil(checked(shaft),'TipRound','J3  中心针  ·  针头圆角',P['jack_pin_fillet'],lambda b,c,e:c.z>H-base+1 and b.ZLength<.001)
def internal(node,label):
    op,*p=node
    if op=='spun':
        x,seg=p
        loc=V(x,0,0)
        prof=sketch('CanProfile','电芯端部与环槽截面',seg,Pl(loc,Rot(V(1,0,0),90)))
        return rev(prof,label,loc,V(0,0,1))
    if op=='stake':
        x,z,seg=p
        loc=V(x,0,z)
        cap=seg[0][0][1]>7.6
        prof=sketch('SolderArc' if cap else 'StakeSection','焊点表面圆弧' if cap else '固定柱轴向截面 · 翻边与凹窝',seg,Pl(loc,Rot()))
        return rev(prof,'焊点包覆帽' if cap else '板面压头及柱身',loc,V(0,1,0))
    if op=='ball':
        x,y,z,r=p
        o=new('Part::Sphere','SolderDome' if label.startswith('D') else 'WeldDent',label+(' · 焊点圆顶' if label.startswith('D') else ' · 球冠压印'))
        o.Radius=r;o.Placement=Pl(V(x,y,z),Rot());o.recompute()
        return o
    if op in ('slab','throat','ear'):
        ax,lo,hi,seg=p
        base,rot,vec={'xy':(V(0,0,lo),Rot(),V(0,0,hi-lo)),
            'yz':(V(lo,0,0),Rot(V(1,1,1),120),V(hi-lo,0,0)),
            'xz':(V(0,lo,0),Rot(V(1,0,0),90),V(0,hi-lo,0))}[ax]
        kind,desc={'throat':('InnerSlope','四孔平台 · 内侧导入斜面与两端圆角'),
                   'ear':('SocketEar','插座侧耳 · U 形轮廓和外圆角')}.get(op,('SheetProfile',label+' · 折弯与轮廓'))
        prof=sketch(kind,desc,seg,Pl(base,rot))
        return extr(prof,desc if op!='slab' else label,vec)
    if op=='profile':
        lo,hi,seg=p
        prof=sketch('InsideTrack' if lo<0 else 'JackStop','内壁连续凸台 · 轮廓与转角半径' if lo<0 else '插座限位弧筋 · 转角半径',[[(x,H-d)for x,d in ln]for ln in seg],Pl(V(0,lo,0),Rot(V(1,0,0),90)))
        return extr(prof,'内壁凸台 · 背面下切' if lo<0 else '后壳限位筋高度',V(0,hi-lo,0))
    if op=='edgeRoll':
        code,x,y,z,r,blank=p
        stock=internal(blank,'四孔平台 · 圆角前内腔')
        targets=[x,-x] if code=='RampFlankRound' else [x]
        def edge_hit(bb,c,e):
            return (bb.XLength<.00001 and bb.YLength<.00001 and bb.ZMin<z<bb.ZMax
                    and abs(c.y-y)<.00001 and min(abs(c.x-u)for u in targets)<.00001)
        label='四孔台 · 斜面双侧滚圆' if code=='RampFlankRound' else '四孔台 · 轮廓长边滚圆'
        result=fil(stock,code,label,r,edge_hit)
        assert len(result.Edges)==len(targets)
        return result
    if op=='box':
        x,X,y,y1,z,Z,r,axis=p
        o=new('Part::Box','Blank',label+' 毛坯' if r else label)
        o.Length=X-x;o.Width=y1-y;o.Height=Z-z;o.Placement=Pl(V(x,y,z),Rot())
        o.recompute()
        if r:
            def pick(bb,c,e):
                return axis=='all' or (axis=='z' and bb.ZLength>.0001) or (axis=='y' and bb.YLength>.0001)
            return fil(o,'InnerRound',label,r,pick)
        return o
    elif op in ('z','y'):
        if op=='z':
            x,y,z,Z,rr,r=p;ht=Z-z;rot=Rot()
        else:
            x,y,y1,z,rr,r=p;ht=y1-y;rot=Rot(V(1,0,0),-90)
        o=new('Part::Cylinder','StockTube',label+' 毛坯' if r else label)
        o.Radius=rr;o.Height=ht;o.Placement=Pl(V(x,y,z),rot);o.recompute()
        if r:return fil(o,'CanRound',label,r,lambda bb,c,e:bb.ZLength<.00001)
        return o
    s,*tools=[internal(n,label[:4]+' · 子特征')for n in p]
    if op=='fuse':return uni([s]+tools,label)
    for j,tool in enumerate(tools):
        s=boolean(s,tool,label if j==len(tools)-1 else label[:5]+' · 孔位','Cut' if op=='cut' else 'Common')
    return s
spec=json.loads(Path('layout.json').read_text(encoding='utf8'))
void=internal(spec['cavity'],'共用内腔 · 双筒与插座座圈')
front=boolean(front,void,'正面壳体 · 内腔')
back=boolean(back,void,'02  背面壳体 · 内腔')
back=uni([back]+[internal(n,'内壁定位筋')for n in spec['ribs']],'02  后壳及定位筋')
front.Label='01  正面壳体 · 内腔与四孔'
G={'E':'左电芯','F':'右电芯','W':'中间塑料支架','J':'FPC 与 FR4 补强','K':'主 PCB 与插座','H':'镍片及包覆段'}
for i,pad in enumerate(pads):
    pad.Label='P'+str(i+1)+'  直焊铜块 · 平底与正面圆角'
vis=[front,back,cap,bead]
colors=['27292C','25272A','2E3033','202124']
members={'A  四件外壳':[o.Name for o in vis]}
for group,parts in spec['groups'].items():
    k=group[0]
    g=k+'  '+G[k]
    say('Making',g);members[g]=[]
    if k in ('J','K'):
        more=pads if k=='J' else [sleeve,ring,pin]
        colors+=['EDBD66']*4 if k=='J' else ['222325','878889','E3BA70']
        vis.extend(more);members[g].extend(o.Name for o in more)
    for name,code,n in parts:
        say('Part',name)
        o=internal(n,name);vis.append(o);colors.append(spec['colors'][code]);members[g].append(o.Name)
doc.recompute()
say('finished',len(doc.Objects))
for o in doc.Objects:o.Visibility=o in vis
for o in vis:
    say(o.Name,o.Label,o.Shape.Volume,len(o.Shape.Solids),o.Shape.isValid(),o.Visibility)
    assert o.Shape.isValid() and len(o.Shape.Solids)==1
Path('colors.json').write_text(json.dumps(dict(zip([o.Name for o in vis],colors))))
Path('members.json').write_text(json.dumps(members,ensure_ascii=False),encoding='utf-8')
doc.recompute()
doc.saveAs(str(folder/'VHB1.FCStd'))
notes.close()
App.closeDocument(doc.Name)

