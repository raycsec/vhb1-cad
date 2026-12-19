from g4 import *
from shapely.geometry import LineString,Point,box as rect
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
nets={}
for row in board['tracks']:
 pts=[(7.50-u,66.4-v)for u,v in row['pts']]
 nets.setdefault(row['net'],[]).append(LineString(pts).buffer(row['width']/2,quad_segs=10))
for row in board['pads']:
 x=7.5-row['u'];z=66.4-row['v']
 w=row['w']/2;h=row['h']/2;r=row['r']
 body=Point(x,z).buffer(w,quad_segs=16) if row['shape']=='circle' else rect(x-w+r,z-h+r,x+w-r,z+h-r).buffer(r,quad_segs=8)
 nets[row['net']].append(body)
bodies={k:unary_union(ss).simplify(.0003,preserve_topology=True) for k,ss in nets.items()}
polys=[]
for key,q in bodies.items():
 print(key,q.geom_type,round(q.area,3),flush=True)
 assert q.geom_type=='Polygon'
 polys.append([key,list(q.exterior.coords),[list(h.coords) for h in q.interiors]])
(p/'cu.json').write_text(json.dumps(polys))
for k in ['LOCK','OPEN']:
 layer=[]
 for net,plane in bodies.items():
    pieces=[]
    bands=[19.0]+list(np.linspace(27.4,43.4,17))+[70.0]
    for a,b in zip(bands,bands[1:]):
        s=plane.intersection(rect(-8,a,8,b))
        if s.is_empty:continue
        parts=list(s.geoms)if hasattr(s,'geoms')else [s]
        d=.58 if k=='OPEN'else 0
        za=flex(a,d)-.0625;zb=flex(b,d)-.0625
        for region in parts:
            if region.area<.00001:continue
            region=orient(region)
            def wire(points):return Wire.make_polygon([(x,za+(z-a)/(b-a)*(zb-za),z)for x,z in list(points.coords)[:-1]],close=True)
            face=Face(wire(region.exterior),[wire(t)for t in region.interiors])
            pieces.append(Solid.extrude(face,(0,.035,0)))
    a=pieces[0].fuse(*pieces[1:]).clean()
    assert len(a.solids())==1 and a.is_valid
    layer.append(tag(a,net,'EF9E41' if net.startswith('P') else '56AAEA' if net.startswith('N')else 'AC8FCA'))
 export_step(Compound(children=layer,label=k+'_G4I_copper_35um'),out/('G4_Cu_'+k+'.step'))
 test=import_step(out/('G4_Cu_'+k+'.step'));assert test.is_valid and len(test.solids())==6
 print('PASS',k)

