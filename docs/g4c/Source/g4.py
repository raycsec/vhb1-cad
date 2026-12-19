"""G4 two-event mechanical dock, mm. Reference axis +Z insertion, -Y contact side."""
from build123d import *
from pathlib import Path as P
import sys,math,json,copy,os,numpy as np
from functools import lru_cache
import eject,key,liner,floor,shroud,reinforce
from curve import amp,ribbon
p=P(__file__).resolve().parent
out=p/'output'
out.mkdir(exist_ok=True)
src=P(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].endswith('.step') else (p/'A3.step' if (p/'A3.step').exists() else p/'../../outputs/Hasselblad_VHB1_A3/A3.step')
def getfile(n,k):
 f=p/n
 return f if f.exists() else p/('..'+'/'+k)/n
board=json.loads(getfile('G2_FPC.json','g2in').read_text('utf-8-sig'))
rail=json.loads(getfile('G1_path.json','inspect_u6').read_text('utf-8-sig'))
def box(x,X,y,Y,z,Z):return Solid.make_box(X-x,Y-y,Z-z,Plane(origin=(x,y,z)))
def rod(x,y,z,u,v,w,rad):
 a=Vector(u-x,v-y,w-z)
 return Solid.make_cylinder(rad,a.length,Plane(origin=(x,y,z),z_dir=a.normalized()))
def yrod(x,z,a,b,r):return rod(x,a,z,x,b,z,r)
def xz(v,y,Y):return Solid.extrude(Face(Wire.make_polygon([(x,y,z) for x,z in v],close=True)),(0,Y-y,0))
def yz(v,x,X):return Solid.extrude(Face(Wire.make_polygon([(x,y,z) for z,y in v],close=True)),(X-x,0,0))
def tag(shape,name,color):
 assert len(shape.solids())==1 and shape.is_valid, name
 a=shape.solids()[0];a.label=name;a.color=Color('#'+color);return a
def move(sh,x=0,y=0,z=0,angle=0):
 c=sh
 if angle:c=c.rotate(Axis((16.20,0,24),(0,-1,0)),angle)
 a=c.moved(Location((x,y,z)));a.label=sh.label;a.color=sh.color;return a
def link(y,z,Y,Z,x,X,R):
 d=math.hypot(Z-z,Y-y);b=-(Z-z)*R/d;c=(Y-y)*R/d
 f=Face(Wire.make_polygon([(x,y+b,z+c),(x,Y+b,Z+c),(x,Y-b,Z-c),(x,y-b,z-c)],close=True))
 return Solid.extrude(f,(X-x,0,0)).fuse(rod(x,y,z,X,y,z,R),rod(x,Y,Z,X,Y,Z,R)).clean()
def track(s):
 return (.58*min(1,max(0,(s-.40)/1.65)))
def lift(s,g):return .84*min(1,max(0,(s-g-2.55)/1.45))
def lever(g):return math.degrees(math.asin((.18-g)/4.31))
def slide(d):
 n=rail[:-2];return max(0,float(np.interp(d,[a[0]for a in n],[a[1]for a in n]))-.40)
@lru_cache(None)
def bow(t):return amp(float(t))
def flex(z,t):
 u=min(1,max(0,(z-27.4)/16))
 return float(ribbon(u,t,bow(t)))
@lru_cache(None)
def cell():
 s=import_step(src)
 a=[o for g in s.children for o in g.children if o.label.startswith(('01__','02__','03__','04__','P1__','P2__','P3__','P4__'))]
 assert len(a)==8,len(a)
 return a
def sidecoil(dx,q,g):
 y=-10.71-q;z=15.41+g
 return rod(5.5+dx,y,z,15.1,y,z,.2225).cut(rod(5.45+dx,y,z,15.15,y,z,.1625))
def shell():
 outer=box(-10.25,10.25,-10.88,10.88,5.3,68.4);inside=box(-10.25,10.25,-10.40,10.33,5,69)
 for s in [-1,1]:
    x=s*10.25
    outer=outer.fuse(rod(x,0,5.3,x,0,68.4,10.88))
    inside=inside.fuse(rod(x,-.035,5,x,-.035,69,10.365))
 return outer.cut(box(-25,25,10.70,13,4,69),inside,box(-16,16,-15,-10.39,4,69),box(-15.58,15.58,-15,-9.79,44.2,66.6),box(-13,6,-15,-10.28,21.9,27.75),*eject.shell_cuts()).clean()
