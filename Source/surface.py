# coding: utf-8
"""Generate a textured glTF 2.0 model from the reference B-Rep, with part names, in SI units."""
from pathlib import Path
import numpy as np, cv2, json, struct, os,sys
from build123d import import_step
from OCP.BRep import BRep_Tool
from OCP.BRepLib import BRepLib_ToolTriangulatedShape
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from PIL import Image
import VHB1 as model
import resvg_py, io
os.chdir(model.ROOT)
from collections import defaultdict
H=model.H;R=model.R;C=model.C
rng=np.random.default_rng(190425)
def tex():
    a=np.asarray(Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_path="VHB1_label.svg",width=6144,dpi=96,skip_system_fonts=True))).convert('RGBA'))[:,:,3].astype(np.float32)/255
    a=cv2.resize(a,(4096,round(4096*R*2/H)),interpolation=cv2.INTER_AREA)
    im=np.array([35,36,39],np.float32)+(np.array([166,164,158],np.float32)-[35,36,39])*a[:,:,None]
    Image.fromarray(np.uint8(im)).save('Back_Albedo.png')
    def relief(h,w,amp,alpha,pre):
        noise=rng.normal(size=(h,w)).astype(np.float32)
        dem=cv2.GaussianBlur(noise,(3,3),.52)*amp-0.22*alpha
        sy,sx=np.gradient(dem)
        normal=np.stack([-sx,sy,np.ones_like(sy)],axis=2)
        normal/=np.linalg.norm(normal,axis=2,keepdims=True)
        n=np.clip(np.round(normal*127.5+127.5),0,255).astype(np.uint8)
        Image.fromarray(n).save(pre+'_Normal.png')
        rough=np.clip(133-24*alpha+np.round(5*noise),30,250)
        rgb=np.uint8(np.stack([rough*0+255,rough,rough*0+8],axis=2))
        Image.fromarray(rgb).save(pre+'_ORM.png')
    relief(512,512,.145,0,'Grain')
    b=cv2.resize(a,(2048,round(2048*R*2/H)),interpolation=cv2.INTER_AREA)
    relief(*b.shape,.137,b,'Back')
tex()
def plate07():
    data=resvg_py.svg_to_bytes(svg_path="Label_07.svg",width=4096,dpi=96,skip_system_fonts=True)
    a=np.array(Image.open(io.BytesIO(data)).convert('RGBA'))[:,:,3].astype(np.float32)/255.
    pixels=np.array([35,36,39],np.float32)+np.array([119,117,110],np.float32)*a[:,:,None]
    Image.fromarray(np.uint8(pixels)).save('Plate07.png')
plate07()
buf=bytearray()
doc={'asset':{'version':'2.0','generator':'VHB1 CAD reference | B-Rep triangulation in metres'},'scene':0,'scenes':[{'name':'VHB1 3400 mAh','nodes':[0]}],'nodes':[{'name':'X2D II 100C  |  VHB1','children':[]}],'meshes':[],'materials':[],'textures':[],'images':[],'accessors':[],'bufferViews':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]}
def push(k,ob):
    i=len(doc[k]);doc[k].append(ob);return i
def store(b,t=None):
    buf.extend(b'\0'*(-len(buf)%4))
    v={'buffer':0,'byteOffset':len(buf),'byteLength':len(b)}
    buf.extend(b)
    if t:v['target']=t
    return push('bufferViews',v)
def attr(a,idx=False):
    b=np.asarray(a,dtype='<u4' if idx else '<f4')
    v=store(b.tobytes(),34963 if idx else 34962)
    k='SCALAR' if idx else ('VEC'+str(a.shape[1]))
    m={'bufferView':v,'type':k,'count':len(b),'componentType':5125 if idx else 5126}
    if not idx:m.update({'min':b.min(0).tolist(),'max':b.max(0).tolist()})
    return push('accessors',m)
def img(p):
    q=push('images',dict(name=p,mimeType='image/png',bufferView=store(Path(p+'.png').read_bytes())))
    return push('textures',dict(name=p,sampler=0,source=q))
grn,grm,nam,nrn,nrm=[img(q) for q in ['Grain_Normal','Grain_ORM','Back_Albedo','Back_Normal','Back_ORM']]
def mat(name,rgb,met,rgh,nm=None,orm=None,base=None):
    pbr=dict(baseColorFactor=rgb+[1.],metallicFactor=met,roughnessFactor=rgh)
    m=dict(name=name,pbrMetallicRoughness=pbr)
    if nm is not None:m['normalTexture']={'index':nm,'scale':.62}
    if base is not None:pbr['baseColorTexture']={'index':base}
    if orm is not None:pbr['metallicRoughnessTexture']={'index':orm}
    return push('materials',m)
