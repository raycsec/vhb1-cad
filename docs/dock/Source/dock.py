"""VHB1 long-insertion test dock. mm, A3.3 coordinate frame. build123d 0.13.
Prototype layouts, not machining releases. Paths relative to this script.
Usage: python dock.py path/to/A3.step
"""
from build123d import *
import sys,math,csv,json,copy,os
from pathlib import Path as P
root=P(__file__).resolve().parent
out=root if (root/'A3.step').exists() or not (root/'../../outputs/VHB1_Dock').exists() else (root/'../../outputs/VHB1_Dock').resolve()
base=P(sys.argv[1]) if len(sys.argv)>1 else root.parent/'Hasselblad_VHB1_A3/A3.step'
configs={
 'K8':dict(pn='0950-0-15-20-64-14-11-0',free=4.216,press=.508,stroke=1.016,stem=.49,barrel=.94,flange=1.09,land=1.10,pitch=1.32,gf=50),
 'T6':dict(pn='0965-0-15-20-80-14-11-0',free=2.540,press=.305,stroke=.610,stem=1.07,barrel=1.50,flange=1.83,land=1.83,pitch=2.12,gf=115)}
configs['S8']={**configs['K8'],'sense_stem':.35,'sense_force_target_gf':35}
def stem(q,net):return q.get('sense_stem',q['stem']) if net.endswith('_S') else q['stem']
copper=-8.44;lift=1.30;seat=.06;board=.60;metal=.55;travel=6.;r=.50;slop=.04
# d is measured from the DC-jack end. The battery's contact side is -Y.
def pins(code):
 q=configs[code];p=q['pitch']
 for pm,d in [('P',8.265),('N',18.265)]:
    jobs=[('F1',-p),('S',0),('F2',p)]if code!='T6'else [('F1',-p/2),('S',p/2)]
    for name,shift in jobs:yield pm+'_'+name,2.05,d+shift
 yield 'SCL',-1.65,11.665
 yield 'SDA',-1.65,14.865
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
 outer=box(-10.25,10.25,-11.1,11.10,4,68.40)
 inside=box(-10.25,10.25,-10.55,10.25,3,70)
 for sign in [-1,1]:
    x=sign*10.25
    outer=outer.fuse(rod(x,0,4,x,0,68.40,11.10))
    inside=inside.fuse(rod(x,-.10,3,x,-.10,70,10.35))
 outer=outer.fuse(box(-12.2,12.2,-11.1,-8.8,4,68.40))
 sleeve=outer.cut(inside,box(-11.1,11.1,-14,-10.47,3,69)).clean()
 return sleeve