@lru_cache(None)
def frame():
 parts=[]
 def add(sh,label,c='59798B'):parts.append(tag(sh,label,c))
 add(shell(),'A01_formed_sleeve','77919F')
 add(liner.liner(box,yrod,board),'A17_formed_insulating_liner','598497')
 parts.extend(floor.make_floor())
 # D carrier; two recessed inner guides support the lateral blade.
 outer=box(-16.28,16.28,-10.96,-10.45,10.20,20.40)
 outer=outer.cut(box(-10.50,15.1,-12,-9,13.01,17.85))
 # Lateral tongues slide in rebates. The small reaction bar reaches the sear.
 outer=outer.cut(box(-10.55,10.0,-10.82,-10.59,12.50,18.34))
 arm=box(6.2,8.2,-10.96,-10.45,20.38,26.75).fuse(box(6.2,13.05,-10.96,-10.45,25.0,26.75))
 outer=outer.fuse(arm)
 blade=box(-10.50,5.50,-10.96,-10.46,13.01,17.81).fuse(box(-10.5,5.5,-10.795,-10.615,12.55,18.27)).clean()
 pin=yrod(.4,15.41,-10.96,-9.58,.70)
 blade=blade.cut(rod(1.60,-10.71,15.41,5.60,-10.71,15.41,.13))
 pin=pin.cut(box(-.6,1.5,-10.46,-9.4,15.86,17.5))
 add(reinforce.make_xm2(blade,None,extra=.100,root_radius=.120),'X01_XM2_reinforced_slider','B19B73')
 # The lateral spring envelope includes its anti-buckling liner.
 add(rod(5.25,-10.71,15.41,15.86,-10.71,15.41,.10),'L03_mandrel','C9B58F')
 add(sidecoil(0,0,0),'H11_side_spring','DAA847')
 # Two-station pressure plate: stainless substrate extends into the corner guides.
 support=box(-7.55,7.55,-11.175,-10.925,44.4,66.4)
 # Slot centres follow solder lands. The pressure cap has four separate windows.
 def cap(half,y,Y,rad):
    base=box(-half,half,y,Y,44.4,66.4)
    def hole(x,z):return yrod(x,z,y-.2,Y+.2,rad)
    for x,z in [(-1.65,56.735),(-1.65,53.535)]: base=base.cut(hole(x,z))
    for z in [49.015,59.015]:
       base=base.cut(hole(2.05,z).fuse(hole(2.05,z+2.24),box(2.05-rad,2.05+rad,y-.2,Y+.2,z,z+2.24)).clean())
    return base.clean()
 add(cap(8.65,-10.77,-10.45,1.275),'B05_window_cap','458597')
 add(cap(7.49,-10.80,-10.77,1.325),'B06_insulated_bond','C1AD84')
 for sign in [-1,1]:
    def sb(a,b,y,Y,z,Z):return box(*sorted((a*sign,b*sign)),y,Y,z,Z)
    # Force reaction hard stops are in front of the carrier; side-slot length allows its 0.18 stroke.
    add(sb(3,16.4,-11.88,-10.43,8.5,10.2),'A02_load_stop_'+str(sign))
    add(sb(11.6,16.4,-11.88,-10.43,20.58,22.1),'A03_slide_stop_'+str(sign))
    # rail flanges recess into the battery's curved side clearance
    shoe=sb(15.75,16.28,-10.96,-9.75,13.9,16.92)
    outer=outer.fuse(shoe)
    side=sb(7.55,15.30,-11.175,-10.45,44.4,66.4).cut(sb(7.50,8.65,-10.77,-10.4,44,67))
    roof=Solid.extrude(Face(Wire.make_polygon([(sign*x,y,44.4) for x,y in [(12.7,-10.45),(13.75,-9.95),(15.30,-9.95),(15.30,-10.45)]],close=True)),(0,0,22))
    support=support.fuse(side,roof).clean()
    piv=-10.18
    for c in [46.2,60.5]:
        lug=sb(15.30,16.28,-11.175,-10.49,c-1.43,c+1.43).fuse(sb(15.46,16.28,-10.9,-9.75,c-1.43,c+1.43))
        support=support.fuse(lug)
    for c in [15.41,46.2,60.5]:
        add(rod(sign*16.28,piv,c,sign*19.43,piv,c,.32),('L' if c<20 else 'B')+'02_roller_'+str(sign)+'_'+str(int(c)),'BBC6CD')
    # One U shaped key operates two independent slot profiles.
    a,b=sorted((17.35*sign,19.55*sign))
    cam=box(a,b,-11.72,-9.34,3.92,63)
    for cz in [15.41,46.2,60.5]:
        st=[-.42,2.55,4.00,4.63] if cz<20 else [-.32,.4,2.05,4.66]
        h=[piv,piv,piv-(.84 if cz<20 else .58),piv-(.84 if cz<20 else .58)]
        cuts=[link(h[j],cz-st[j],h[j+1],cz-st[j+1],a-.2,b+.2,.350)for j in range(3)]
        cam=cam.cut(cuts[0].fuse(*cuts[1:]).clean()).clean()
    if sign>0:cam=cam.cut(box(17.10,18.23,-12,-9.1,32.3,37.35).intersect(yrod(16.20,21.6,-13,-9,15.70)).solids()[0])
    flange=sb(19.5,21.65,-11.65,-9.55,45.8,47.50).fuse(sb(19.68,21.65,-10.1,-8.20,45.8,47.50))
    add(cam.fuse(flange).clean(),'C01_double_cam_'+str(sign),'DF8534')
    # Slot guide and frame, cam faces supported at both sides.
    a,b=sorted((16.40*sign,17.22*sign))
    guide=box(a,b,-11.74,-9.32,8.45,68.4)
    if sign>0:guide=guide.cut(box(16.35,17.26,-11.18,-9.94,22.5,41.1))
    for c in [15.41,46.2,60.5]:
        tool=link(piv,c,piv-(.84 if c<20 else .58),c,a-.2,b+.2,.365)
        if c<20:tool=tool.fuse(tool.moved(Location((0,0,.18))),box(a-.2,b+.2,piv-1.205,piv+.365,c,c+.18))
        guide=guide.cut(tool)
    add(guide,'A04_slot_guide_'+str(sign))
    if sign==1:
        add(sb(16.40,19.62,-11.88,-11.74,8.45,68.4),'A05_lower_skin_1')
    else:
        add(sb(16.40,19.62,-11.88,-11.74,8.45,22.2),'A05_left_inlet')
        add(sb(16.40,19.62,-11.88,-11.74,27.1,68.4),'A05_left_rear')
    add(sb(16.40,19.62,-9.32,-8.32,8.45,68.4).cut(rod(sign*10.25,0,4,sign*10.25,0,69,10.88)),'A06_cam_roof_'+str(sign))
    cheek=sb(19.62,21.9,-11.88,-5.35,8.45,68.4).cut(rod(sign*10.25,0,4,sign*10.25,0,69,10.88))
    cheek=cheek.cut(sb(19.6,22,-11.8,-7.95,45.80,51.90))
    cx=20.72*sign;cy=-9.3
    cheek=cheek.cut(rod(cx,cy,51.75,cx,cy,71.02,.90))
    if sign<0:cheek=cheek.cut(sb(19.60,22,-12,-11.66,22.2,27.1))
    # Integral ground guide lands on both side cheeks.
    for lo,hi in ((8.45,18.0),(30.0,44.0),(53.0,62.0)):
        cheek=cheek.fuse(sb(19.59,19.62,-11.55,-9.50,lo,hi)).clean()
    add(cheek,'A07_side_wall_'+str(sign))
    add(rod(cx,cy,47.50,cx,cy,71.0,.83),'H12_cam_spring_'+str(sign),'C79D61')
    tail=sb(16.4,21.9,-11.88,-5.35,68.4,72.0).cut(rod(10.25*sign,0,68,10.25*sign,0,70.3,10.88),rod(cx,cy,68.3,cx,cy,71,.9))
    add(tail,'A08_rear_boss_'+str(sign))
    for j,(lo,hi) in enumerate([(5.3,8.5),(27.5,44.28),(47.8,58.90),(62.1,68.4)]):
        if j==0:continue
        beam=sb(15.48 if j>1 else 10.0,16.4,-11.88,-10.4,lo,hi)
        if sign>0 and j==1:beam=beam.cut(sb(14.42,16.41,-11.17,-9.5,27.49,41.1))
        add(beam,'A09_rim_'+str(sign)+'_'+str(j))
    # rail end restraints for the pressure board
    add(sb(7.7,10,-11.88,-10.41,43.3,44.32),'A10_board_front_'+str(sign))
    add(sb(7.7,15.48,-11.88,-10.41,66.48,68.4),'A11_board_rear_'+str(sign))
 # Strain relief shelf anchors to the left stationary rim. It stays above the unpopulated BTB reserve.
 ledge=box(-12.5,5.80,-10.70,-10.40,22.1,26.6).fuse(box(-12.5,-10.55,-10.70,-10.40,26.6,27.5))
 add(ledge.clean(),'A15_fixed_tail_bridge','5F7885')
 outer=outer.cut(rod(15.0,-10.71,15.41,15.86,-10.71,15.41,.10))
 # Split the undercut guide at the H11 mandrel axis for normal assembly.
 front=outer.intersect(box(-17,17,-10.71,-9.,10,28))
 back=outer.intersect(box(-17,17,-12.,-10.71,10,28))
 assert abs(front.solids()[0].volume+back.solids()[0].volume-outer.volume)<1e-5
 add(front.solids()[0].clean(),'L01_reactive_cradle','417080')
 add(back.solids()[0].clean(),'L04_removable_guide_lamina','5BA3A7')
 add(support.clean(),'B01_steel_stiffener','486879')
 guard,film=shroud.build(box,yrod,board)
 add(guard,'B07_stepped_six_bore_PEEK','196F72')
 add(film,'B08_structural_bond_30um','C9C197')
 # Sear at right. The cam is held back until the pack loads the latch.
 nose=yrod(11.9,24.58,-11.0,-10.47,.60)
 bar=box(11.9,16.8,-11,-10.47,23.98,25.07)
 leg=xz([(15.6,24.3),(16.79,24.3),(17.05,38.7),(17.80,38.7),(17.80,39.77),(15.82,39.77)],-11,-10.47).intersect(yrod(16.20,24,-13,-9,15.70)).solids()[0]
 leverpart=nose.fuse(bar,leg,yrod(16.20,24,-11,-10.47,.84)).cut(yrod(16.2,24,-12,-9,.46)).clean()
 add(leverpart,'R01_shoulder_interlock','CE3954')
 add(yrod(16.2,24,-11.18,-9.94,.45),'A12_latch_pivot','D3DADD')
 add(box(15.22,16.40,-11.81,-11.18,22.7,25.34),'A13_sear_seat','476379')
 # An in-plane return leaf seats against the left edge of the lever (working outline, not a flat blank)
 add(box(14.42,14.98,-11.14,-10.46,28.3,29.60).cut(box(14.30,14.62,-11.3,-10.40,28.55,29.8)),'A14_leaf_anchor')
 # One billet for the cap and the reinforced drive yoke.
 key_parts=[]
 key.add_key(lambda body,name,col:key_parts.append(body),box,rod,tag)
 # Light-blocking flange on the moving part, supported by the return stop.
 stem=key_parts[1].faces().sort_by(Axis.Z)[-1].outer_wire()
 foot=Solid.extrude(Face(stem.offset_2d(.21,kind=Kind.ARC)),(0,0,.48))
 add(key_parts[0].fuse(key_parts[1],foot).clean(),'C03_integral_flush_key_and_beam','DA7734')
 return parts

