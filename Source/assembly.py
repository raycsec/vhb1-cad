"""A3 assembly. Run with python assembly.py. All dimensions mm. Internal layout is an estimate."""
from VHB1 import *
from inside import layout
import os,csv
os.chdir(ROOT)
def geom(n):
    op,*p=n
    if op=='spun':
        x,seg=p
        def pos(q):return (x+q[0],0,q[1])
        edges=[(line if len(row)==2 else arc)(*[pos(pt) for pt in row])for row in seg]
        o=Solid.revolve(Face(Wire(edges)),360,Axis((x,0,0),(0,0,1)))
    elif op=='stake':
        x,z,seg=p
        def pos(q):return (x+q[0],q[1],z)
        edges=[(line if len(row)==2 else arc)(*[pos(pt) for pt in row])for row in seg]
        o=Solid.revolve(Face(Wire(edges)),360,Axis((x,0,z),(0,1,0)))
    elif op in ('slab','throat','ear'):
        pl,lo,hi,seg=p
        def pos(v):
            aa,bb=v
            return dict(xy=(aa,bb,lo),yz=(lo,aa,bb),xz=(aa,lo,bb))[pl]
        edges=[(line if len(row)==2 else arc)(*[pos(pt) for pt in row]) for row in seg]
        o=Solid.extrude(Face(Wire(edges)),dict(xy=(0,0,hi-lo),yz=(hi-lo,0,0),xz=(0,hi-lo,0))[pl])
    elif op=='ball':
        x,y,z,r=p
        o=Solid.make_sphere(r,Plane(origin=(x,y,z)))
    elif op=='profile':
        lo,hi,seg=p
        def pos(v):return (v[0],lo,H-v[1])
        edges=[(line if len(row)==2 else arc)(*[pos(pt) for pt in row])for row in seg]
        o=Solid.extrude(Face(Wire(edges)),(0,hi-lo,0))
    elif op=='edgeRoll':
        code,x,y,z,r,blank=p
        stock=geom(blank)
        xx=[x,-x] if code=='RampFlankRound' else [x]
        edges=[e for e in stock.edges() if e.geom_type==GeomType.LINE and
               any(e.distance_to(Vector(u,y,z))<1.e-5 for u in xx)]
        assert len(edges)==len(xx),(code,len(edges))
        o=one(stock.fillet(r,edges))
        assert o.is_valid and o.volume>stock.volume,code
    elif op=='box':
        x,X,y,y1,z,Z,r,axis=p
        o=Solid.make_box(X-x,y1-y,Z-z,Plane(origin=(x,y,z)))
        if r:o=one(o.fillet(r,o.edges() if axis=='all' else o.edges().filter_by({'z':Axis.Z,'y':Axis.Y}[axis])))
    elif op in ('z','y'):
        if op=='z':
            x,y,z,Z,R,r=p
            o=Solid.make_cylinder(R,Z-z,Plane(origin=(x,y,z)))
        else:
            x,y,Y,z,R,r=p
            o=Solid.make_cylinder(R,Y-y,Plane(origin=(x,y,z),z_dir=(0,1,0)))
        if r:o=one(o.fillet(r,o.edges().filter_by(GeomType.CIRCLE)))
    else:
        s,*tools=map(geom,p)
        o=one({'cut':s.cut,'fuse':s.fuse,'common':s.intersect}[op](*tools)).clean()
    return one(o)
