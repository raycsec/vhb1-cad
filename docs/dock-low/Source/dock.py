"""VHB1 long-insertion test dock. mm, A3.3 coordinate frame. build123d 0.13.
Prototype layouts, not machining releases. Paths relative to this script.
Usage: python dock.py path/to/A3.step
"""
from build123d import *
import sys,math,csv,json,copy,os
from pathlib import Path as P
root=P(__file__).resolve().parent
out=root if (root/'A3.step').exists() or not (root/'../../outputs/VHB1_Dock_Low').exists() else (root/'../../outputs/VHB1_Dock_Low').resolve()
base=P(sys.argv[1]) if len(sys.argv)>1 else root.parent/'Hasselblad_VHB1_A3/A3.step'
# Button is at the mouth, pressed +Z. X and Y are the A3 axes.
configs={
 'L6':dict(pn='0965-0-15-20-50-14-11-0',free=2.54,press=.24,stroke=.61,stem=1.067,barrel=1.50,flange=1.83,land=1.98,pitch=2.24,force=.6925,can=1.93),
 'H8':dict(pn='P70-7000045',free=2.5,press=.475,stroke=.55,stem=.60,barrel=1.06,flange=1.10,land=1.20,pitch=1.42,force=.68,can=1.88),
 'M8':dict(pn='RFQ-F080',free=2.5,press=.475,stroke=.70,stem=.80,barrel=1.26,flange=1.40,land=1.50,pitch=1.32,force=.80,can=1.70,sense_stem=.35)}
def stem(q,net):
 if '_' not in net:return 1.067 if q.get('pn','').startswith('0965') else .60
 return q.get('sense_stem',q['stem']) if net.endswith('_S') else q['stem']
copper=-8.44;lift=1.15;seat=.06;board=.60;metal=.55;travel=4.2;r=.36;slop=.035
dwell=.60;run=travel-dwell;catch=1.04;throw=7.;pivot=-11.69
standby=dwell+run*catch/lift
def gap_at(t):return lift*min(1,max(0,(t-dwell)/run))
def pins(code):
 q=configs[code];p=q['pitch']
 for pm,d in [('P',8.265),('N',18.265)]:
    for name,shift in ([('F1',-p/2),('S',p/2)]if code=='L6'else [('F1',-p),('S',0),('F2',p)]):
        yield pm+'_'+name,1.69 if code=='M8'and name=='S'else 2.05,round(d+shift,4)
 yield 'SCL',-1.65,11.665
 yield 'SDA',-1.65,14.865
def spec(code,net):
 p=configs[code]
 if code=='M8':
    if net.endswith('_S'):return dict(**{**p,'pn':'RFQ-S035','barrel':.66,'flange':.75,'land':.80,'force':.35})
    if '_'not in net:return configs['H8']
 return p
def box(x,X,y,Y,z,Z):
 return Solid.make_box(X-x,Y-y,Z-z,Plane(origin=(x,y,z)))
def rod(x,y,z,u,v,w,rad):
 a=Vector(u-x,v-y,w-z)
 return Solid.make_cylinder(rad,a.length,Plane(origin=(x,y,z),z_dir=a.normalized()))
def link(y,z,Y,Z,x,X,R):
 # capsule milled parallel to the follower axis
 d=math.hypot(Z-z,Y-y);b=-(Z-z)*R/d;c=(Y-y)*R/d
 f=Face(Wire.make_polygon([(x,y+b,z+c),(x,Y+b,Z+c),(x,Y-b,Z-c),(x,y-b,z-c)],close=True))
 return Solid.extrude(f,(X-x,0,0)).fuse(rod(x,y,z,X,y,z,R),rod(x,Y,Z,X,Y,Z,R)).clean()
def tag(s,n,col):
 assert len(s.solids())==1 and s.is_valid,n
 s=s.solids()[0];s.label=n;s.color=Color('#'+col);return s
def at(s,x=0,y=0,z=0):
 b=s.moved(Location((x,y,z)));b.label=s.label;b.color=s.color;return b