def stepstate(b,gate,dx,e,cell_pack=True):
 # b button travel, gate axial float, dx lateral excursion, e pack (+Z) overstroke
 g=gate;t=track(b);q=lift(b,g);sh=[]
 for a in frame():
    n=a.label
    if n[0]=='X':o=move(a,x=dx,y=-q,z=g)
    elif n[0]=='L':o=move(a,y=-q,z=g)
    elif n[0]=='B':o=move(a,y=-t)
    elif n[0]=='C':o=move(a,z=b)
    elif n[0]=='R':o=move(a,angle=lever(g))
    elif n.startswith('H11'):o=tag(sidecoil(dx,q,g),n,'DAA847')
    elif n.startswith('H12'):
        x=a.bounding_box().center().X
        o=tag(rod(x,-9.3,47.5+b,x,-9.3,71,.83),n,'C79D61')
    else:o=a
    sh.append(o)
 theta=math.radians(lever(g))
 zhit=37.5
 xhit=16.2+(-.60+(.22/15.4)*(zhit-24.3)) /math.cos(theta) - (zhit-24)*math.tan(theta)
 flex=[(14.62,28.55)]+[(14.62+(xhit-14.62)*((z-29.6)/7.9)**2,z)for z in np.linspace(29.6,zhit,13)]
 sh.append(tag(xz(flex+[(x-.16,z)for x,z in flex[::-1]],-10.97,-10.50),'K01_sear_leaf','B790C4'))
 sh+=eject.rear(min(1.56,max(e,-4.50)))
 sh+=list(contacts(t))
 if cell_pack:sh+=[move(a,z=e) for a in cell()]
 return sh
