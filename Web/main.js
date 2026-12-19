import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {Box,Boxes,Layers,Eye,EyeOff,ChevronDown,ChevronRight,Search,PanelLeft,Focus,MoveDiagonal,Plus,Minus,Maximize,House,Play,Pause,Grid2x2,Tags,ScanLine,ScanEye,FileUp,Download,ArrowRight,ArrowLeft,X,Camera,Image,Github,Mouse,CircuitBoard,Cpu,BatteryMedium,Cylinder,Component,Stamp,Scan,Orbit,UnfoldHorizontal,Crosshair} from 'lucide';
import {asset,unpack,parseFile} from './import.js';
import meta from './meta.json';
const $=id=>document.getElementById(id),qs=q=>document.querySelector(q),each=(q,f)=>document.querySelectorAll(q).forEach(f);
const icons={box:Box,group:Boxes,explode:Layers,eye:Eye,off:EyeOff,more:ChevronDown,right:ChevronRight,search:Search,panel:PanelLeft,fit:Scan,plus:Plus,minus:Minus,full:Maximize,home:House,play:Play,pause:Pause,grid:Grid2x2,tag:Tags,ghost:ScanEye,load:FileUp,down:Download,go:ArrowRight,back:ArrowLeft,x:X,camera:Camera,image:Image,github:Github,mouse:Mouse,pcb:CircuitBoard,fpc:Cpu,cell:Cylinder,holder:Component,stamp:Stamp,weld:Crosshair,link:UnfoldHorizontal};
const icon=k=>'<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none">'+icons[k].map(([tag,a])=>'<'+tag+' '+Object.entries(a).map(([k,v])=>k+'="'+v+'"').join(' ')+'/>').join('')+'</svg>';
each('[data-i]',x=>x.outerHTML=icon(x.dataset.i));
each('button[title]',x=>x.setAttribute('aria-label',x.title));
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const V=(...v)=>new T.Vector3(...v),pi=Math.PI,clamp=T.MathUtils.clamp,stage=$('stage'),small=()=>innerWidth<=820,portrait=()=>stage.clientHeight>stage.clientWidth*1.22;
let timeout;function tell(s){clearTimeout(timeout);$('toast').textContent=s;$('toast').hidden=false;timeout=setTimeout(()=>$('toast').hidden=true,3500)}
function loading(text,p=0){$('loading').hidden=!text;$('message').textContent=text||'';qs('.track div').style.width=p+'%'}
function popup(state){document.body.classList.toggle('opened',state&&small());document.body.classList.toggle('closed',!state&&!small())}
$('expand').onclick=()=>popup(true);$('mask').onclick=$('close').onclick=()=>popup(false);
matchMedia('(max-width: 820px)').onchange=()=>{document.body.className=''};
const dl=[['STEP','装配实体','A3.step'],['STEP','主要刻字','A3_marked.step'],['FCStd','FreeCAD 特征','A3.FCStd'],['GLB','材质模型','A3_PBR.glb'],['HTML','离线浏览器','A3_view.html'],['SVG','图 07 铭牌','Source/Label_07.svg']];
$('downloads').innerHTML=dl.map(([type,name,path])=>'<a href="'+(location.protocol==='file:'?'./':'https://raw.githubusercontent.com/raycsec/vhb1-cad/main/')+path+'" download="'+path.split('/').at(-1)+'" target="_blank" rel="noopener">'+name+'<small>'+type+' ↗</small></a>').join('');
document.addEventListener('click',e=>{if(!e.target.closest('summary'))$('dl').open=false});
$('downloads').addEventListener('click',async e=>{
 const link=e.target.closest('a');if(!link||location.protocol==='file:')return;
 e.preventDefault();tell('正在准备 '+link.download);
 try{
  const r=await fetch(link.href);if(!r.ok)throw Error(r.status);
  const url=URL.createObjectURL(await r.blob()),a=document.createElement('a');a.href=url;a.download=link.download;a.click();
  setTimeout(()=>URL.revokeObjectURL(url),60000)
 }catch{tell('暂时无法下载，请从 GitHub 仓库获取 '+link.download)}
});
$('compareActual').href=$('battery.bin')?'A3_real.html':'audit.html';
$('compareActual').title=$('battery.bin')?'按照片叠加核对':'查看实物照片对照数据';
const artNames=['Li-ion','R39121','四向回收','PSE','PCT','KC','CE','BIS','WEEE','UR','UKCA'];
function chooseArt(i){
 each('#list button',(b,j)=>b.classList.toggle('active',i===j));
 $('toLabel').firstChild.textContent=i===9?'定位 FPC 丝印':'定位三维铭牌';qs('#art strong').textContent=i===9?'软板丝印　/　图 12':i===10?'背壳铭牌　/　产品图':'背壳铭牌　/　图 07';let [name,svg]=meta.art[i];let [,how,note,url,author]=meta.sources[i];
 $('method').textContent=how+'。'+note;$('ref').href=url;$('ref').textContent=author+' ↗';$('symbol').innerHTML=svg;$('symbolName').textContent=artNames[i];$('saveart').href='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);$('saveart').download=name+'.svg'
}
meta.art.forEach(([,svg],i)=>{let b=document.createElement('button');b.dataset.index=i;b.innerHTML=svg+artNames[i];b.onclick=()=>chooseArt(i);$('list').append(b)});
chooseArt(0);$('atlas').onclick=()=>$('art').showModal();$('quit').onclick=()=>$('art').close();
$('art').onclick=e=>{const b=$('art').getBoundingClientRect();if(e.clientX<b.left||e.clientY<b.top||e.clientX>b.right||e.clientY>b.bottom)$('art').close()};
const groups=[['外壳组件','box','#516578'],['左电芯','cell','#68922d'],['右电芯','cell','#68922d'],['FPC 与触点','fpc','#a16b2f'],['主板与插座','pcb','#08766e'],['连续支架','holder','#556577'],['镍片组件','link','#77828e']];
const names={'01':'前壳 · 导向槽','02':'后壳 · 插孔','03':'等厚铝片 · 无凸台','04':'圆截面密封圈',P1:'圆触点 1 · 直焊铜块',P2:'圆触点 2 · 直焊铜块',P3:'长圆触点 1 · 直焊铜块',P4:'长圆触点 2 · 直焊铜块',F01:'折返软板 FPC',F02:'FR4 补强板',F05:'定位圆点',J1:'插座绝缘体',J2:'插孔内衬',J3:'插座中心针',R01:'主板 PCB · U 形槽',R04:'定位点 1',R05:'定位点 2',R08:'金属罩与弹舌',R09:'插座焊脚 1',R10:'插座焊脚 2',T01:'主板遮挡区包络',T02:'内侧可见器件组',W01:'连续支架与四压头',L1:'开槽跨接片与 B1',L2:'正极圆头引片',L3:'负极错台引片',L4:'软板正极连接片',L5:'正极搭接段',L6:'KT15 包覆段'};
function partName(id){
 if(names[id])return names[id];let n=+id.slice(1);
 if(id[0]==='C')return ['电芯钢壳','热缩套膜','底部圆片','端子垫圈','冲压端子','卷边','环形绝缘片','套膜折边'][id[2]-1];
 return ({F:n<22?'矩阵焊盘 '+(n-9):'正极过孔 '+(n-21),D:'排线焊点 '+n,M:'器件包络 '+n,V:'镀层过孔 '+n})[id[0]]||id
}
const presets=[
 ['爆炸总览',null,[.15,.29,1]],['触点与导槽',null,[.38,.26,1]],['图 07 铭牌',null,[0,0,-1]],['产品图铭牌',null,[0,0,-1]],['裸电池组','EFJKWH',[.4,.25,1]],['连续支架','W',[.95,.38,1]],['板件与支架','JKW',[1,.32,.6]],['FPC 与补强','J',[-.8,.38,-.5]],['镍片与焊印','H',[.38,.6,-1]],['充电插孔端','EFJKWH',[0,1,-.03]],['铝片端镍片','EFJKWH',[0,-1,.03]],['两半壳内侧','A',[.08,.25,1]],['去除顶片','A',[-.02,-1,.23]],['主板正面','K',[.06,.1,-1]],['支架与电芯','WEF',[.56,-.68,1]],['排线与主板焊区','JK',[.61,.29,-1],[0,35,-7,20,16]],['主板压头','JKWH',[.27,.36,-1],[-1,52,-7.6,12,10]],['软板压头','JKWH',[-.48,.4,1],[-.74,42.8,7.8,9,8]],['插座外罩','K',[.45,.42,-1],[0,61.75,-7.6,14,14]],['FPC 丝印','JW',[0,0,1],[0,36.9,7.8,19,8.5]],['主板丝印','K',[0,0,-1],[0,40,-7.7,50,11]],['正面','',[0,0,1]],['背面','',[0,0,-1]],['左侧','',[-1,0,0]],['右侧','',[1,0,0]],['插孔端面','',[0,1,.001]],['贴片端面','',[0,-1,.001]],['沉板插座背面','K',[.55,.62,1],[0,62,-7.3,13,15]],['PCB 通槽','K',[.34,.41,1],[0,61.8,-7.3,12,15]],
 ['四孔台斜面','A',[.40,-.39,-1],[.5,58.8,7.8,17,21]],['插座限位筋','A',[.48,-.39,1],[0,60.1,-8.6,16,17]],
 ['二维码与编号','A',[0,0,-1],[6.15,6.26,-10.25,11,9]],
 ['四块直焊铜触点','J',[1.34,.34,1],[.25,55.16,8.12,12,17]]];
