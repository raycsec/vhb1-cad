from hub import safe_compare,group
from stack import *
import solo,base_final as base
count=int(sys.argv[1]);thin=count==0
if thin:
 import g4,thin_key,base_slim as base
 g4.key=thin_key
count=max(count,1)
centers=(-1,0,1)if count==3 else (0,)
main='G4_HUB'if count==3 else 'G4_SLIM' if thin else 'G4_SOLO'
aux='G4_EJECT_CENTER'if count==3 else main+'_OUT'
tr='G4_FRAME' if count==3 else main+'_FRAME'
spec=base.Layout()if thin else base.Layout(count)
def upright(s,k=0):
    q=s.moved(Location(Vector(27*k+(spec.low+spec.high)*.5,0,80.2),Vector(1,-1,0),180))
    q.label=s.label;q.color=s.color
    return q
def gauges():
    g=[tag(box(*spec.board),'V10_board_zone','229977')]
    for j,m in zip(centers,spec.ports):
        y0=j*27.-11.85
        r=2.2
        if thin:
            def sl(z,y):return Wire.make_polygon([(x,y+dy,z)for x,dy in [(-23.22,-r),(-23.08,-r),(-23.08,r),(-23.22,r)]],close=True)
            q=Solid.make_loft([sl(22.5,y0),sl(61.,m)],ruled=True).fuse(box(-23.22,-23.08,m-r,m+r,61.,73.65))
        else:q=box(-23.22,-23.08,m-r,m+r,22.50,73.65)
        def bend(k):return rod(-21.65,m-r,73.65,-21.65,m+r,73.65,k)
        curve=bend(1.57).cut(bend(1.43)).intersect(box(-24,-21.65,m-3,m+3,73.65,76)).solids()[0]
        ribbon=q.fuse(curve,box(-21.65,-17.10,m-r,m+r,75.08,75.22)).clean()
        g+=[tag(ribbon,'V12_back_channel_'+str(j),'D69C38'),tag(box(-23.08,-5.50,y0-.05,y0+.05,22.45,26.85),'V13_branch_'+str(j),'D69C38')]
    return g
def run():
    parts=(rail_parts() if count==3 else solo.rail_parts())+(base.make_base()if thin else base.make_base(count))
    g=gauges()
    assert all(o.is_valid for o in parts+g)
    r=check(parts);assert not r['bad'],r
    results={'pitch_mm':27 if count==3 else None,'board':spec.board,'gauge_pairs':safe_compare(parts,g),'frame_check':r,'cases':{}}
    print('Hardware',len(parts),results,flush=True)
    def encode(a):return base64.b64encode(a.tobytes()).decode()
    mesh=[]
    def meshadd(o):
        v,t=o.tessellate(.018,.14)
        mesh.append([o.label,encode(np.array([list(k) for k in v],dtype='<f4')),encode(np.array(t,dtype='<u2'))])
    for o in parts+g:meshadd(o)
    if thin:
        for o in frame():
            if o.label[:3]in ('A21','C02','C03'):meshadd(o)
    (p/(main+'.mesh.json')).write_text(json.dumps(mesh))
    export_step(group([upright(s)for s in parts],tr),out/(tr+'.step'))
    cases={}
    for n in ['LOCK','EJECT','OVER','SEAT','DOCK']:
        cases[n]=stepstate(*loadcases()[n if n!='DOCK'else 'READY'],cell_pack=n!='DOCK')
        checks=[]
        edge=[]
        for o in cases[n]:
            a=o.bounding_box()
            if a.max.Z>=71.99 or a.max.X>21.649 or a.min.X< -21.649:edge.append(o)
        for i in centers:checks.append(safe_compare([move(o,y=PITCH*i)for o in edge],parts+g))
        results['cases'][n]=checks
    results['dimensions']={}
    for n in [main,aux]:
        bays=[group([upright(s,i)for s in cases['EJECT'if i==0 and n==aux else 'LOCK']],f'Bay_{2+i if count==3 else 1}')for i in centers]
        bays+=[group([upright(s)for s in parts if s.label[0]==a],b)for a,b in [('M','Side_panels'),('Q','Common_base')]]
        assembly=group(bays,n)
        results['dimensions'][n]=[round(x,4)for x in assembly.bounding_box().size]
        print(n,results['dimensions'][n],flush=True)
        export_step(assembly,out/(n+'.step'))
    for n in [main,aux,tr]:
        loaded=import_step(out/(n+'.step'));solids=loaded.solids()
        assert len(solids)==len(parts)+(0 if n==tr else count*len(cases['LOCK']))
        assert all(s.is_valid and s.volume>0 for s in solids)
        print('Verified',n,len(solids),flush=True)
        results[n+'_parts']=len(solids)
    (out/(main+'.json')).write_text(json.dumps(results,indent=2))
if __name__=='__main__':run()