@lru_cache(maxsize=18)
def contacts(t):
 a=[];py=-10.8-t
 def add(s,n,c):a.append(tag(s,n,c))
 h=xz([(7.5-u,66.4-v)for u,v in board['outline']],py-.10,py)
 root=h.intersect(box(-8,8,-13,-10,43.4,66.5)).solids()[0]
 ramp=[(z,flex(z,t)) for z in np.linspace(27.4,43.4,17)]
 flexbody=yz(ramp+[(z,y-.1)for z,y in ramp[::-1]],-5.8,5.8)
 end=h.intersect(box(-8,8,-13,-10,21.5,27.4)).solids()[0].moved(Location((0,t+.075,0)))
 fpc=root.fuse(flexbody,end).clean()
 add(fpc,'F01_flex_100um','B36420')
 add(box(-7.5,7.5,py-.125,py-.1,44.4,66.4),'B04_PSA','B28651')
 add(box(-5.76,5.76,-10.725,-10.700,22.15,26.55),'F02_PSA_under_steel','9E694D')

 for row in board['pads']:
    if not row['id'].startswith('J'):continue
    x=7.50-row['u'];z=66.4-row['v'];n=row['id']+'_'+row['role']
    def cyl(y,Y,r):return yrod(x,z,y,Y,r)
    add(cyl(py,py+.018,.99),'B_'+n+'_land','DE9F3B')
    base=py+.06;neck=base+1.93
    case=cyl(py+.018,base+.01,.87).fuse(cyl(base,base+.41,.915),cyl(base+.41,base+.71,.815),cyl(base+.70,neck,.75)).clean()
    col='DA9938' if n.endswith('_F') else '18A0BF' if n.endswith('_S')else 'AA7FC4'
    # Simplified axial guide. Only the outer dimensions and stroke use catalogue values.
    case=case.cut(cyl(base+.92,neck+.10,.565)).clean()
    add(cyl(base+1.,base+1.50,.82).cut(cyl(base+.99,base+1.51,.75)), 'B09_'+row['id']+'_barrel_bond','A0B279')
    add(case,n+'_body',col)
    tipY=-8.44-max(0,t-.24)
    plunger=cyl(tipY-.86,tipY,.53)
    plunger=plunger.fillet(.30,[i for i in plunger.edges() if abs(i.center().Y-tipY)<.00001])
    add(plunger,n+'_tip','FFCF65')
 return a