def shell():
 # Back contact datum Y=10.25; the thick end flange stays outside the socket.
 outer=box(-10.25,10.25,-10.98,10.95,4,68.40)
 inside=box(-10.25,10.25,-10.55,10.25,3,70)
 for sign in [-1,1]:
    x=sign*10.25
    outer=outer.fuse(rod(x,0,4,x,0,68.40,10.95))
    inside=inside.fuse(rod(x,-.10,3,x,-.10,70,10.35))
 outer=outer.fuse(box(-12.2,12.2,-10.98,-8.8,4,68.40))
 sleeve=outer.cut(inside,box(-11.1,11.1,-14,-10.47,3,69)).clean()
 return sleeve
def build(code):
 q=configs[code];h=q['free']-q['press'];py=copper-h-seat;by=py-board-metal
 low=-13.54;depth=10.95-low+.40
 fixed=[];sled=[];cam=[];eject=[];probes=[];csvpins=[]
 def add(dst,s,n,col='546275'):dst.append(tag(s,n,col))
 add(fixed,shell(),'A01_guide_sleeve','73889B')
 # safety key supported on a thin bridge, ahead of the contacts
 cross=box(-11.10,11.10,-10.94,-10.55,24,29)
 key=box(3.64,4.56,-10.60,-9.56,24.25,28.75)
 key=key.fillet(.19,[e for e in key.edges()if e.center().Y> -9.561 and e.length>.91])
 add(fixed,cross.fuse(key).clean(),'A02_orientation_key','274B59')
 # Rigid tail with two sliding cutouts, open central lead channel and rear spring seats.
 stop=box(-18,18,-10.4,10.4,68.40,80.90).cut(box(-4.4,4.4,-10.8,3.1,68,82))
 for sign in [-1,1]:
    def sb(a,b,y,Y,z,Z):return box(*sorted((sign*a,sign*b)),y,Y,z,Z)
    # Nominal ejector spring cartridge. Central guide and twin prismatic rails.
    stop=stop.cut(sb(7.84,9.04,-11,1.50,68.30,70.12),sb(6.15,10.75,-4.4,.4,68.25,80.10))
    stop=stop.cut(sb(6.85,10.05,-3.8,-.2,68.3,70.12))
    a,b=sorted([sign*11.14,sign*12.20])
    add(fixed,box(a,b,low,-10.98,1.82,68.40),'A04_cheek_'+str(sign))
    a,b=sorted([9.22*sign,11.10*sign])
    cap=box(a,b,-10.98,-10.56,4,68.40).cut(box(-13,13,-12,-10.5,23.99,29.01))
    for j,s in enumerate(cap.solids()):add(fixed,s,'A05_cam_roof_'+str(sign)+'_'+str(j))
    a,b=sorted([sign*9.45,sign*11.10])
    wing=box(a,b,-13.46,-11.05,-.85,60)
    for cz in (15.5,54.5):
        zz=[cz,cz-dwell,cz-travel,cz-travel-.56];yy=[pivot,pivot,pivot-lift,pivot-lift]
        path=[link(yy[i],zz[i],yy[i+1],zz[i+1],a-.15,b+.15,r+slop)for i in range(3)]
        wing=wing.cut(path[0].fuse(*path[1:]).clean()).clean()
        xa,xb=sorted([sign*7.8,sign*9.02])
        lug=box(xa,xb,min(by,-12.14),-11.05,cz-1.4,cz+1.4)
        if sign<0 and cz==15.5:plate=box(-8.5,8.5,by,py-board,11,67)
        plate=plate.fuse(lug)
        add(sled,rod(sign*9.02,pivot,cz,sign*11.04,pivot,cz,r),'B02_follower_%d_%d'%(sign,cz),'BCC4CD')
    add(cam,wing,'C01_ramp_'+str(sign),'DC8C40')
    # Hard stops set RELEASE at +4.2 and LOCK at zero.
    add(fixed,sb(9.43,11.14,low,-11.04,-1.48,-.85),'A11_button_stop_'+str(sign))
    add(fixed,sb(9.40,11.14,low,-11.02,64.20,65.30).cut(rod(sign*10.27,-12.26,64.1,sign*10.27,-12.26,65.35,.78)),'A12_cam_limit_'+str(sign))
    for idx,(za,zb)in enumerate([(10.12,10.94),(67.06,68.35)]):
        add(fixed,sb(6.65,7.72,low,-10.60,za,zb),'A06_Zguide_%s_%d'%(sign,idx))
    a,b=sorted([sign*9.09,sign*9.39])
    slotguide=box(a,b,low,-10.98,11,66.8)
    for z_p in (15.5,54.5):
        slotguide=slotguide.cut(link(pivot-lift,z_p,pivot,z_p,a-.1,b+.1,r+.045))
    add(fixed,slotguide,'A07_Xguide_'+str(sign))
    add(fixed,sb(8.54,9.09,low,-12.22,57.12,68.40),'A17_shoe_floor_'+str(sign))
    add(fixed,sb(8.54,9.09,-11.01,-10.66,57.12,61.29),'A18_shoe_roof_'+str(sign))
    # Advancing the last 0.20 releases the carrier. Opening frees the two rails.
    add(fixed,sb(8.54,9.09,-12.11,-10.99,47.55,49.10),'A13_ejection_limit_'+str(sign))
    arm=sb(8.56,9.00,-12.09,-11.08,56.10,69.85)
    piston=sb(7.92,9.00,-11.98,1.40,68.40,69.85)
    pad=sb(7.0,10.0,-3.7,-.3,68.40,69.85)
    piston=piston.fuse(rod(sign*8.45,-2,69.7,sign*8.45,-2,80.80,.67))
    stop=stop.fuse(rod(sign*8.45,-2,70.12,sign*8.45,-2,80.22,.97))
    stop=stop.cut(rod(sign*8.45,-2,70.03,sign*8.45,-2,81.1,.76))
    # clear fixed +Y datum around the battery. End shoe touches only plastic.
    add(eject,arm.fuse(piston,pad).clean(),'E01_trip_shoe_'+str(sign),'199987')
    add(fixed,sb(9.10,11.65,low,-10.98,68.4,80.9).cut(rod(sign*10.27,-12.26,68.32,sign*10.27,-12.26,80.10,.81)),'A14_return_socket_'+str(sign))
    add(fixed,sb(10.78,11.65,-10.98,-10.4,68.40,80.90),'A15_socket_web_'+str(sign))
    add(fixed,sb(11.14,12.2,low,-10.98,-1.47,1.82),'A16_front_guide_'+str(sign))
 add(fixed,stop,'A03_end_stop','778D9C')
 add(cam,box(-9.45,9.45,-13.46,-11.05,-.84,.88),'C02_button_bridge','DC8C40')
 button=box(-7.7,7.7,-13.46,-11.05,-4.30,-.84)
 button=button.fillet(.35,[e for e in button.edges()if e.center().Z < -4.29])
 for xi in [-3,0,3]:button=button.cut(rod(xi,-13.6,-4.35,xi,-10.91,-4.35,.19))
 add(cam,button,'C03_PRESS','F48937')
 cover=box(-12.20,12.2,low-.4,low,-1.48,80.9)
 add(fixed,cover,'A09_bottom_cover','94A7B5')
 # Lower plane of the tooth bears on the shoulder at d=52.54 after 0.06 take-up.
 tooth=box(-.75,.85,py-board-.15,-9.42,12.42,15.80)
 tooth=tooth.fillet(.12,[e for e in tooth.edges() if e.center().Y>-9.421])
 plate=plate.fuse(tooth).clean()
 add(sled,plate,'B01_drop_latch_and_carrier','395367')
 add(sled,box(-7.5,7.5,py-board,py,44.4,66.4),'B03_probe_PCB','087866')
 # Envelope models, without spring internals. The whole nominal base stack includes the solder allowance.
 for i,(net,x,d) in enumerate(pins(code),1):
    z=68.4-d;Rad=stem(q,net)/2;top=copper;part=spec(code,net);neck=py+seat+part['can']
    gold='E4AF4B' if '_F' in net else '26A8C9' if net.endswith('_S') else 'CB85AC'
    def yrod(y,Y,R):return rod(x,y,z,x,Y,z,R)
    basep=py+seat
    flange=.60 if part['pn'].startswith('P70')else .41 if code=='L6'else .36
    can=yrod(py,basep+.01,part['land']/2).fuse(yrod(basep,basep+flange,part['flange']/2),yrod(basep+flange-.01,neck,part['barrel']/2)).clean()
    if code=='L6':
        can=can.fuse(yrod(basep+.405,basep+.71,.815)).clean()
    if part['pn'].startswith('P70'):
        can=can.cut(yrod(basep+1.32,neck+.01,.6).cut(yrod(basep+1.30,neck+.02,.515)))
        can=can.fillet(.085,[e for e in can.edges()if abs(e.center().Y-neck)<1.e-5])
    add(sled,can,'J%02d_%s_body'%(i,net),gold)
    tip=yrod(neck,top,Rad)
    tip=tip.fillet(min(Rad*.98,.30 if code=='L6' else .09),[e for e in tip.edges()if abs(e.center().Y-top)<1.e-5])
    probes.append((tag(tip,'J%02d_%s_tip'%(i,net),gold),neck,Rad))
    pn=part['pn']
    csvpins.append([code,'J%02d'%i,net,x,round(d,4),round(z,4),round(7.5-x,4),round(d-2,4),part['land'],pn])
 def state(t,dz=0,coil=True):
    gap=gap_at(t)
    springs=[]
    if coil:
        for sg in (-1,1):
            # Conservative outside envelopes used for clearance and STEP. The viewer draws coils.
            add(springs,rod(sg*8.45,-2,69.85-dz,sg*8.45,-2,80.1,1.58).cut(rod(sg*8.45,-2,69-dz,sg*8.45,-2,80.5,1.06)),'F01_eject_envelope_'+str(sg),'9D93CD')
            add(springs,rod(sg*10.27,-12.26,60+t,sg*10.27,-12.26,80.1,.72),'F02_return_envelope_'+str(sg),'CE9D68')
    tips=[]
    for probe,neck,Rad in probes:
        # moving tip follows the battery until fully unloaded
        tip=at(probe,y=-max(gap-q['press'],0));extra=min(gap,q['press'])
        if extra>1.e-5:
            bb=tip.bounding_box();X,Z=bb.center().X,bb.center().Z
            tip=tag(tip.fuse(rod(X,neck-gap,Z,X,neck-gap+extra+.015,Z,Rad)).clean(),probe.label,('E4AF4B'if '_F'in probe.label else '26A8C9' if '_S_' in probe.label else 'CB85AC'))
        tips.append(tip)
    return fixed+[at(s,y=-gap)for s in sled]+[at(s,z=t)for s in cam]+[at(s,z=-dz) for s in eject]+tips+springs
 print(code,depth,len(fixed),len(sled),flush=True)
 force=sum(spec(code,item[2])['force'] for item in csvpins)
 return state,csvpins,dict(thickness=round(depth,3),low=low-.4,pcb_y=py,carrier_y=by-lift,force_N=round(force,3),open_tip_y=copper+q['press']-catch,button=travel,take_up=dwell,standby=standby,lift=lift,catch=catch,ejection=throw,**q)
