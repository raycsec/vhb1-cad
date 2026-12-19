"""VHB1 long-insertion test dock. mm, A3.3 coordinate frame. build123d 0.13.
Prototype layouts, not machining releases. Paths relative to this script.
Usage: python dock.py path/to/A3.step
"""
from build123d import *
import sys,math,csv,json,copy,os
from pathlib import Path as P
root=P(__file__).resolve().parent
out=root if (root/'A3.step').exists() or not (root/'../../outputs/VHB1_Dock_Slim').exists() else (root/'../../outputs/VHB1_Dock_Slim').resolve()
base=P(sys.argv[1]) if len(sys.argv)>1 else root.parent/'Hasselblad_VHB1_A3/A3.step'
# Button is at the mouth, pressed +Z. X and Y are the A3 axes.
configs={
 'U6':dict(pn='0965-0-15-20-50-14-11-0',free=2.54,press=.24,stroke=.61,stem=1.067,barrel=1.50,flange=1.83,land=1.98,pitch=2.24,force=.6925,can=1.93),
 'U8':dict(pn='P70-7000045',free=2.5,press=.475,stroke=.55,stem=.60,barrel=1.06,flange=1.10,land=1.20,pitch=1.42,force=.68,can=1.88),
 'UM8':dict(pn='RFQ-F080',free=2.5,press=.475,stroke=.70,stem=.80,barrel=1.26,flange=1.40,land=1.50,pitch=1.32,force=.80,can=1.70,sense_stem=.35)}
def stem(q,net):
 if '_' not in net:return 1.067 if q.get('pn','').startswith('0965') else .60
 return q.get('sense_stem',q['stem']) if net.endswith('_S') else q['stem']
copper=-8.44;seat=.06;board=.40;travel=3.6;r=.32;slop=.035;throw=7.;pivot=-10.23
def motion_for(code):
    lift,catch,dwell,overlap=(.80,.74,1.10,.55) if code=='U6' else (.95,.90,.60,.69)
    run=travel-dwell
    standby=dwell+run*catch/lift
    return lift,catch,dwell,run,standby,overlap
def pins(code):
 q=configs[code];p=q['pitch']
 for pm,d in [('P',8.265),('N',18.265)]:
    for name,shift in ([('F1',-p/2),('S',p/2)]if code=='U6'else [('F1',-p),('S',0),('F2',p)]):
        yield pm+'_'+name,1.69 if code=='UM8'and name=='S'else 2.05,round(d+shift,4)
 yield 'SCL',-1.65,11.665
 yield 'SDA',-1.65,14.865
def spec(code,net):
 p=configs[code]
 if code=='UM8':
    if net.endswith('_S'):return dict(**{**p,'pn':'RFQ-S035','barrel':.66,'flange':.75,'land':.80,'force':.35})
    if '_'not in net:return configs['U8']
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
 outer=box(-10.25,10.25,-10.90,10.90,4,68.4)
 inside=box(-10.25,10.25,-10.55,10.25,3,70)
 for s in (-1,1):
    x=s*10.25
    outer=outer.fuse(rod(x,0,4,x,0,68.4,10.9))
    inside=inside.fuse(rod(x,-.10,3,x,-.10,70,10.35))
 return outer.cut(inside,box(15.36,16.19,-12,-6.8,61.32,69),box(-16.19,-15.36,-12,-6.8,61.32,69),box(-15.5,15.5,-15,-10.44,3,69)).clean()