def loadcases():
 return {'LOCK':(0.,0.,0.,0.),'READY':(2.40,.18,0.,-72.),'GUIDE':(2.4,.18,3.4,-13.),'OVER':(2.4,.18,0,1.56),'RETURN':(2.4,.18,0,.18),'SEAT':(2.4,0,0,0),'LIFT':(2.40,0.,0.,0.),'RELEASE':(4.4,.18,0.,0.),'EJECT':(4.40,.18,0.,-4.50)}
def pack(name,ps):
 def kind(n):
    if n[0] in '0P':return '07_Battery'
    if n[:2] in ['A9','E9','H9']:return '06_Side_eject'
    if n[0]in 'BTJF':return '05_Kelvin_FPC'
    if n[0]in 'LX' or n[:3]=='H11':return '04_Follower'
    if n[0]in 'R':return '03_Gate'
    if n[0]in 'CH':return '02_Press'
    return '01_Frame'
 groups=sorted(set(kind(s.label)for s in ps))
 return Compound(children=[Compound(children=[copy.deepcopy(a) for a in ps if kind(a.label)==g],label=g)for g in groups],label='G4_'+name)
if __name__=='__main__':
 for n in ['LOCK','OVER','EJECT','DOCK','SEAT']:
    ks='READY' if n=='DOCK' else n
    pts=stepstate(*loadcases()[ks],cell_pack=n!="DOCK")
    a=pack(n,pts)
    print(n,len(pts),a.bounding_box(),flush=True)
    export_step(a,out/('G4_'+n+'.step'))