def main():
 print('reading',base,flush=True)
 raw=import_step(base)
 cell=[p for g in raw.children for p in g.children if p.label.split('_')[0] in ['01','02','03','04','P1','P2','P3','P4']]
 assert len(cell)==8
 table=[];sizes={}
 for code in configs:
    state,rows,dim=build(code);table+=rows;sizes[code]=dim
    for name,t,dz in [('LOCK',0,0),('OPEN',standby,throw),('PRESS',travel,0),('EJECT',standby,throw)]:
        parts=state(t,dz)
        assembly=Compound(children=[copy.deepcopy(s)for s in parts],label=code+'_'+name)
        if name=='EJECT':
            pack=Compound(children=[at(s,z=-dz) for s in cell],label='Battery')
            assembly=Compound(children=[assembly,pack],label=code+'_EJECT')
        export_step(assembly,out/(code+'_'+name+'.step'))
        if t==0:
            pack=Compound(children=[copy.deepcopy(s)for s in cell],label='VHB1 A3.3 exterior')
            export_step(Compound(children=[assembly,pack],label=code+'_REFERENCE'),out/(code+'_WITH_VHB1.step'))
        print(code,name,'exported',flush=True)
 with (out/'pins.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows([['版本','位号','网络','电池 X','距 DC 端 d','电池 Z','针板顶视 U','针板顶视 V','建议铜盘直径','料号']]+table)
 (out/'dimensions.json').write_text(json.dumps(sizes,indent=2),'utf8')
if __name__=='__main__':main()