def build(code):
 lift,catch,dwell,run,standby,overlap=motion_for(code)
 def gap_at(t):return lift*min(1,max(0,(t-dwell)/run))
 q=configs[code];h=q['free']-q['press'];py=copper-h-seat;by=py-board
 low=-12.;depth=10.9-low
 fixed=[];sled=[];cam=[];eject=[];probes=[];csvpins=[]
 def add(dst,s,n,col='546275'):dst.append(tag(s,n,col))
 add(fixed,shell(),'A01_guide_sleeve','728899')
 cross=box(-12.75,12.75,-10.77,-10.44,24,29)
 key=box(3.64,4.56,-10.60,-9.56,24.25,28.75)
 key=key.fillet(.19,[e for e in key.edges()if e.center().Y>-9.561 and e.length>.91])
 add(fixed,cross.fuse(key).clean(),'A02_orientation_key','274B59')
 stop=box(-18.95,18.95,-9.40,10.40,68.40,80.90).cut(box(-4.4,4.4,-12,3.1,68,82))
 # Central carrier has an open back. Board is edge-bonded flush between the rails.
 plate=box(-13.82,13.82,-11.04,-10.46,12.42,16.90)
 tooth=box(-.75,.85,-10.72,-10.25+overlap,12.42,15.80)
 tooth=tooth.fillet(.10,[e for e in tooth.edges() if e.center().Y>-10.25+overlap-.001])
 plate=plate.fuse(tooth)
 for sign in [-1,1]:
    def sb(a,b,y,Y,z,Z):return box(*sorted((sign*a,sign*b)),y,Y,z,Z)
    # Tail cartridge and through-guided push rod.
    stop=stop.cut(sb(15.36,16.19,-11,1.50,68.30,70.12),sb(12.15,16.75,-4.4,.4,68.25,80.10))
    stop=stop.fuse(rod(sign*14.45,-2,70.12,sign*14.45,-2,80.22,.97))
    stop=stop.cut(rod(sign*14.45,-2,70.03,sign*14.45,-2,81.1,.76))
    # Stainless side carriage; the central section has no additional backplate.
    spine=sb(7.5,9.18,-11.04,-10.46,16,67).cut(sb(7.45,9.22,-10.84,-10.4,23.87,29.13))
    plate=plate.fuse(spine)
    a,b=sorted((sign*16.9,sign*18.6))
    wing=box(a,b,-11.79,-9.58,-.85,60)
    for cz in (15.5,54.5):
        zz=[cz,cz-dwell,cz-travel,cz-travel-.5];yy=[pivot,pivot,pivot-lift,pivot-lift]
        path=[link(yy[i],zz[i],yy[i+1],zz[i+1],a-.15,b+.15,r+slop) for i in range(3)]
        wing=wing.cut(path[0].fuse(*path[1:]).clean()).clean()
        lug=sb(8.52,16.24,-11.04,-10.48,cz-1.4,cz+1.4).fuse(sb(15.10,16.24,-10.84,-9.84,cz-1.4,cz+1.4))
        plate=plate.fuse(lug)
        add(sled,rod(sign*16.24,pivot,cz,sign*18.54,pivot,cz,r),'B02_follower_%d_%d'%(sign,cz),'BCC4CD')
    add(cam,wing,'C01_side_cam_'+str(sign),'DD8738')
    # Rails sit in the side crescent, outside the swept battery profile.
    add(fixed,sb(18.65,19.10,low,-6.20,4,68.40).cut(rod(10.25*sign,0,3,10.25*sign,0,69,10.9)),'A04_outer_cheek_'+str(sign))
    add(fixed,sb(16.32,18.65,-9.48,-8.40,4,68.40).cut(rod(10.25*sign,0,3,10.25*sign,0,69,10.9)),'A05_upper_track_'+str(sign))
    add(fixed,sb(16.32,18.65,low,-11.85,-1.47,80.9),'A10_lower_track_'+str(sign))
    add(fixed,sb(16.91,18.65,-11.85,-9.50,-1.48,-.85),'A11_button_stop_'+str(sign))
    add(fixed,sb(16.84,18.65,-11.85,-9.48,63.60,64.70).cut(rod(sign*17.75,-10.70,63.5,sign*17.75,-10.70,64.8,.78)),'A12_cam_limit_'+str(sign))
    for i,(u,v)in enumerate(((11.51,12.36),(67.06,68.4))):
        # Side guide rails give the perimeter frame its constant depth
        add(fixed,sb(9.20 if i==0 else 7.82,14.96,low,-10.44,u,v),'A06_end_stop_'+str(sign)+'_'+str(i))
    a,b=sorted((sign*16.32,sign*16.83))
    slotguide=box(a,b,-11.85,-9.48,4.64,68.4)
    for z_p in (15.5,54.5):slotguide=slotguide.cut(link(pivot-lift,z_p,pivot,z_p,a-.1,b+.1,r+.045))
    add(fixed,slotguide,'A07_pin_guide_'+str(sign))
    for i,(ua,ub) in enumerate([(4.60,11.51),(12.36,13.97),(17.02,53.01),(56.0,67.06)]):
        rim=sb(14.01 if i==1 else 9.30,15.25,low,-10.44,ua,ub)
        if i==2:rim=rim.cut(sb(9.1,13,-10.84,-10.41,23.9,29.1))
        add(fixed,rim,'A08_perimeter_'+str(sign)+'_'+str(i))
    # Retainer ledges clear at catch. Only 0.20 mm axial play is needed for triggering.
    e_low=-9.84-catch
    add(fixed,sb(15.25,16.32,low,e_low-.09,56.08,68.4),'A17_shoe_floor_'+str(sign))
    add(fixed,sb(15.36,16.32,-9.67,-9.42,56.10,61.3).cut(rod(10.25*sign,0,55,10.25*sign,0,62,10.9)),'A18_shoe_roof_'+str(sign))
    add(fixed,sb(15.25,16.32,e_low-.08,-9.85,47.55,49.10),'A13_ejection_limit_'+str(sign))
    arm=sb(15.44,16.12,e_low,-9.76,56.10,69.85)
    piston=sb(15.44,16.12,e_low,1.4,68.4,69.85)
    pad=sb(13.0,16.0,-3.7,-.3,68.40,69.85)
    piston=piston.fuse(rod(sign*14.45,-2,69.7,sign*14.45,-2,80.80,.67),pad)
    add(eject,arm.fuse(piston).clean(),'E01_trip_shoe_'+str(sign),'199987')
    add(fixed,sb(16.32,18.95,-11.85,-9.40,68.4,80.9).cut(rod(sign*17.75,-10.7,68.32,sign*17.75,-10.7,80.1,.81)),'A14_return_socket_'+str(sign))
 add(fixed,stop,'A03_end_stop','778D9C')
 add(cam,box(-16.90,16.90,-11.80,-11.04,-.84,.88),'C02_button_bridge','DC8C40')
 # A single transverse pushbutton with raised corner grips. Stops and rails bound its depth.
 button=box(-16.8,16.8,-11.80,-11.04,-3.72,-.84)
 for a,b in ((-16.8,-15.38),(15.38,16.8)):button=button.fuse(box(a,b,-11.32,-10.06,-3.72,-.84))
 button=button.clean()
 button=button.fillet(.18,[e for e in button.edges()if e.center().Z < -3.719])
 for xi in [-11,-8,-5,-2,2,5,8,11]:button=button.cut(rod(xi,-12.2,-3.77,xi,-10.91,-3.77,.15))
 add(cam,button,'C03_PRESS','F48937')
 add(sled,plate.clean(),'B01_open_carriage','395367')
 add(sled,box(-7.5,7.5,py-board,py,44.4,66.4),'B03_probe_PCB','087866')
 # Envelope models, without spring internals. The whole nominal base stack includes the solder allowance.
 for i,(net,x,d) in enumerate(pins(code),1):
    z=68.4-d;Rad=stem(q,net)/2;top=copper;part=spec(code,net);neck=py+seat+part['can']
    gold='E4AF4B' if '_F' in net else '26A8C9' if net.endswith('_S') else 'CB85AC'
    def yrod(y,Y,R):return rod(x,y,z,x,Y,z,R)
    basep=py+seat
    flange=.60 if part['pn'].startswith('P70')else .41 if code=='U6'else .36
    can=yrod(py,basep+.01,part['land']/2).fuse(yrod(basep,basep+flange,part['flange']/2),yrod(basep+flange-.01,neck,part['barrel']/2)).clean()
    if code=='U6':
        can=can.fuse(yrod(basep+.405,basep+.71,.815)).clean()
    if part['pn'].startswith('P70'):
        can=can.cut(yrod(basep+1.32,neck+.01,.6).cut(yrod(basep+1.30,neck+.02,.515)))
        can=can.fillet(.085,[e for e in can.edges()if abs(e.center().Y-neck)<1.e-5])
    add(sled,can,'J%02d_%s_body'%(i,net),gold)
    tip=yrod(neck,top,Rad)
    tip=tip.fillet(min(Rad*.98,.30 if code=='U6' else .09),[e for e in tip.edges()if abs(e.center().Y-top)<1.e-5])
    probes.append((tag(tip,'J%02d_%s_tip'%(i,net),gold),neck,Rad))
    pn=part['pn']
    csvpins.append([code,'J%02d'%i,net,x,round(d,4),round(z,4),round(7.5-x,4),round(d-2,4),part['land'],pn])
 def state(t,dz=0,coil=True):
    gap=gap_at(t)
    springs=[]
    if coil:
        for sg in (-1,1):
            # Conservative outside envelopes used for clearance and STEP. The viewer draws coils.
            add(springs,rod(sg*14.45,-2,69.85-dz,sg*14.45,-2,80.1,1.58).cut(rod(sg*14.45,-2,69-dz,sg*14.45,-2,80.5,1.06)),'F01_eject_envelope_'+str(sg),'9D93CD')
            add(springs,rod(sg*17.75,-10.7,60+t,sg*17.75,-10.7,80.1,.72),'F02_return_envelope_'+str(sg),'CE9D68')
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
 return state,csvpins,dict(thickness=round(depth,3),low=low,overlap=overlap,board=board,closed_back=by,back_margin=round(by-lift-low,4),pcb_y=py,carrier_y=by-lift,force_N=round(force,3),open_tip_y=copper+q['press']-catch,button=travel,take_up=dwell,standby=standby,lift=lift,catch=catch,ejection=throw,**q)
def main():
 print('reading',base,flush=True)
 raw=import_step(base)
 cell=[p for g in raw.children for p in g.children if p.label.split('_')[0] in ['01','02','03','04','P1','P2','P3','P4']]
 assert len(cell)==8
 table=[];sizes={}
 for code in configs:
    lift,catch,dwell,run,standby,overlap=motion_for(code);state,rows,dim=build(code);table+=rows;sizes[code]=dim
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




