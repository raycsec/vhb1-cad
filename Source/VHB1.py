# -*- coding: utf-8 -*-
"""Hasselblad VHB1 | build123d 0.13.0 | mm. Reference reconstruction, no OEM tolerances.
Run with Python 3.13 after installing build123d==0.13.0. Option --marks engraves principal legends.
Set PARAM in this file or edit the JSON file beside it. Geometry is generated in that directory.
零点为底面中心，正面为 -Y。d 表示从顶端向下的距离。A3 外形模块。内部装配请执行 assembly.py。
"""
from pathlib import Path
from math import sqrt, sin, cos, pi
import sys, json
from build123d import *
ROOT=Path(__file__).resolve().parent
PARAM={
  "height":68.40, "body_width":41.0, "body_thickness":20.50,
  "rim_overhang":0.65, "top_radius":0.40, "seam_radius":0.075,
  "guide_left":-3.50, "guide_right":5.10, "guide_depth":1.65, "entry_depth":3.05,
  "entry_length":3.85, "narrow_left":3.10, "hook_vertical_offset":0.0,
  "pad_recess":0.16, "pad_gap":0.045, "pad_thickness":0.38,
  "round_x":-1.65,"round_first_d":11.45,"round_pitch":3.20,"round_dia":2.04,
  "slot_x":2.05,"slot_first_d":8.05,"slot_pitch":10.00,"slot_width":2.04,"slot_length":4.44,
  "jack_x":0.0,"jack_y":7.80,"jack_mouth_dia":4.15,"jack_counterbore_dia":3.50,
  "jack_mouth_depth":0.85,"plug_od":2.50,"bore_clearance_diameter":0.12,"jack_pin":0.70,"jack_depth":8.20,
  "jack_pin_setback":2.65, "mark_depth":0.012,"pad_fillet":0.047,"pocket_fillet":0.045,"guide_floor_radius":0.085,"guide_edge_radius":0.065,"jack_pin_fillet":0.329
}
params=ROOT/'VHB1_dimensions.json'
if params.exists():PARAM.update(json.loads(params.read_text(encoding='utf-8-sig')))
P=PARAM
H=P['height']; R=P['body_thickness']/2; C=P['body_width']/2-R
Y=-R; D=P['guide_depth'];F=Y+D
COLORS={'body':'#27292C','rear':'#25272A','foot':'#303136','rubber':'#202124',
 'gold':'#E6B461','seat':'#191B1E','pin':'#D9B779','ring':'#777577'}
def one(sh):
    pieces=sh.solids()
    if len(pieces)!=1:raise ValueError('Unexpected disconnected part: '+str(len(pieces)))
    return pieces[0]
def tagged(s,name,mat):
    s=one(s)
    if not s.is_valid or s.volume<=0:raise ValueError('Invalid solid: '+name)
    s.label=name;s.color=Color(COLORS[mat])
    return s
def line(a,b):return Edge.make_line(a,b)
def arc(a,b,c):return Edge.make_three_point_arc(a,b,c)
def poly(points):return Face(Wire.make_polygon(points,close=True))
def lathe_section(path):
    # right-hand half of the axial profile. tuple of tuples denotes a circular arc.
    pos=path[0];edges=[]
    pt=lambda p:(C,p[0],p[1])
    for s in path[1:]+[path[0]]:
        if isinstance(s[0],tuple):
            mid,end=s;edges.append(arc(pt(pos),pt(mid),pt(end)))
        else:
            end=s;edges.append(line(pt(pos),pt(end)))
        pos=end
    section=Face(Wire(edges))
    cap=Solid.revolve(section,180,Axis((C,0,0),(0,0,-1)))
    # Caps and the straight webs share exact tangent faces
    web=Solid.extrude(section,(-2*C,0,0))
    half=one(web.fuse(cap,cap.mirror(Plane.YZ))).clean()
    return one(half.fuse(half.mirror(Plane.XZ))).clean()