def main():
    spec=layout(P,json.loads(Path('interior.json').read_text(encoding='utf-8-sig')))
    (ROOT/'guide.json').write_text(json.dumps(track(outline=True)))
    export_step(track(ramp_only=True),ROOT/'ramp.step')
    (ROOT/'layout.json').write_text(json.dumps(spec))
    COLORS.update({k:'#'+v for k,v in spec['colors'].items() if k!='gold'})
    ext=build()
    front,rear,cap,bead=ext.children[0].children
    cutter=geom(spec['cavity'])
    case=[tagged(a if material=='foot' else a.cut(cutter),a.label,material)for i,(a,material)in enumerate([(front,'body'),(rear,'rear'),(cap,'foot')])]+[bead]
    case[1]=tagged(case[1].fuse(*[geom(n)for n in spec['ribs']]).clean(),case[1].label,'rear')
    import copy
    pads=[tagged(pad,pad.label+'  |  soldered Cu','gold')for pad in ext.children[1].children]
    jack=list(ext.children[2].children)
    box=[Compound(children=case,label='A  Housing - 4 parts')]
    codes=['body','rear','foot','rubber']
    for name,items in spec['groups'].items():
        pieces=[]
        if name[0]=='J':pieces.extend(pads);codes+=['gold']*4
        if name[0]=='K':pieces.extend(jack);codes+=['seat','ring','pin']
        for label,material,node in items:
            try:s=tagged(geom(node),label,material)
            except Exception:print('Failure',name,label,flush=True);raise
            pieces.append(s);codes.append(material)
        box.append(Compound(children=pieces,label=name))
        print(name,len(pieces),flush=True)
    assy=Compound(children=box,label='A3 VHB1 3400 | GA')
    save(assy,ROOT/'A3.step',False)
    for fn,seq in [('Shell_bare',case[:2]+case[3:]),('Shell_complete',case),('Shell_half_front',case[:1]),('Shell_half_rear',case[1:2]),('Top_plate',case[2:3]),('Seal',case[3:])]+[(dict(W='Carrier',K='Main_PCB',J='FPC_FR4',H='Nickel')[g.label[0]],g.children)for g in box if g.label[0] in 'WKJH']:
        export_step(Compound(children=[copy.deepcopy(k)for k in seq],label=fn),ROOT/(fn+'.step'))
    with open('parts.csv','w',newline='',encoding='utf-8-sig') as file:
        w=csv.writer(file);w.writerow(['序号','组','零件','外观代号','色值','X min','Y min','Z min','X max','Y max','Z max','净体积 mm³（无字版）','来源'])
        for i,((g,s),code) in enumerate(zip([(g.label,s)for g in box for s in g.children],codes)):
            bb=s.bounding_box()
            note={'A':'壳体内外拟合，图 05、06、07、10、13','E':'图 01、03、04，松下 GA 外形','F':'图 01、03、04，松下 GA 外形','W':'用户确认一体塑料支架。端面及定位柱按影像估测，内部截面推定','K':'主板和接口按图 02、04、11 及图集 05 推定。内侧按可见范围','J':'图 02、12、13。用户确认背贴 FR4 无器件，排线折径及厚度推定','H':'图集 04 至 06、视频两端及图 02、11。焊点详见坐标表'}[g[0]]
            if 20<=i<24:note='用户确认铜块直接焊接，图 10、12、13。铜块背面齐平贴合 FPC，未另设焊料厚度。金色为观察色。'
            if i==2:note='按实物修订为等厚平片，无凸台。0.60 mm 为装配占位，未实测金属厚度。'
            if i==3:note='圆截面按持有人说明，线径按槽宽估算。未模拟装配压缩。'
            if i==0:note='图 06、10、12、13。四孔平台含斜面两端、两侧收窄棱和长边圆角。半径为估计值。'
            if i==1:note='图 05、10、13。长导筋、侧耳和弧形止挡分层，筋高受插座和板面约束，未实测。'
            if s.label.startswith('L6'):note='图集第 6 张可见 KT15 / 3800D 及相邻四处焊痕，标记与科特同名电池保护用 PTC 相符。模型保留包覆外形，厚度及内部叠层待测，未确认所有批次通用。'
            if s.label.startswith('R01'):note='图 02、04、11 与沉板结构。单片平板，端部开 U 形通槽。板厚、槽底圆角和侧隙为估计值。'
            w.writerow([i+1,g,s.label,code,COLORS[code],*[round(v,5)for v in [*bb.min,*bb.max,s.volume]],note])
    with open('welds.csv','w',encoding='utf-8-sig',newline='')as fp:
        d=csv.writer(fp);d.writerow(['标记','X / mm','Y / mm','Z / mm','表面法向轴','方向','压印直径 / mm（估）','深度 / mm（示意）','参考画面']);d.writerows(spec['spots'])
    print('Saved',len(codes),flush=True)
    marked=tagged(engrave(case[1]),case[1].label,'rear')
    enc=Compound(children=[case[0],marked,*case[2:]],label=box[0].label)
    a=Compound(children=[enc,*box[1:]],label='A3 VHB1 3400 | marked - GA')
    save(a,ROOT/'A3_marked.step',True)
    print('Done',flush=True)
if __name__=='__main__':main()
