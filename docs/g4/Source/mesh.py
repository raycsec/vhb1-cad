from g4 import *
import base64,csv
def enc(v):return base64.b64encode(v.tobytes()).decode()
def geom(o):
 v,t=o.tessellate(.014,.12)
 V=np.array([list(k)for k in v],dtype='<f4')
 assert len(V)<65536
 return [o.label,enc(V),enc(np.array(t,dtype='<u2'))]
assets=[];qa={}
for name in ['LOCK','OVER','EJECT','DOCK','SEAT']:
 step=import_step(out/('G4_'+name+'.step'))
 parts=[o for gp in step.children for o in gp.children]
 assert len(parts)==len(stepstate(*loadcases()[name if name!="DOCK"else"READY"],cell_pack=name!="DOCK")) and all(o.is_valid and len(o.solids())==1 and o.volume>0 for o in parts)
 scopes={}
 for group in ('all','body','battery','pins','module'):
    pts=[o for o in parts if group=='all' or (group=='module' and o.label[:3]not in ['C02','C03','A21']) or (group=='body'and o.label[0]not in '0P')or(group=='battery'and o.label[0]in '0P')or(group=='pins' and o.label[0]=='J')]
    if not pts:continue
    boxes=[o.bounding_box()for o in pts]
    dims=np.array([list(b.min)for b in boxes]).min(axis=0)
    D=np.array([list(b.max)for b in boxes]).max(axis=0)
    scopes[group]=dict(min=dims.round(5).tolist(),max=D.round(5).tolist(),XYZ=(D-dims).round(5).tolist())
 qa[name]=scopes
 print(name,len(parts),scopes['all'],flush=True)
 if name=='LOCK':
    assets=[geom(o)for o in parts]
    (p/'meshes.json').write_text(json.dumps(assets,separators=(',',':')))
    print(len(assets),flush=True)
    b1=next(o for o in parts if o.label.startswith('01__'))
    profile=b1.intersect(Plane(origin=(2.05,0,0),z_dir=(1,0,0)))
    def dump(items):return [[[round(a.Z,5),round(a.Y,5)]for a in [ed@t for t in np.linspace(0,1,2 if ed.geom_type==GeomType.LINE else 17)]]for ed in items if ed.bounding_box().min.Y<-5 and ed.bounding_box().max.Z>38]
    (p/'profile.json').write_text(json.dumps(dump(profile.edges())))
    with (out/'components.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['组件','零件','X min','Y min','Z min','X max','Y max','Z max','体积 mm³'])
        for gp in step.children:
            for o in gp.children:
                bb=o.bounding_box();writer.writerow([gp.label,o.label]+[round(x,5)for x in (*bb.min,*bb.max,o.volume)])
(out/'dimensions.json').write_text(json.dumps(qa,indent=2))