def battery_base():
    # Flat sheet to the existing moulding datum. Seal profile stays independent.
    B=R+P['rim_overhang']
    I=json.loads((ROOT/'interior.json').read_text(encoding='utf-8-sig'))
    t=I['aluminium']+I['adhesive']  # total envelope, no raised adhesive feature
    cap=lathe_section([(0,0),(B,0),(B,t),(0,t)])
    # Constant circular section on the stadium centreline, uncompressed reference.
    r=I['seal_diameter']/2
    circle=Wire.make_circle(r,Plane(origin=(C,R-.40+r,1.595),x_dir=(0,1,0),z_dir=(1,0,0)))
    section=Face(circle)
    end=Solid.revolve(section,180,Axis((C,0,0),(0,0,-1)))
    web=Solid.extrude(section,(-2*C,0,0))
    bead=one(web.fuse(end,end.mirror(Plane.YZ),web.mirror(Plane.XZ))).clean()
    return tagged(cap,'03  Flat aluminium end plate','foot'),tagged(bead,'04  Circular section perimeter seal','rubber')
def shell_halves():
    I=json.loads((ROOT/'interior.json').read_text(encoding='utf-8-sig'));gl=I['aluminium']+I['adhesive'];rt=I['edge_return'];B=R+P['rim_overhang']
    casing=lathe_section([(0,gl),(B-rt,gl),((B-rt*.29289321881,gl+rt*.29289321881),(B,gl+rt)),(B,.84),(B-.10,1.04),(B-.10,1.10),(B-.20,1.2),(R-.40,1.2),(R-.40,1.99),(R-.119,1.99),((R+.058,2.083),(R+.25,2.10)),((R+.32071,2.12929),(R+.35,2.20)),
        (R+.35,2.333),((R+.343,2.398),(R+.322,2.460)),(R+.028,3.090),
        ((R+.007,3.152),(R,3.217)),(R,H-P['top_radius']),
        ((R-P['top_radius']*(1-sqrt(.5)),H-P['top_radius']*(1-sqrt(.5))),(R-P['top_radius'],H)),(0,H)])
    front,back=sorted(casing.split(Plane.XZ,Keep.BOTH),key=lambda q:q.center().Y)
    halves=[]
    for s in [front,back]:
        e=[e for e in s.edges() if abs(e.bounding_box().min.Y)<1e-5 and abs(e.bounding_box().max.Y)<1e-5 and e.center().Z>2.11]
        halves.append(one(s.fillet(P['seam_radius'],e)))
    return halves
def track(ramp_only=False,outline=False):
    # Analytic X-d contour with a two-radius return spring path and an asymmetric lead-in.
    L=P['guide_left'];B=P['guide_right'];A=P['narrow_left'];V=P['hook_vertical_offset']
    y=Y-1
    pt=lambda x,d:(x,y,H-d)
    edges=[];pos=pt(L,-1)
    def ln(x,d):
        nonlocal pos
        q=pt(x,d);edges.append(line(pos,q));pos=q
    def ar(x1,d1,x,d):
        nonlocal pos
        q=pt(x,d);edges.append(arc(pos,pt(x1,d1),q));pos=q
    u=P['shoulder_drop'];v=P['neck_extension'];w=u+v
    ln(L,20.50+u);ar(L+.293,21.207+u,L+1,21.50+u)
    # tangential fillets into the narrow track
    ln(A-3.46-v,21.50+u);ar(A-2.694633-v,21.652241+u,A-2.04578644-v,22.08578644+u)
    ln(A-.58578644,23.54578644+w);ar(A-.152241,24.194633+w,A,24.96+w)
    U=V-P["hook_open_top"];Q=V+P["hook_open_base"]
    ln(A,50.30+U)
    ar(A-.143,52.04+U,2.52,53.725+U)
    ar(2.32,53.86+U,2.115,53.68+U)
    ar(1.85,52.98+U,1.13,52.70+U)
    ln(-.97,52.70+U);ar(-1.6771,52.9929+U,-1.97,53.70+U)
    ln(-1.97,60.64+Q);ar(-1.6771,61.3471+Q,-.97,61.64+Q)
    ln(B-.5,61.64+Q);ar(B-.146447,61.493553+Q,B,61.14+Q)
    ln(B,60.04+V);ar(B-.146447,59.686447+V,B-.5,59.54+V)
    ln(2.41,59.54+V);ar(2.064,59.34+V,2.06359,58.94+V)
    ln(B-1.47372,56.232+V);ar(B-.3748,53.579+V,B,50.732+V)
    ln(B,-1);ln(L,-1)
    if outline:
        return [[(p.X,H-p.Z) for p in ([e@0,e@1] if e.geom_type==GeomType.LINE else [e@0,e@.5,e@1])] for e in edges]
    main=Solid.extrude(Face(Wire(edges)),(0,D+1,0))
    # Outer right corner of the mouth has a short diagonal wall, absent on the left.
    dy=P['entry_depth']-D; le=P['entry_length']
    ramp=Solid.extrude(poly([(L,F-.2,H-le),(L,F,H-le),(L,F+dy,H),(L,F+dy,H+1),(L,F-.2,H+1)]),(B-L,0,0))
    clip=Solid.extrude(poly([(B,F,H-le-.1),(B+1,F,H-le-.1),(B+1,F+dy+1,H-le-.1),(B-dy-1,F+dy+1,H-le-.1)]),(0,0,le+2))
    if ramp_only:return one(ramp.cut(clip))
    cutter=one(main.fuse(one(ramp.cut(clip)))).clean()
    return cutter