def build(code):
 q=configs[code];h=q['free']-q['press'];py=copper-h-seat;by=py-board-metal
 low=min(-14.12,by-lift-.11);depth=11.10-low+.55
 fixed=[];sled=[];cam=[];probes=[];csvpins=[]
 def add(dst,s,n,col='546275'):dst.append(tag(s,n,col))
 add(fixed,shell(),'A01_guide_sleeve','73889B')
 # safety key supported on a thin bridge, ahead of the contacts
 cross=box(-11.10,11.10,-10.94,-10.55,24,29)
 key=box(3.64,4.56,-10.60,-9.56,24.25,28.75)
 key=key.fillet(.19,[e for e in key.edges()if e.center().Y> -9.561 and e.length>.91])
 add(fixed,cross.fuse(key).clean(),'A02_orientation_key','274B59')
 # stepped stop with open space for leads beyond the pin board
 stop=box(-18,18,-10.4,10.4,68.40,69.9)
 stop=stop.cut(box(-4.2,4.2,4,12,68,71))
 add(fixed,stop,'A03_end_stop','778D9C')
 for sign in [-1,1]:
    a,b=sorted([sign*11.14,sign*12.20])
    add(fixed,box(a,b,low,-11.1,1.82,68.40),'A04_cheek_'+str(sign))
    a,b=sorted([9.22*sign,11.10*sign])
    # fixed rails guide the cam wings from above
    cap=box(a,b,-11.1,-10.56,4,68.40).cut(box(-13,13,-12,-10.5,23.99,29.01))
    for j,s in enumerate(cap.solids()):add(fixed,s,'A05_upper_track_'+str(sign)+'_'+str(j))
    a,b=sorted([sign*9.45,sign*11.10])
    wing=box(a,b,-14.02,-11.18,2,60)
    for cz in (15.5,54.5):
        zz=[cz-travel,cz-4.8,cz-1.2,cz];yy=[-11.75,-11.75,-11.75-lift,-11.75-lift]
        path=[link(yy[i],zz[i],yy[i+1],zz[i+1],a-.15,b+.15,r+slop)for i in range(3)]
        wing=wing.cut(path[0].fuse(*path[1:]).clean()).clean()
        xa,xb=sorted([sign*7.8,sign*9.02])
        lug=box(xa,xb,min(by,-12.40),-11.05,cz-1.4,cz+1.4)
        # plate and ears are one rigid component
        if sign<0 and cz==15.5:plate=box(-8.5,8.5,by,py-board,11,67)
        plate=plate.fuse(lug)
        add(sled,rod(sign*9.02,-11.75,cz,sign*11.04,-11.75,cz,r),'B02_follower_%d_%d'%(sign,cz),'BCC4CD')
    add(cam,wing,'C01_cam_'+str(sign),'DC8C40')
    # plate travel stops, only outside the slider window
    a,b=sorted([sign*6.65,sign*8.77])
    for idx,(za,zb)in enumerate([(10.12,10.94),(67.06,68.35)]):
        add(fixed,box(a,b,low,-10.60,za,zb),'A06_Zguide_%s_%d'%(sign,idx))
    a,b=sorted([sign*9.09,sign*9.39])
    slotguide=box(a,b,low,-11.1,11,66.8)
    for z_p in (15.5,54.5):
        slotguide=slotguide.cut(link(-13.05,z_p,-11.75,z_p,a-.1,b+.1,.56))
    add(fixed,slotguide,'A07_Xguide_'+str(sign))
    a,b=sorted([sign*9.45,sign*11.08])
    if low< -14.13:add(fixed,box(a,b,low,-14.12,1.9,68.38),'A08_lower_track_'+str(sign))
 add(cam,box(-9.45,9.45,-14.02,-11.18,2.05,3.95),'C02_cam_crossbar','DC8C40')
 add(cam,box(-4,4,low-.55,-14.02,2.12,3.88),'C03_flush_tab','ED993E')
 cover=box(-12.20,12.2,low-.55,low,1.82,68.40)
 cover=cover.cut(box(-4.14,4.14,low-1,low+.25,1.98,10.02))
 add(fixed,cover,'A09_actuator_cover','94A7B5')
 # Lower plane of the tooth bears on the shoulder at d=52.54 after 0.16 take-up.
 tooth=box(-.75,.85,py-board-.15,-9.25,12.42,15.70)
 tooth=tooth.fillet(.12,[e for e in tooth.edges() if e.center().Y>-9.251])
 plate=plate.fuse(tooth).clean()
 add(sled,plate,'B01_drop_latch_and_carrier','395367')
 add(sled,box(-7.5,7.5,py-board,py,44.4,66.4),'B03_probe_PCB','087866')
 # Envelope models, without spring internals. The whole nominal base stack includes the solder allowance.
 for i,(net,x,d) in enumerate(pins(code),1):
    z=68.4-d;Rad=stem(q,net)/2;top=copper;neck=py+seat+q['free']-q['stroke']
    gold='E4AF4B' if '_F' in net else '26A8C9' if net.endswith('_S') else 'CB85AC'
    def yrod(y,Y,R):return rod(x,y,z,x,Y,z,R)
    basep=py+seat
    flange=.41 if code=='T6'else .56
    can=yrod(py,basep+.01,q['land']/2).fuse(yrod(basep,basep+flange,q['flange']/2),yrod(basep+flange-.01,neck,q['barrel']/2)).clean()
    add(sled,can,'J%02d_%s_body'%(i,net),gold)
    tip=yrod(neck,top,Rad)
    tip=tip.fillet(min(Rad*.98,.244),[e for e in tip.edges()if abs(e.center().Y-top)<1.e-5])
    probes.append((tag(tip,'J%02d_%s_tip'%(i,net),gold),neck,Rad))
    pn='RFQ-ONLY-035' if code=='S8' and net.endswith('_S') else q['pn']
    csvpins.append([code,'J%02d'%i,net,x,round(d,4),round(z,4),round(7.5-x,4),round(d-2,4),q['land'],pn])
 def state(t):
    gap=lift*(1-min(1,max(0,(t-1.2)/3.6)))
    tips=[]
    for probe,neck,Rad in probes:
        # moving tip follows the battery until fully unloaded
        tip=at(probe,y=-max(gap-q['press'],0));extra=min(gap,q['press'])
        if extra>1.e-5:
            bb=tip.bounding_box();X,Z=bb.center().X,bb.center().Z
            tip=tag(tip.fuse(rod(X,neck-gap,Z,X,neck-gap+extra+.015,Z,Rad)).clean(),probe.label,('E4AF4B'if '_F'in probe.label else '26A8C9' if '_S_' in probe.label else 'CB85AC'))
        tips.append(tip)
    return fixed+[at(s,y=-gap)for s in sled]+[at(s,z=t)for s in cam]+tips
 print(code,depth,len(fixed),len(sled),flush=True)
 force=sum(q.get('sense_force_target_gf',q['gf']) if item[2].endswith('_S') else q['gf'] for item in csvpins)
 return state,csvpins,dict(thickness=round(depth,3),low=low-.55,pcb_y=py,carrier_y=by-lift,force_N=force*.00980665,open_tip_y=copper+q['press']-lift,**q)
def main():
 print('reading',base,flush=True)
 raw=import_step(base)
 cell=[p for g in raw.children for p in g.children if p.label.split('_')[0] in ['01','02','03','04','P1','P2','P3','P4']]
 assert len(cell)==8
 table=[];sizes={}
 for code in configs:
    state,rows,dim=build(code);table+=rows;sizes[code]=dim
    for name,t in [('LOCK',6),('OPEN',0)]:
        parts=state(t)
        assembly=Compound(children=[copy.deepcopy(s)for s in parts],label=code+'_'+name)
        export_step(assembly,out/(code+'_'+name+'.step'))
        if t==6:
            pack=Compound(children=[copy.deepcopy(s)for s in cell],label='VHB1 A3.3 exterior')
            export_step(Compound(children=[assembly,pack],label=code+'_REFERENCE'),out/(code+'_WITH_VHB1.step'))
        print(code,name,'exported',flush=True)
 with (out/'pins.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows([['版本','位号','网络','电池 X','距 DC 端 d','电池 Z','针板顶视 U','针板顶视 V','建议铜盘直径','料号']]+table)
 (out/'dimensions.json').write_text(json.dumps(sizes,indent=2),'utf8')
if __name__=='__main__':main()

