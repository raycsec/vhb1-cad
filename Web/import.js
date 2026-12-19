import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {STLLoader} from 'three/addons/loaders/STLLoader.js';
import {OBJLoader} from 'three/addons/loaders/OBJLoader.js';
export async function asset(name,progress){
 const embedded=document.getElementById(name);
 if(embedded)return Uint8Array.from(atob(embedded.textContent),c=>c.charCodeAt(0)).buffer;
 let r=await fetch(name+'?v=3.3-flat03-round04');
 if(!r.ok)throw Error(name+' '+r.status);
 if(!progress)return r.arrayBuffer();
 const reader=r.body.getReader(),chunks=[],n=Number(r.headers.get('content-length'))||18000000;let loaded=0;
 while(true){let {value,done}=await reader.read();if(done)break;chunks.push(value);loaded+=value.length;progress(Math.min(1,loaded/n))}
 return new Blob(chunks).arrayBuffer()
}
export async function unpack(name,progress){
 return new Response(new Blob([await asset(name,progress)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
function worker(){
 self.onmessage=async({data})=>{
  try{
   const oc=await occtimportjs({wasmBinary:data.wasm});
   const res=oc.ReadStepFile(new Uint8Array(data.buffer),{linearUnit:'millimeter',linearDeflectionType:'absolute_value',linearDeflection:.04,angularDeflection:.25});
   if(!res.success)throw Error('STEP');
   let names={};function walk(n,p=''){let name=n.name||p;for(let i of n.meshes||[])names[i]=name;for(const c of n.children||[])walk(c,name)}walk(res.root);
   const transfer=[],arr=res.meshes.map((m,i)=>{
    const pos=new Float32Array(m.attributes.position.array),index=new Uint32Array(m.index.array),normal=m.attributes.normal?new Float32Array(m.attributes.normal.array):null;
    transfer.push(pos.buffer,index.buffer);if(normal)transfer.push(normal.buffer);
    return {pos,index,normal,color:m.color,name:m.name||names[i]}
   });postMessage({arr},transfer)
  }catch(e){postMessage({error:String(e)})}
 }
}
async function step(buffer){
 const [wasm,src]=await Promise.all([unpack('kernel.bin'),asset('step.js')]);
 const url=URL.createObjectURL(new Blob([src,'\n;(',worker.toString(),')()'],{type:'text/javascript'}));
 let w=new Worker(url);
 try{return await new Promise((ok,bad)=>{w.onmessage=({data:d})=>d.error?bad(Error(d.error)):ok(d.arr);w.onerror=e=>bad(Error(e.message));w.postMessage({wasm,buffer},[wasm,buffer])})}
 finally{w.terminate();URL.revokeObjectURL(url)}
}
export async function parseFile(file){
 const ext=file.name.toLowerCase().split('.').pop(),buf=await file.arrayBuffer(),root=new T.Group(),manager=new T.LoadingManager();
 manager.setURLModifier(url=>{if(!/^(blob:|data:)/i.test(url))throw Error('需要内嵌资源');return url});
 const mat=c=>new T.MeshStandardMaterial({color:c?new T.Color().setRGB(c[0],c[1],c[2],T.SRGBColorSpace):0x97abb7,metalness:.24,roughness:.56,side:T.DoubleSide});
 if(ext==='glb'){
  const model=(await new GLTFLoader(manager).parseAsync(buf,'')).scene;
  root.add(model);root.scale.setScalar(1000)
 }else if(ext==='step'||ext==='stp'){
  for(const row of await step(buf)){
   let g=new T.BufferGeometry();g.setIndex(new T.BufferAttribute(row.index,1));g.setAttribute('position',new T.BufferAttribute(row.pos,3));
   if(row.normal)g.setAttribute('normal',new T.BufferAttribute(row.normal,3));else g.computeVertexNormals();
   let m=new T.Mesh(g,mat(row.color));m.name=row.name;root.add(m)
  }root.rotation.x=-Math.PI/2
 }else if(ext==='obj')root.add(new OBJLoader(manager).parse(new TextDecoder().decode(buf)));
 else if(ext==='stl'){let g=new STLLoader(manager).parse(buf);if(!g.getAttribute('normal'))g.computeVertexNormals();root.add(new T.Mesh(g,mat()));root.rotation.x=-Math.PI/2}
 else throw Error('unsupported');
 root.updateMatrixWorld(true);
 let map=new Map(),bbox=new T.Box3();
 root.traverse(m=>{
  if(!m.isMesh||!m.geometry.getAttribute('position')?.count)return;
  let key=m.parent?.isGroup&&m.parent!==root&&m.parent.name&&m.parent.children.every(c=>c.isMesh)&&ext==='glb'?m.parent:m;
  if(!map.has(key))map.set(key,new T.Group());
  const obj=new T.Mesh(m.geometry,m.material);obj.matrix.copy(m.matrixWorld);obj.matrixAutoUpdate=false;map.get(key).add(obj)
 });
 const meshes=[...map].map(([key,group],i)=>{let box=new T.Box3().setFromObject(group);bbox.union(box);return {group,name:key.name||'实体 '+(i+1),box}});
 let span=bbox.getSize(new T.Vector3()).length();
 if(!meshes.length||!Number.isFinite(span)||!span)throw Error('no meshes');
 return {meshes,bbox,scale:85/span}
}
