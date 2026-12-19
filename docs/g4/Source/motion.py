from check import *
def cases():
 dct={}
 for d in (-1,8.265,18.3,21.276,22.18,23.60,25.53,36,49.0,50.14,50.1791641735,51.,52.5,53.,53.8,54.1,54.15002745947):
    dct['in_'+str(d)]=(2.4,.18,slide(d),d-52.81)
 for x in [2.45,1.2,0]:dct['cross_'+str(x)]=(2.4,.18,x,54.1500274595-52.81)
 for e in [1.56,1.12,.7,.18]:dct['seated_'+str(e)]=(2.40,.18,0.,e)
 for g in [.16,.13,.09,.04,0.]:dct['trigger_'+str(g)]=(2.40,g,0.,g)
 for b in [2.32,2.06,1.85,1.40,1.,.928,1.08275862,.90,.68,.40,.2,0.]:dct['make_'+str(b)]=(b,0.,0.,0.)
 for b in [.40,.68,.94,1.08275862,1.45,2.05,2.40,2.55,2.87,3.11,3.36,3.60,3.76,3.96,4.00,4.16,4.4]:dct['release_'+str(b)]=(b,0.,0.,0.)
 for g in [.04,.08,.14,.18]:dct['reset_'+str(g)]=(4.4,g,0.,0.)
 for e in [-.20,-1.56,-2.7,-4.5,-7,-27,-54.6]:dct['eject_'+str(e)]=(4.4,.18,0.,e)
 for s in [4.07,3.8,3.31,2.9,2.4]:dct['empty_'+str(s)]=(s,.18,0.,-55.)
 for e in [-60.,-64.5,-70.,-72.]:
    for v in [2.4,4.4]:dct[f'end_{e}_{v}']=(v,.18,0.,e)
 return dct
if __name__=='__main__':
 case=cases()
 index=int(sys.argv[1]);count=int(sys.argv[2]);report=[]
 for i,(key,vals) in enumerate(case.items()):
    if i%count!=index:continue
    b,g,x,e=vals
    pts=stepstate(*vals)
    # A gauging prism measures access from below and is absent from deliverable geometry.
    prism=tag(box(-5.50,5.50,-11.94,-10.825,22.20,26.50),'V01_under_FPC_reserve','00A6B2')
    egress=tag(box(-22.95,-5.5,-11.90,-11.80,22.45,26.85),'V02_exit_clearance','00A6B2')
    r=check(pts+[prism,egress])
    r['parts']=len(pts);r['lateral']=[4.4,.1];r['virtual_gauge']=[11.00,4.30,1.115]
    print(i,key,r['booleans'],len(r['bad']),flush=True)
    bounds=[p.bounding_box()for p in pts]
    core=[b for b,a in zip(bounds,pts) if a.label[:3]not in ('C02','C03','A21')]
    assert min(b.min.Y for b in core)>=-11.94001
    r['body_thickness']=round(max(b.max.Y for b in core)-min(b.min.Y for b in core),6)
    assert min(bb.min.Y for bb in bounds)>-15.70001 and max(bb.max.Y for bb in bounds)<10.90001
    assert min(bb.min.X for bb in bounds)>-21.90001 and max(bb.max.X for bb in bounds)<21.90001
    t=track(b);y=lift(b,g)
    report.append(dict(i=i,stage=key,s=b,g=g,x=x,e=e,board=t,latch=y,press=max(0.,.24-t),**r))
 P('verified'+str(index)+'.json').write_text(json.dumps(report,indent=1))