mat('01  Graphite fine grain',[.01685,.0177,.02029],1.,1.,grn,grm)
mat('02  Base anodised Al',[.014,.015,.017],.65,.40,grn)
mat('03  Perimeter seal',[.009,.009,.011],0.,.71,grn)
mat('04  Gold contact',[.87,.532,.137],.89,.32)
mat('05  Black insulator',[.006,.006,.007],0.,.48)
mat('06  Socket lining',[.31,.315,.338],.86,.34)
mat('07  Specimen markings',[1.,1.,1.],1.,1.,nrn,nrm,nam)
from artboards import make
make()
pcbart=mat("DJ27 · jade mask | drawn legend",[1.,1.,1.],.095,.46,base=img('DJ27_PCB'))
flexart=mat("DJ27 · amber film | drawn legend",[1.,1.,1.],.17,.42,base=img('DJ27_FPC'))
# Cell marking traced from the legible NCR18650GA identification, omitting serial and non-visible print.
svg="""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1800" viewBox="0 0 1600 1800">
<rect width="1600" height="1800" fill="#a5ce44"/><g fill="#1f2819" font-family="Arial" transform="translate(753,582) rotate(90)">
<text x="6" y="0" font-size="69" font-weight="bold">+ NCR18650GA −</text>
<text x="99" y="48" font-size="40" font-weight="bold">Li-ion　MH12210</text>
<text x="24" y="83" font-size="21">WARNING: BATTERY MAY EXPLODE OR FIRE</text>
<text x="23" y="110" font-size="21">DO NOT DISASSEMBLE OR DISPOSE OF IN FIRE</text>
</g></svg>"""
Path('GA.svg').write_text(svg,encoding='utf-8')
Path('GA.png').write_bytes(resvg_py.svg_to_bytes(svg_path='GA.svg',width=1600,dpi=96))
wrap=mat("NCR18650GA | specimen marking",[1.,1.,1.],.025,.355,base=img("GA"))
cover="""<svg xmlns="http://www.w3.org/2000/svg" width="540" height="700"><rect width="540" height="700" fill="#eeac23"/><path fill="#faf4de" d="M0 0h540v96H0z"/><path fill="#537640" d="M0 96h540v46H0z"/><g transform="translate(330 196) rotate(90)" font-size="116" font-family="Arial" fill="#43311b"><text y="0">KT15</text><text y="137">3800D</text></g></svg>"""
Path("KT15.svg").write_text(cover,encoding='utf-8')
Path("KT15.png").write_bytes(resvg_py.svg_to_bytes(svg_string=cover))
kt=mat("KT15 · drawn print",[1.,1.,1.],.12,.38,base=img("KT15"))
from inspection import Inspect
audit=Inspect()
def mesh_data(s,material,back):
    audit.part(s)
    BRepMesh_IncrementalMesh(s.wrapped,.004 if s.label.startswith('01_') else .006,False,.065 if s.label.startswith('01_') else .085,True)
    groups=defaultdict(list)
    runs=defaultdict(list)
    for face_idx,f in enumerate(s.faces(),1):
        loc=TopLoc_Location()
        pp=BRep_Tool.Triangulation_s(f.wrapped,loc)
        if pp is None:raise ValueError('missing triangulation')
        BRepLib_ToolTriangulatedShape.ComputeNormals_s(f.wrapped,pp)
        xf=loc.Transformation()
        pts=np.array([pp.Node(i).Transformed(xf).Coord()for i in range(1,pp.NbNodes()+1)])
        norm=np.array([pp.Normal(i).Transformed(xf).Coord()for i in range(1,pp.NbNodes()+1)])
        ids=np.array([t.Get()for t in pp.Triangles()])-1
        if f.wrapped.Orientation()==TopAbs_REVERSED:ids=ids[:,[0,2,1]];norm*=-1
        mid=material
        x,y,z=pts.T
        if s.label.startswith('L6_') and np.max(abs(y+7.97))<1e-4:
            mid=kt;uv=np.c_[(x+2.08)/4.27,(15.13-z)/5.52]
        elif s.label.startswith('F01_') and np.max(abs(y+7.8))<1e-4:
            mid=flexart;uv=np.c_[(62.58-z)/44.88,(3.5-x)/7.]
        elif s.label.startswith('R01_') and np.max(abs(y-7.60))<1e-4:
            mid=pcbart;uv=np.c_[(66.44-z)/56.23,(4.15+x)/8.30]
        elif s.label.startswith('CR2_') and np.max(abs(np.hypot(x-10.25,y)-9.12))<.0001:
            mid=wrap;uv=np.c_[.5+np.arctan2(-x+10.25,y)/(2*np.pi),(66.75-z)/65.10]
        elif back and np.max(abs(y-R))<1e-4 and np.ptp(x)>18:
            mid=6
            uv=np.c_[(H-z)/H,(x+C)/(C*2)]
        elif abs(norm[:,2].mean())>.75:uv=np.c_[x,-y]/11
        elif np.ptp(x)<.4*np.ptp(y):uv=np.c_[y,z]/11
        else:uv=np.c_[(x+.67*y),-z]/11
        tri=pts[ids]
        good=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-10
        ntri=int(good.sum())
        audit.face(face_idx,f,ntri)
        runs[mid].append((face_idx,ntri))
        if mid==wrap:
            for sub in np.array_split(ids[good],1):
                pu=uv[sub].copy()
                cross=np.ptp(pu[:,:,0],axis=1)>.5
                pu[cross,:,0]+=(pu[cross,:,0]<.5)
                groups[mid].append((pts[sub].reshape(-1,3),norm[sub].reshape(-1,3),pu.reshape(-1,2),np.arange(sub.size).reshape(-1,3)))
        else:groups[mid].append((pts,norm,uv,ids[good]))
    for m,group in groups.items():
        p,n,uv,f=zip(*group)
        pos=np.concatenate(p); ns=np.concatenate(n); uvs=np.concatenate(uv)
        faces=np.concatenate([k+o for k,o in zip(f,np.cumsum([0]+list(map(len,p))))])
        audit.primitive(runs[m],len(faces))
        yield m,pos,ns,uvs,faces