let renderer,cam,orbit,scene,builtin,parts=[],groupDefs=groups,materialPairs=[],welds=[],selection=null,original=true,split=1,mode=1,pose=0,animation,frameId,scale=1,readied=false;
let expanded=new Set([0]),showLabels=true,transparent=false,showWeld=false,roll=false,altLabel=true,dragging=false;
const width=()=>stage.clientWidth,height=()=>stage.clientHeight;
const visible=()=>parts.filter(a=>a.node.visible),inSelection=a=>selection===a.i||selection==='g'+a.t;
const getMembers=k=>k==null?[]:parts.filter(p=>String(k).startsWith('g')?p.t===+k.slice(1):p.i===+k);
function objectPart(i,t,obj,opts){
 let node=new T.Group(),p=new T.Group();node.add(p);p.add(obj);
 obj.traverse(o=>{if(!o.isMesh)return;o.userData.ix=i;if(o.material.map)o.material.map.anisotropy=4});
 return {i,t,node,p,...opts}
}
async function loadModel(){
 loading('正在加载 VHB1 装配模型',5);
 let [buf,img]=await Promise.all([unpack('battery.bin',t=>loading('正在加载 VHB1 装配模型',8+t*70)),asset('plate07.png')]);
 loading('正在装配 '+meta.rows.length+' 个实体',85);
 const url=URL.createObjectURL(new Blob([img],{type:'image/png'})),[file,plate]=await Promise.all([new GLTFLoader().parseAsync(buf,''),new T.TextureLoader().loadAsync(url)]);
 URL.revokeObjectURL(url);
 plate.flipY=false;plate.colorSpace=T.SRGBColorSpace;plate.anisotropy=4;
 let list=[];
 file.scene.children[0].children.forEach((group,t)=>{
  for(const child of [...group.children]){
   const i=list.length,row=meta.rows[i],id=row[2].split(' ')[0],key=row[1][0];
   let box=new T.Box3(V(+row[5],+row[7],-row[9]),V(+row[8],+row[10],-row[6]));
   let a=objectPart(i,t,child,{box,id,key,row,name:partName(id),color:row[4],dims:[5,6,7].map(j=>row[j+3]-row[j])});
   a.p.scale.setScalar(1000);indexPart(a);
   a.p.traverse(o=>{if(!o.isMesh)return;
    if(i===1&&o.material.map){const old=o.material,m=old.clone();m.map=plate;m.normalMap=m.roughnessMap=m.metalnessMap=null;m.roughness=.52;m.metalness=.02;materialPairs.push([o,m,old])}
    if(key==='H'&&row[3]==='link'){o.material=o.material.clone();o.material.color.set('#a7b1ba');o.material.metalness=.51;o.material.roughness=.46}
   });list.push(a)
  }
 });
 if(list.length!==meta.rows.length||!materialPairs.length)throw Error('装配清单不匹配');
 const markGeo=new T.RingGeometry(.36,.49,36);
 for(const row of meta.welds){
  let tag=row[0].split('-')[0],id=({A:'L1',B1:'L1',C:row[0].startsWith('C-L')?'L2':'L3',BP:'L4',BN:'L3',LP:'L2'})[tag];
  const a=list.find(a=>a.id===id),m=new T.Mesh(markGeo,new T.MeshBasicMaterial({color:0xf55826,side:T.DoubleSide,toneMapped:false}));
  const n=row[4]==='z'?V(0,+row[5],0):V(0,0,-row[5]);m.position.set(+row[1],+row[3],-row[2]).addScaledVector(n,.023);m.quaternion.setFromUnitVectors(V(0,0,1),n);
  m.userData.ix=a.i;m.userData.mark=true;a.node.add(m);welds.push(m)
 }
 return list
}
function layout(){
 const s=split,shown=visible(),tall=portrait(),columns=Math.max(1,Math.ceil(Math.sqrt(shown.length*width()/height()))),rows=Math.ceil(shown.length/columns);
 shown.forEach((a,j)=>{
  let {i,key:k,node,p,box}=a;node.position.set(0,0,0);node.rotation.set(0,0,0);node.scale.setScalar(1);p.position.set(0,0,0);
  if(mode===2){
   const factor=26/Math.max(...box.getSize(V()).toArray());p.position.copy(box.getCenter(V()).negate());
   node.scale.setScalar(factor);node.position.set(((j%columns)-(columns-1)/2)*34,((rows-1)/2-Math.floor(j/columns))*35,0);
   node.rotation.set(.14,k==='K'?pi+.3:.3,0);
  }else if(!original){
   let dir=box.getCenter(V());
   if(dir.length()<.001)dir.set(Math.cos(j*2.4),Math.sin(j*2.4),.25);
   node.position.copy(dir.normalize().multiplyScalar(40*s))
  }else if(pose===11){
   node.rotation.y=i===0?pi-.22:.25;node.position.x=i===0?-24:24
  }else if(pose===14){
   node.position.x=k==='E'?-9:k==='F'?9:0
  }else if(s>0){
   if(i===0){node.position.set(-85*s,0,15*s);node.rotation.y=-.39*s}
   if(i===1){node.position.set(85*s,0,-15*s);node.rotation.y=-.55*s}
   if(i===2||i===3){node.position.y=(i===2?-31:-20)*s;node.rotation.x=.22*s}
   if(k==='K'){node.position.set(48*s,0,-9*s);p.position.z=7.6*s;node.rotation.y=(pi+.32)*s}
   if(k==='J'){node.position.set(-48*s,0,9*s);p.position.z=-7.7*s;node.rotation.y=.45*s}
   if(k==='E'||k==='F')node.position.x=(k==='E'?-9:9)*s;
   if(k==='H'){node.position.y=(a.id==='L1'?10:-6)*s;node.position.z=6*s}
   if(tall){const q=new T.Quaternion().setFromAxisAngle(V(0,0,1),-pi*.5*s);node.position.applyQuaternion(q);node.quaternion.premultiply(q)}
  }
  node.updateMatrixWorld(true)
 });
}
function useOrbit(up){
 orbit?.dispose();cam.up.copy(up);orbit=new OrbitControls(cam,renderer.domElement);orbit.minZoom=.08;orbit.maxZoom=250;orbit.addEventListener('change',draw)
}
let span=100;
function adjust(){
 let w=width(),h=height();if(!w||!h)return;
 const dx=span*w/h/2;cam.left=-dx;cam.right=dx;cam.top=span/2;cam.bottom=-span/2;cam.updateProjectionMatrix();draw()
}
function frame(dir=null,list=visible(),focus=null){
 if(!list.length){draw();return}
 let d=dir?V(...dir).normalize():cam.position.clone().sub(orbit.target).normalize();
 let up=roll?(d.z>0?V(1,0,0):V(-1,0,0)):V(0,1,0);
 if(Math.abs(up.dot(d))>.9999999)d.z+=.002;
 if(!up.equals(cam.up))useOrbit(up);
 let right=V().crossVectors(up,d).normalize(),vert=V().crossVectors(d,right).normalize(),b=new T.Box3();
 list.forEach(({node,p,box})=>{
   for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){
    const v=V(x,y,z).add(p.position).applyMatrix4(node.matrixWorld);b.expandByPoint(V(v.dot(right),v.dot(vert),v.dot(d)))
   }
 });
 let size=b.getSize(V()),c=b.getCenter(V()),center=right.multiplyScalar(c.x).addScaledVector(vert,c.y).addScaledVector(d,c.z);
 if(focus){center.set(...focus.slice(0,3));size.set(focus[3],focus[4],1)}
 const h=height(),w=width(),gap=mode===1&&showLabels&&original&&split>.25?39:0;
 let top=(h<580?52:79)+gap,bottom=(h<580?68:118)+(selection!==null?36:0)+gap*.38;
 if(top+bottom>h*.63){top=h*.25;bottom=h*.32}
 let pad=w>700?120:66;
 span=Math.max(size.x*h/Math.max(60,w-pad),size.y*h/Math.max(60,h-top-bottom),.05)*(mode===2?1.01:1.06);
 center.addScaledVector(vert,-(bottom-top)*span/(2*h));
 if(w<600)center.addScaledVector(cam.position.clone().setFromMatrixColumn(cam.matrixWorld,0),span*10/h);
 cam.position.copy(center).addScaledVector(d,450);orbit.target.copy(center);cam.zoom=1;orbit.update();adjust()
}
const inspection=new T.DirectionalLight(0xfffaf1,4);
const creaseLines=[];
function shellEdges(){
 if(!builtin||creaseLines.length)return;
 const meshes=[];
 for(const a of builtin.slice(0,2))a.p.traverse(o=>{if(o.isMesh)meshes.push(o)});
 for(const o of meshes){
   const edge=new T.LineSegments(new T.EdgesGeometry(o.geometry,26),new T.LineBasicMaterial({color:0x101a23,opacity:.52,transparent:true,depthWrite:false}));
   edge.raycast=()=>{};o.add(edge);creaseLines.push(edge);
 }
}
function lighting(){
 const close=pose===29||pose===30;
 inspection.visible=close;
 if(close)shellEdges();
 for(const edge of creaseLines)edge.visible=close;
 if(close)inspection.position.set(...(pose===29?[.41,-1,-.55]:[1,-.85,.4]));
 renderer.toneMappingExposure=close?1.6:(pose===11?1.38:.98)
}
function draw(){if(!frameId)frameId=requestAnimationFrame(()=>{frameId=0;lighting();if(probing){scene.updateMatrixWorld();cam.updateMatrixWorld();drawPicks()}renderer.render(scene,cam);callouts()})}
let highlights=[];
function restore(){for(const [o,m] of highlights){for(const temp of [].concat(o.material))temp.dispose();o.material=m}highlights=[]}
function decorate(){
 restore();for(const [obj,alt,base]of materialPairs)obj.material=altLabel?alt:base;
 for(const a of parts){
  let lit=inSelection(a)&&!(original&&visible().length===1),ghost=transparent&&a.key==='A';
  if(!lit&&!ghost)continue;
  a.node.traverse(o=>{
   if(!o.isMesh||o.userData.mark)return;
   highlights.push([o,o.material]);
   const make=m=>{let t=m.clone();if(lit){if(t.emissive)t.emissive.setHex(0x08776c);else t.color?.setHex(0x0b9488)}
   if(ghost){t.transparent=true;t.opacity=lit?.49:.16;t.depthWrite=false}return t};
   o.material=Array.isArray(o.material)?o.material.map(make):make(o.material)
  })
 }
 welds.forEach(o=>o.visible=showWeld);draw()
}
function callouts(){
 let svg=$('leaders'),tags=$('tags');
 let show=!dragging&&original&&showLabels&&mode===1&&split>.36&&cam.zoom<1.65&&selection===null&&height()>430;
 svg.hidden=!show;svg.style.display=show?'':'none';tags.hidden=!show;
 if(!show)return;
 const boxes=[],paths=[],texts=[],w=width(),h=height();
 function pin(key,name,x,y,z,side,offset=0){
  let a=parts.find(k=>k.id===key);if(!a.node.visible)return;if(portrait()&&['W01','L1','04','CL2','CR2'].includes(key))return;
  let v=V(x,y,z).add(a.p.position).applyMatrix4(a.node.matrixWorld).project(cam),u=(1+v.x)*w/2,l=(1-v.y)*h/2;
  let tall=portrait(),n=small()?10:12,half=(name.length*n+18)/2;
  let tx=tall?w/2+(['F01','R01'].includes(key)?-1:1)*Math.min(w*.328,255):u+offset,ty=tall?l+offset*.35:l+side*clamp(h*.092,40,90);
  tx=clamp(tx,half+8,w-half-9);ty=clamp(ty,91,h-134);
  if(u<5||u>w-5||l<5||l>h-5||tx>w-half-53&&Math.abs(ty-h*.48)<146)return;
  for(const b of boxes)if(Math.abs(tx-b.x)<half+b.half+5&&Math.abs(ty-b.y)<31)return;
  boxes.push({x:tx,y:ty,half});if(tall&&key==='03')return;let d=tall?'V'+ty+' H'+tx:'V'+(ty+side*-22)+' L'+tx+' '+ty;
  paths.push('<path d="M'+u+' '+l+d+'" fill="none" stroke="#809198" stroke-width=".95"/><circle cx="'+u+'" cy="'+l+'" r="3.1" stroke="white" stroke-width="1.15" fill="#0a8479"/>');
  texts.push('<button data-pin="'+a.i+'" style="left:'+tx+'px;top:'+ty+'px">'+name+'</button>')
 }
 pin('01','前壳',0,64,9,-1,-10);pin('02','后壳',0,65,-6,-1,9);
 pin('F01','FPC',0,57,7.6,-1,-12);pin('R01','主板',0,59,-7.5,-1,12);
 pin('L1','跨接镍片',0,66,0,-1,0);pin('W01','支架',0,11,6,1,50);
 pin('CL2','左电芯',-10,6,7,1,-48);pin('CR2','右电芯',10,6,7,1,48);
 pin('03','等厚铝片',-9,.3,3,1,-72);pin('04','密封圈',19,1.5,2,1,56);
 let s=texts.join('');if(s!==tags.innerHTML)tags.innerHTML=s;svg.innerHTML=paths.join('')
}
$('tags').onclick=e=>{if(e.target.dataset.pin)select(+e.target.dataset.pin,true)};
function tree(){
 const q=$('search').value.trim().toLowerCase();let out='';
 groupDefs.forEach(([name,ic,col],t)=>{
  let key='g'+t,items=getMembers(key),matches=items.filter(a=>(name+' '+a.name+' '+a.id+' '+(a.row?.[2]||'')).toLowerCase().includes(q));
  if(!matches.length)return;
  let on=items.filter(a=>a.node.visible).length===items.length,open=q||expanded.has(t);
  function toggle(id,on){return '<button class="switch" data-vis="'+id+'" title="'+(on?'隐藏':'显示')+'" aria-label="'+(on?'隐藏':'显示')+' '+id+'">'+icon(on?'eye':'off')+'</button>'}
  out+='<div class="item '+(selection===key?'chosen ':'')+(items.some(a=>a.node.visible)?'':'off')+'"><button data-open="'+t+'" aria-label="展开或折叠'+escape(name)+'" aria-expanded="'+Boolean(open)+'">'+icon(open?'more':'right')+'</button><button class="name" data-pick="'+key+'" style="--ic:'+col+'">'+icon(ic)+'<span>'+escape(name)+'</span><small>'+matches.length+'</small></button>'+toggle(key,on)+'</div>';
  if(open)for(let a of matches)out+='<div class="item sub '+(selection===a.i?'chosen ':'')+(a.node.visible?'':'off')+'"><button class="name" title="'+escape(a.id+' '+a.name)+'" data-pick="'+a.i+'"><b style="background:'+a.color+'"></b><em>'+escape(a.id)+'</em><span>'+escape(a.name)+'</span></button>'+toggle(a.i,a.node.visible)+'</div>'
 });
 $('tree').innerHTML=out||'<p class="empty">没有匹配的零件</p>';$('total').textContent=parts.length;
 $('count').textContent=(mode===2?'各件独立缩放　·　':'')+visible().length+' / '+parts.length+' 可见　 ·　mm';
 info()
}
function info(){
 const el=$('details'),m=getMembers(selection),item=typeof selection==='number'?m[0]:null;
 $('context').hidden=!m.length;
 if(!m.length){
  el.innerHTML=original?'<div class="meta">HASSELBLAD　/　X SERIES</div><h2>VHB1 · 3400 mAh</h2><b>42.30 × 21.80 × 68.40 mm</b><p>依据实物影像复原。部分内部尺寸为估计值。</p><span class="chip">7 组装配</span><span class="chip">A3.3</span>':'<div class="meta">LOCAL MODEL</div><h2>'+escape($('filename').textContent)+'</h2><p>文件仅在本地读取。STL 和 OBJ 按毫米解释，GLB 按米转换。爆炸方向由零件中心估算。</p>';return
 }
 let name=item?item.name:groupDefs[m[0].t][0],box=new T.Box3();m.forEach(a=>box.union(a.box));
 let dims=item?item.dims:box.getSize(V()).toArray().map(n=>n/scale);
 if(!item&&original)dims=[dims[0],dims[2],dims[1]];
 let data=item?.row;
 qs('#context span').textContent=name;
 $('solo').textContent=parts.every(a=>a.node.visible===inSelection(a))?'全显':'单独看';
 el.innerHTML='<div class="meta">'+(item?escape(item.id)+'　/　'+escape(groupDefs[item.t][0]):m.length+' PARTS')+'</div><h2>'+escape(name)+'</h2><b>'+dims.map(n=>+n.toFixed(3)).join(' × ')+' mm</b><p>'+escape(data?.[12]||'尺寸取自装配坐标下的零件外接框。')+'</p>'+(data?'<span class="chip">'+(+data[11]).toFixed(3)+' mm³</span>':'')
}
function select(id,fromCanvas=false){
 selection=id;if(id!==null){let m=getMembers(id);if(!m.some(a=>a.node.visible)){m.forEach(a=>a.node.visible=true);layout();frame()}
 if(typeof id==='number'&&fromCanvas){expanded.add(m[0].t);$('search').value=''}}
 decorate();tree();
 if(fromCanvas)qs('#tree .chosen')?.scrollIntoView({block:'nearest'});
 if(small()&&id!==null&&!fromCanvas)popup(false)
}
function stop(){cancelAnimationFrame(animation);animation=0;$('play').innerHTML=icon('play')}
function visibility(id,action){
 stop();let m=getMembers(id),on=m.every(a=>a.node.visible);
 if(action==='all'){parts.forEach(a=>a.node.visible=true);if(pose>1){pose=-2;controls()}}
 if(action==='solo')parts.forEach(a=>a.node.visible=inSelection(a));
 if(action==='hide'||action==='toggle')m.forEach(a=>a.node.visible=action!=='hide'&&!on);
 if(!visible().length){tell('全部已隐藏，点“全显”恢复模型')}
 if(action==='all'||!getMembers(selection).some(a=>a.node.visible))selection=null;
 layout();decorate();tree();if(action!=='toggle'||mode===2||cam.zoom>1.8)frame()
}
$('tree').onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 let {vis,open,pick}=b.dataset;
 if(open!=null){let t=+open;expanded.has(t)?expanded.delete(t):expanded.add(t);tree()}
 if(vis!=null)visibility(vis,'toggle');
 if(pick!=null){const id=pick.startsWith('g')?pick:+pick;if(id===selection){focusPart();if(small())popup(false)}else select(id)}
};
$('search').oninput=tree;
$('all').onclick=()=>{if(!parts.length)return;$('search').value='';visibility(null,'all');if(small())popup(false)};
$('clear').onclick=()=>select(null);$('hide').onclick=()=>visibility(selection,'hide');
$('solo').onclick=()=>{visibility(selection,$('solo').textContent==='全显'?'all':'solo')};
function focusPart(){stop();frame(null,getMembers(selection).filter(a=>a.node.visible))}
$('focus').onclick=focusPart;
function controls(){
 each('nav button',b=>b.classList.toggle('active',mode===+b.dataset.view));
 for(let [id,v] of [['label',showLabels],['ghost',transparent],['weld',showWeld]]){
  $(id).disabled=!original;$(id).classList.toggle('active',v&&original);$(id).setAttribute('aria-pressed',String(v&&original))
 }
 const val=Math.round(split*100);$('range').value=val;$('percent').textContent=val+'%';$('range').style.setProperty('--pc',val+'%');
 $('views').value=String(pose);$('selname').textContent=pose>0?(!original&&pose===1?'装配视图':presets[pose][0]):'预设视角'
}
function choose(m){
 if(!parts.length)return;stop();selection=null;pose=m;mode=m===0?1:m===-1?2:0;split=m===0?1:0;roll=[2,3,19,20,31].includes(m);
 let [title,keys,dir,area]=presets[m]||['',null,[0,0,1]];
 altLabel=m!==3;showWeld=m===8;transparent=false;
 $('sample').hidden=![2,31].includes(m);
 for(const a of parts)a.node.visible=!original||((!keys||keys.includes(a.key))&&(m!==11||a.i<2)&&(m!==12||a.i!==2)&&(m!==28||a.id==='R01')&&(m!==29||a.i===0)&&(![30,31].includes(m)||a.i===1));
 controls();layout();decorate();tree();frame(dir,visible(),area)
}
function options(){
 $('views').innerHTML=presets.map(([title],i)=>(!original&&i>1&&(i<21||i>26))?'':'<option value="'+i+'">'+(!original&&i===1?'装配视图':title)+'</option>').join('');
 $('local').hidden=original;$('search').value='';expanded=new Set([0])
}
$('views').onchange=e=>choose(+e.target.value);
each('nav button',b=>b.onclick=()=>choose([1,0,-1][+b.dataset.view]));
$('home').onclick=()=>{showLabels=true;choose(original?0:1)};
$('fit').onclick=()=>frame();
for(const [k,z] of [['plus',1.27],['minus',1/1.27]])$(k).onclick=()=>{cam.zoom=clamp(cam.zoom*z,.08,250);adjust()};
$('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{tell('此浏览器不支持全屏显示')}};
$('image').onclick=()=>{renderer.render(scene,cam);const a=document.createElement('a');a.href=renderer.domElement.toDataURL('image/png');a.download=original?'VHB1-3D.png':'model.png';a.click()};
$('label').onclick=()=>{showLabels=!showLabels;controls();draw()};
$('ghost').onclick=()=>{transparent=!transparent;controls();decorate()};
$('weld').onclick=()=>{showWeld=!showWeld;controls();decorate();if(showWeld&&!parts.some(a=>a.key==='H'&&a.node.visible))tell('在“镍片与焊印”视角查看各组压印')};
function change(s){
 $('sample').hidden=true;const reset=roll||pose>1||mode===2;
 pose=-2;roll=false;split=s;mode=s===0?0:1;layout();controls();frame(reset?presets[0][2]:null);$('count').textContent=visible().length+' / '+parts.length+' 可见　 ·　mm'
}
$('range').oninput=e=>{stop();change(+e.target.value/100)};
$('play').onclick=()=>{
 if(animation){stop();return}
 let start=performance.now(),s=split,end=s>.99?0:1;$('play').innerHTML=icon('pause');
 function tick(t){let v=clamp((t-start)/1650,0,1);change(s+(end-s)*v*v*(3-2*v));if(v<1)animation=requestAnimationFrame(tick);else stop()}
 animation=requestAnimationFrame(tick)
};
function swap(list,built){
 stop();restore();for(const a of parts){scene.remove(a.node);if(!original)a.node.traverse(m=>{if(m.isMesh){m.geometry.dispose();for(const mat of [].concat(m.material)){mat.map?.dispose();mat.dispose()}}})}
 if(probing)setProbe(false);$('inspect').disabled=!built;
 original=built;parts=list;if(built)scale=1;
 groupDefs=original?groups:[['本地模型','group','#10766d']];
 for(let a of parts)scene.add(a.node);options();choose(original?0:1)
}
$('back').onclick=()=>swap(builtin,true);
$('toLabel').onclick=()=>{if(!readied)return;$('art').close();if(!original)swap(builtin,true);choose(artNames[+qs('#list .active').dataset.index]==='UR'?19:artNames[+qs('#list .active').dataset.index]==='UKCA'?3:2)};
async function openFile(f){
 if(!f||!readied)return;loading('正在本机解析模型',28);stop();readied=false;
 try{
  const {meshes,bbox,scale:s}=await parseFile(f),offset=bbox.getCenter(V());
  let list=meshes.map(({group,name,box},i)=>{
   let b=box.clone();b.min.sub(offset).multiplyScalar(s);b.max.sub(offset).multiplyScalar(s);
   const carrier=new T.Group();carrier.add(group);group.position.copy(offset).negate();carrier.scale.setScalar(s);
   return objectPart(i,0,carrier,{box:b,id:String(i+1).padStart(2,'0'),key:'X',name,color:'#93a7b2',dims:box.getSize(V()).toArray()})
  });
  scale=s;$('filename').textContent=f.name;swap(list,false);popup(false)
 }catch(e){console.warn(e);tell('打开失败，请检查 STEP、GLB、STL 或 OBJ 文件。GLB 需内嵌资源。')}
 finally{loading();readied=true}
}
$('open').onclick=()=>$('file').click();$('file').onchange=e=>{openFile(e.target.files[0]);e.target.value=''};
window.ondragover=e=>e.preventDefault();window.ondrop=e=>{e.preventDefault();openFile(e.dataTransfer.files[0])};
document.addEventListener('keydown',e=>{
 if(!readied||$('art').open||e.ctrlKey||e.metaKey||e.altKey||['INPUT','SELECT'].includes(e.target.tagName))return;
 let k=e.key.toLowerCase();if(k==='escape'){select(null);if(small())popup(false);$('dl').open=false}
 if(k==='f')selection!==null?focusPart():frame();if(k==='r')$('home').click();if(k==='h'&&selection!==null)$('hide').click()
});
// Face numbers are local to the indexed A3 STEP. The two picks always use the assembly frame.
let probing=false,picks=[],patch=null,activeFace=null;
const kindCN={PLANE:'平面',CYLINDER:'圆柱面',CONE:'锥面',SPHERE:'球面',TORUS:'环面',BSPLINE:'样条曲面',REVOLUTION:'旋转面'};
const toWorldAxes=([x,y,z])=>V(x,z,-y),toCAD=v=>[v.x,-v.z,v.y];
function indexPart(a){
 a.prims=[];
 const d=meta.map[a.id];
 a.p.traverse(o=>{if(!o.isMesh)return;
  const i=a.prims.length;
  if(d.p[i]?.at(-1)?.[0]*3!==o.geometry.index.count)throw Error(a.id+' 三角面索引不一致');
  o.userData.prim=i;a.prims.push(o)
 });
 if(a.prims.length!==d.p.length)throw Error('网格分组不一致')
}
function clearPatch(){
 if(patch){scene.remove(patch);patch.geometry.dispose();patch.material.dispose();patch=null}
 activeFace=null
}
function paintFace(a,n,center=false){
 clearPatch();
 const db=meta.map[a.id],f=db.f[n-1];
 let mi=db.p.findIndex(block=>block.some(r=>r[1]===n)),block=db.p[mi],ri=block.findIndex(r=>r[1]===n);
 let o=a.prims[mi],start=ri?block[ri-1][0]*3:0,end=block[ri][0]*3;
 const pos=o.geometry.attributes.position,idx=o.geometry.index.array.subarray(start,end),src=new Float32Array(idx.length*3);
 for(let i=0;i<idx.length;i++)src.set(pos.array.subarray(idx[i]*3,idx[i]*3+3),i*3);
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(src,3));geo.computeBoundingBox();
 patch=new T.Mesh(geo,new T.MeshBasicMaterial({color:0x00ddbd,depthWrite:false,depthTest:false,side:T.DoubleSide,opacity:.52,transparent:true}));
 patch.matrixAutoUpdate=false;patch.renderOrder=9000;scene.add(patch);activeFace={a,n,o};
 $('partId').value=a.id;$('faceId').max=db.f.length;$('faceId').value=n;$('faceTotal').textContent='/ '+db.f.length;
 const basis=meta.basis[a.id];
 $('prop').innerHTML='<b>'+escape(f[4]||basis[0])+'</b>　'+(kindCN[f[0]]||f[0])+(f[1]?' · '+(f[0]==='TORUS'?'小半径 ':'R ')+f[1]+' mm':'')+'<br>面积 '+Number(f[2].toPrecision(6))+' mm² · '+f[3].length+' 顶点';
 const note=meta.explain[a.id]?.[n]||basis.slice(1);
 $('source').textContent='参照 '+note[0]+'。'+note[1];
 $('auditLink').href=($('battery.bin')?'A3_audit.html':'audit.html')+'#'+a.id+'.'+n;
 if(center){
  if(!a.node.visible){a.node.visible=true;layout();tree()}
  o.updateWorldMatrix(true,false);let b=geo.boundingBox.clone().applyMatrix4(o.matrixWorld),size=Math.max(b.getSize(V()).length()*1.4,.35);
  frame(null,[a],[...b.getCenter(V()).toArray(),size,size])
 }
 draw()
}
function drawPicks(){
 if(!probing)return;
 if(patch){patch.matrix.copy(activeFace.o.matrixWorld);patch.matrixWorldNeedsUpdate=true;patch.visible=activeFace.a.node.visible}
 for(let i=0;i<2;i++){
  let item=picks[i],el=$('dot'+i);el.hidden=!item?.a.node.visible;
  if(el.hidden)continue;
  const v=item.v.clone().add(item.a.p.position).applyMatrix4(item.a.node.matrixWorld).project(cam);
  el.style.left=(v.x+1)*50+'%';el.style.top=(1-v.y)*50+'%';
 }
}
function showPoints(){
 const fmt=v=>v.map(x=>x.toFixed(3)).join('　');
 $('measure').innerHTML=picks.map(({a,v,n,sn},i)=>'<div><b>'+('AB'[i])+'</b> '+a.id+' · '+(sn?'顶点 '+sn:'面 '+n)+'<br>'+fmt(toCAD(v))+'</div>').join('')+
 (picks.length===2?'<strong>装配距离 '+picks[0].v.distanceTo(picks[1].v).toFixed(3)+' mm</strong>':'');
 $('tip').textContent=picks.length?'X　Y　Z　/　mm · '+(picks.length===1?'再取一点测距':'再点开始新测量'):'点表面取两点，或按面号查找。青色高亮可透视。';
 draw()
}
function probeHit(h){
 const a=parts[h.object.userData.ix],db=meta.map[a.id];
 const n=db.p[h.object.userData.prim].find(row=>h.faceIndex<row[0])[1];
 const v=a.node.worldToLocal(h.point.clone()).sub(a.p.position);
 let sn=0;
 if($('snap').checked){
  let min=Infinity;
  for(let id of db.f[n-1][3]){
   const dist=v.distanceTo(toWorldAxes(db.v[id-1]));if(dist<min){sn=id;min=dist}
  }
  if(sn)v.copy(toWorldAxes(db.v[sn-1]))
 }
 if(picks.length===2)picks=[];
 picks.push({a,v,n,sn});paintFace(a,n);showPoints()
}
function setProbe(state){
 probing=original&&state;clearPatch();picks=[];
 $('inspector').hidden=!probing;$('inspect').classList.toggle('active',probing);$('inspect').setAttribute('aria-pressed',String(probing));
 $('mount').classList.toggle('probing',probing);$('prop').textContent='';$('source').textContent='';
 $('dot0').hidden=$('dot1').hidden=true;
 if(probing){
  const a=typeof selection==='number'?parts[selection]:visible()[0]||parts[0];
  $('partId').innerHTML=parts.map(p=>'<option value="'+p.id+'">'+p.id+' · '+meta.basis[p.id][0]+'</option>').join('');
  $('auditLink').href=($('battery.bin')?'A3_audit.html':'audit.html')+'#'+a.id;
  $('partId').value=a.id;$('faceId').value=1;$('faceId').max=meta.map[a.id].f.length;$('faceTotal').textContent='/ '+$('faceId').max;
  select(null);showPoints()
 }
 draw()
}
function browseFace(step=0){
 const a=parts.find(p=>p.id===$('partId').value),count=meta.map[a.id].f.length;
 const n=clamp(Math.trunc(Number($('faceId').value)||1),1,count);
 paintFace(a,(n-1+step+count)%count+1,true)
}
$('inspect').onclick=()=>{if(readied&&original)setProbe(!probing)};
$('leaveProbe').onclick=()=>setProbe(false);
$('resetProbe').onclick=()=>setProbe(true);
$('partId').onchange=()=>{$('faceId').value=1;browseFace()};
$('faceId').onkeydown=e=>{if(e.key==='Enter')browseFace()};
$('prevFace').onclick=()=>browseFace(-1);$('nextFace').onclick=()=>browseFace(1);$('jumpFace').onclick=()=>browseFace();
function probeHash(){
 const m=location.hash.match(/^#face=([A-Z0-9]+)\.(\d+)$/);
 if(!m||!Object.hasOwn(meta.map,m[1])||!meta.map[m[1]].f[+m[2]-1])return;
 choose(1);setProbe(true);
 const a=parts.find(a=>a.id===m[1]);parts.forEach(p=>p.node.visible=p===a);layout();tree();decorate();paintFace(a,+m[2],true)
}

function pickSetup(){
 const canvas=renderer.domElement,ray=new T.Raycaster();let down=null;
 canvas.addEventListener('pointerdown',e=>{stop();down=[e.clientX,e.clientY]});
 canvas.addEventListener('pointermove',e=>{if(down&&Math.hypot(down[0]-e.clientX,down[1]-e.clientY)>4){dragging=true;down=null;draw()}});
 canvas.addEventListener('pointercancel',()=>{dragging=false;down=null;draw()});
 canvas.addEventListener('pointerup',e=>{
  dragging=false;draw();if(!down||e.button!==0)return;down=null;
  let b=canvas.getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-b.left)*2/b.width-1,1-(e.clientY-b.top)*2/b.height),cam);
  let hits=ray.intersectObjects(visible().map(a=>a.node),true);if(probing)hits=hits.filter(x=>x.object.userData.prim!==undefined);let h=transparent?hits.find(h=>parts[h.object.userData.ix].key!=='A')||hits[0]:hits[0];
  if(probing){if(h)probeHit(h);return}
  select(h?.object.userData.ix??null,true);
 });
 canvas.addEventListener('dblclick',()=>selection!==null?focusPart():frame())
}
async function init(){
 renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.75));
 $('mount').append(renderer.domElement);scene=new T.Scene();scene.add(inspection);cam=new T.OrthographicCamera(-95,95,50,-50,.01,1400);cam.position.set(0,0,450);
 renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=.98;
 const pm=new T.PMREMGenerator(renderer),env=new RoomEnvironment();scene.environment=pm.fromScene(env,.038).texture;env.dispose();pm.dispose();scene.environmentIntensity=.81;
 scene.add(new T.HemisphereLight(0xfffefa,0xc8d8e2,1.12));
 for(const [x,y,z,s,c] of [[-.8,1.3,.6,1.92,0xfff4de],[1.1,.5,-1.5,2.05,0xe7f3ff],[.7,-.2,1.2,.64,0xf4fbff]]){
  const a=new T.DirectionalLight(c,s);a.position.set(x,y,z);scene.add(a)
 }
 useOrbit(V(0,1,0));renderer.setSize(width(),height());builtin=await loadModel();swap(builtin,true);pickSetup();
 new ResizeObserver(()=>{renderer.setSize(width(),height());layout();if(cam.zoom===1)frame(null,visible(),presets[pose]?.[3]);else adjust()}).observe(stage);
 function byHash(){
 if(original&&['#flatcap','#seal','#kt15'].includes(location.hash)){
  if(probing)setProbe(false);
  choose(1);
  const a=parts.find(a=>a.id===({'#seal':'04','#flatcap':'03','#kt15':'L6'}[location.hash]));
  select(a.i,true);visibility(a.i,'solo');
  if(a.id==='L6'){roll=true;frame([0,0,1],[a]);return}
  frame([.29,-.77,.54],[a]);return
 }
 if(original&&location.hash==='#inspect'){choose(29);setProbe(true);paintFace(parts[0],meta.map["01"].f.findIndex(f=>f[4]==="端部坡面")+1);return}
 if(original&&location.hash.startsWith('#face=')){probeHash();return}
 if(probing)setProbe(false);
 const h=({label:2,fpc:19,jack:27,slot:28,slope:29,ribs:30,qr:31,copper:32})[location.hash.slice(1)];if(original&&Number.isInteger(h))choose(h)}
 window.addEventListener('hashchange',byHash);byHash();
 readied=true;loading();window.modelLoaded=true
}
init().catch(e=>{console.error(e);loading('模型加载失败。请检查 WebGL 2 支持或使用完整离线文件。 '+e.message);qs('#loading span').style.display='none'})