def pad_spec():
    for i in range(2):
        yield (f'P{i+1}  Round',P['round_x'],P['round_first_d']+i*P['round_pitch'],P['round_dia'],P['round_dia'])
    for i in range(2):
        yield (f'P{i+3}  Oblong',P['slot_x'],P['slot_first_d']+i*P['slot_pitch'],P['slot_width'],P['slot_length'])
def pad(x,d,w,length,y,h):
    z=H-d;r=w/2;u=(length-w)/2
    if u<1e-6:return Solid.make_cylinder(r,h,Plane(origin=(x,y,z),z_dir=(0,1,0)))
    a,b,c,e=(x-r,y,z+u),(x+r,y,z+u),(x+r,y,z-u),(x-r,y,z-u)
    return Solid.extrude(Face(Wire([arc(a,(x,y,z+u+r),b),line(b,c),arc(c,(x,y,z-u-r),e),line(e,a)])),(0,h,0))
def front_half(s):
    s=one(s.cut(track())).clean()
    # soften fillets at moulded edges
    for yy,rf in [(F,P['guide_floor_radius']),(Y,P['guide_edge_radius'])]:
        ed=[e for e in s.edges() if abs(e.bounding_box().min.Y-yy)<1e-5 and abs(e.bounding_box().max.Y-yy)<1e-5 and e.length>14 and 2.5<e.center().X<6]
        if ed:s=one(s.fillet(rf,ed))
    pads=[];gap=P['pad_gap'];t=P['pad_thickness'];seat=F+P['pad_recess']
    for name,x,d,w,l in pad_spec():
        pocket=pad(x,d,w+gap*2,l+gap*2,F-.12,seat+t-F+.12)
        s=one(s.cut(pocket))
        rim=[e for e in s.edges() if abs(e.center().Y-F)<1e-5 and abs(e.center().X-x)<w*.6 and abs(e.center().Z-H+d)<l*.6 and e.length<8 and abs(e.bounding_box().min.Y-F)<1e-5 and abs(e.bounding_box().max.Y-F)<1e-5]
        s=one(s.fillet(P["pocket_fillet"],rim))
        gold=pad(x,d,w,l,seat,t)
        gold=one(gold.fillet(P["pad_fillet"],[e for e in gold.edges() if abs(e.center().Y-seat)<1e-5]))
        pads.append(tagged(gold,name+'  |  d '+format(d,'.3f'),'gold'))
    return tagged(s,'01  Front moulding  |  keyed track','body'),pads
def engrave(s):
    # Main markings as shallow negative geometry. Full multilingual artwork supplied in SVG/GLB.
    # Coordinates use the label's local tangent frame; origin on the unfilleted top plane.
    face_plane=Plane(origin=(0,R-P["mark_depth"],H),x_dir=(0,0,-1),z_dir=(0,1,0))
    tools=[]
    def stamp(txt,x1,y1,x2,y2,style=FontStyle.REGULAR):
        letters=Text(txt,10,font='Arial',font_style=style)
        bb=letters.bounding_box()
        kx=(x2-x1)/23.8/bb.size.X; ky=(y2-y1)/23.10/bb.size.Y
        glyph=letters.translate((-bb.min.X,-bb.max.Y,0)).scale((kx,ky,1),about=(0,0,0)).translate(((x1-24)/23.8,(230-y1)/23.10,0))
        for f in glyph.faces():
            tools.append(Solid.extrude(face_plane.from_local_coords(f),(0,P["mark_depth"]+.04,0)))
    stamp("H A S S E L B L A D",75,49,378,74,FontStyle.BOLDITALIC)
    stamp("VHB1-3400mAh-7.27V",270,106,459,120)
    stamp("8.4V",507,129,543,143)
    stamp("7.27Vdc",397,152,463,166)
    stamp("3400mAh,24.7Wh",422,176,577,193)
    stamp("2INR19/66",78,321,168,335)
    stamp("WARNING",103,348,211,364,FontStyle.BOLD)
    stamp("Li-ion 00",1313,223,1412,243,FontStyle.BOLD)
    tools.append(Solid.make_box(.060,P['mark_depth']+.04,59.10,Plane(origin=((93-230)/23.10,R-P['mark_depth'],H-61.25))))
    return one(s.cut(*tools))