def tangents(p,n,uv,f):
    # Per-face analytic normals, UV tangent with orientation in w.
    a,b,c=f.T; duv=uv[b]-uv[a];dvv=uv[c]-uv[a]
    e1=p[b]-p[a];e2=p[c]-p[a]
    sig=np.sign(duv[:,0]*dvv[:,1]-duv[:,1]*dvv[:,0])[:,None]
    t1=(e1*dvv[:,1:2]-e2*duv[:,1:2])*sig
    t2=(e2*duv[:,0:1]-e1*dvv[:,0:1])*sig
    def merge(m):
        return np.array([np.bincount(f.ravel(),weights=np.repeat(k,3),minlength=len(p)) for k in m.T]).T
    t=merge(t1)
    t-=n*(t*n).sum(1,keepdims=True)
    small=np.linalg.norm(t,axis=1)<1e-11
    k=n[small]
    t[small]=np.cross(k,np.eye(3)[np.argmin(abs(k),axis=1)])
    t=t/np.linalg.norm(t,axis=1,keepdims=True)
    w=np.where(np.sum(np.cross(n,t)*merge(t2),axis=1)<0,-1,1)
    return np.c_[t,w]
scene=import_step('A3.step')
import csv
rows=list(csv.reader(open('parts.csv',encoding='utf-8-sig')))[1:]
ids=[0,0,1,2]
mi={}
for row in rows[4:]:
    k=row[3];h=row[4][1:]
    if k in ['gold','seat','ring','pin']:
        ids.append(dict(gold=3,seat=4,ring=5,pin=3)[k])
        continue
    matkey='link' if k=='nickel' and row[1][0]=='H' else k
    if matkey not in mi:
        metal=k in ['nickel','link','can','gold','tin']
        gloss=k in ['pcb','wrap','gold','signal']
        if matkey=='link':h='B8BDC2'
        color=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]
        mi[matkey]=mat('Material - '+matkey,color,.76 if metal else .22 if k=='blue' else .04,.28 if k=='blue' else .40 if gloss else .39 if metal else .57)
    ids.append(mi[matkey])
mats=iter(ids)
nr=0
for g in scene.children:
    nodes=[]
    doc['nodes'][0]['children'].append(push('nodes',dict(name=g.label,children=nodes)))
    for s in g.children:
        mid=next(mats)
        assert s.label.split('_')[0]==rows[nr][2].split()[0], (s.label,rows[nr][2])
        prim=[]
        for m,p,n,uv,f in mesh_data(s,mid,s.label.startswith('02')):
            # mapping from right handed Z-up mm to Y-up metres
            conv=lambda a:a[:,[0,2,1]]*np.array([1,1,-1])
            attrs=dict(POSITION=attr(conv(p)/1000),NORMAL=attr(conv(n)))
            if m in (flexart,pcbart,wrap,kt):attrs["TEXCOORD_0"]=attr(uv)
            if m in (0,1,2,6):
                attrs['TEXCOORD_0']=attr(uv)
                attrs['TANGENT']=attr(tangents(conv(p),conv(n),uv,f))
            prim.append(dict(attributes=attrs,indices=attr(f.ravel(),True),material=m))
            print(nr,s.label,m,len(f),flush=True)
        mesh=push('meshes',dict(name=s.label,primitives=prim))
        nodes.append(push('nodes',dict(name=s.label,mesh=mesh)))
        nr+=1
buf+=b'\0'*(-len(buf)%4)
doc['buffers']=[{'byteLength':len(buf)}]
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
Path('A3_PBR.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(buf)+len(js)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
audit.save()