def jack_and_rear(s):
    x,y=P['jack_x'],P['jack_y'];B=(P['plug_od']+P['bore_clearance_diameter'])/2
    W=P['jack_mouth_dia']/2;A=P['jack_counterbore_dia']/2
    base=P['jack_depth']; shoulder=P['jack_mouth_depth'];pinr=P['jack_pin']/2
    def turn(coords):
        return Solid.revolve(poly([(x+r,y,H-d) for r,d in coords]),360,Axis((x,y,H),(0,0,1)))
    hole=turn([(0,-1),(W,-1),(W,0),(A,.34),(A,base+.25),(0,base+.25)])
    s=one(s.cut(hole))
    sleeve=turn([(A,shoulder),(A,base+.25),(0,base+.25),(0,base),(B+.085,base),
                 (B+.085,shoulder+1.0),(B,shoulder+1.),(B,shoulder+.19),(B+.19,shoulder)])
    contact=turn([(B+.085,shoulder+1.0),(B+.085,base),(B,base),(B,shoulder+1.)])
    pin=Solid.make_cylinder(pinr,base-P['jack_pin_setback'],Plane(origin=(x,y,H-base)))
    pin=one(pin.fillet(P["jack_pin_fillet"],[e for e in pin.edges() if e.center().Z>H-base+1]))
    return s,[tagged(sleeve,'J1  Recessed insulator','seat'),tagged(contact,'J2  Bore lining  |  reference','ring'),tagged(pin,'J3  Centre pin  |  reference','pin')]
def build(marks=False):
    front,rear=shell_halves()
    front,pads=front_half(front)
    rear,jack=jack_and_rear(rear)
    base,bead=battery_base()
    if marks:rear=engrave(rear)
    rear=tagged(rear,'02  Rear moulding  |  DC port','rear')
    return Compound(children=[Compound(children=[front,rear,base,bead],label='A  Enclosure'),
                 Compound(children=pads,label='B  Four contact pads'),Compound(children=jack,label='C  Charging socket (estimated)')],
                 label='VHB1 3400 mAh 7.27 V  |  Reference')
def save(assembly,dest,marks):
    if not marks:
        export_step(assembly,dest)
        return
    from build123d.exporters3d import _create_xde
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.Message import Message, Message_Gravity
    doc=_create_xde(assembly,Unit.MM,auto_naming=True)
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    rear=assembly.children[0].children[1]
    target=st.FindShape(rear.wrapped,False)
    if target.IsNull():raise RuntimeError("STEP rear part not located")
    count=0
    for f in rear.faces():
        box=f.bounding_box()
        if abs(box.min.Y-R+P['mark_depth'])<1e-5 and box.size.Y<1e-5:
            lab=st.AddSubShape(target,f.wrapped)
            if lab.IsNull():raise RuntimeError("STEP imprint not located")
            ct.SetColor(lab,Color('#B4B2AB').wrapped,XCAFDoc_ColorType.XCAFDoc_ColorSurf)
            count+=1
    print("Colour attributes for engraved faces:",count,flush=True)
    st.UpdateAssemblies()
    for printer in Message.DefaultMessenger_s().Printers():
        printer.SetTraceLevel(Message_Gravity.Message_Fail)
    w=STEPCAFControl_Writer()
    w.SetColorMode(True);w.SetNameMode(True);w.SetLayerMode(True)
    if not w.Transfer(doc,STEPControl_AsIs):raise RuntimeError("STEP writer error")
    if w.Write(str(dest))!=IFSelect_RetDone:raise RuntimeError('STEP export failed')
if __name__=='__main__':
    marks='--marks' in sys.argv
    assembly=build(marks)
    for group in assembly.children:
        for p in group.children:print(p.label,round(p.volume,4),len(p.faces()),p.is_valid,flush=True)
    dest=ROOT/('VHB1_marked.step' if marks else 'VHB1.step')
    save(assembly,dest,marks)
    print(dest,assembly.bounding_box(),flush=True)
