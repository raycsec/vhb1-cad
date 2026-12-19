import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const id=x=>document.getElementById(x),el=id('stage'),V=(...args)=>new T.Vector3(...args),pi=Math.PI;
const names=['四件外壳','左电芯','右电芯','FPC、FR4 与触点','主 PCB 与插座','连续塑料支架','镍片与包覆段'];
const modes=[
['分解','四件外壳与内部结构','两片塑料壳、顶部铝片和密封圈分开显示。FPC 与主板拉开，主板翻面，镍片留在原安装位置。'],
['合装','四触点与导向槽','点击实体可查看包围盒与依据。顶片包含粘接厚度。'],
['铭牌','背面铭牌','根据样件重绘，批次码和局部小字未逐字复原。'],
['去壳','裸电池组','检查支架和电芯配合，旋转至背面查看 B1 沿电芯弧面的折返。'],
['支架','连续支架与两面定位柱','对照端面、图集 04、05 和板面孔位重建。中段截面、柱根、端部圆形痕迹的具体形状仍为推定。'],
['板座','双板与支架装配','触点面为 FPC，背贴 FR4，无背面器件。排线从支架让位槽穿过，在主板侧形成五处焊接。穿槽轮廓推定。'],
['FPC','折返软板与 FR4 补强','前板背面只有 FR4 补强。旋转查看折返、尾部五指及通孔。折弯半径和层厚需实测。'],
['镍片','镍片及包覆段','可勾选焊印标记。四组电芯端与四组引片搭接压印按图估算，未表达熔核尺寸。'],
['插孔端','跨接片与 B1 折弯','两道长圆孔及成组焊印。插孔偏向主板一侧，视角参照维修视频 20.55 秒。'],
['贴片端','两片独立圆头镍片','较小的圆头引向 FPC，较大的圆头经错台折向 PCB。参考视频 16.33 秒。'],
['壳内','前后壳内壁','前壳四处通孔和连续凸台，后壳的插座限位与尾端 U 形筋。'],
['拆盖','去除顶部贴片','两片壳子和密封圈保留，顶片与粘接占位一并取下。'],
['主板','B1 与 B− 搭接','以图 02、04、11 和 29.42 秒为参考。未确认的主控坐标及隐藏电路未补画。'],
['支架端','支架与电芯的配合','两侧电芯分开，观察支架端部、圆弧让位和四个固定点。该模式隐藏镍片。'],
['焊接区','软板尾端与主板','五处焊接由尾端包覆位置和焊区间距估计。焊料外形仅用于表示装配位置。'],
['主板压头','主板插孔侧压头与 B1','孔缘外的环形压头和中心凹窝按补图重建，热铆方式待证实。'],
['软板压头','FPC 与 FR4 的固定','两个固定点贯穿补强板，折返根部两端留有弧形缺口。翻边形状按照片估算。'],
['插座固定','金属外罩与焊脚','观察两侧焊脚、冲压舌片及边缘避位。后壳的限位筋见壳内视图。'],
['图 07 版','图 07 铭牌样式','按另一批次的行距、字距、认证标识位置单独绘制，遮挡的识别码留空。'],
['FPC 字样','软板丝印细节','手绘单线字形，参照图 12、13。批次码取 2223。未绘制铜层走线。']];
const N=modes.length;
async function start(){
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));el.insertBefore(renderer.domElement,id('status'));
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-95,95,50,-50,.1,1400);
 const orbit=new OrbitControls(cam,renderer.domElement);orbit.minZoom=.3;orbit.maxZoom=38;
 const env=new T.PMREMGenerator(renderer);scene.environment=env.fromScene(new RoomEnvironment(),.045).texture;scene.environmentIntensity=.78;renderer.toneMapping=T.NeutralToneMapping;renderer.toneMappingExposure=.93;
 const sky=new T.HemisphereLight(0xfffefa,0xc8d8e2,1.14);scene.add(sky);
 function sun(x,y,z,i,c){const a=new T.DirectionalLight(c,i);a.position.set(x,y,z);scene.add(a)}
 sun(-.8,1.3,.6,1.95,0xfff4de);sun(1.1,.5,-1.5,2.1,0xe7f3ff);sun(.7,-.2,1.2,.64,0xf4fbff);
 const buf=Uint8Array.from(atob(id('model').textContent),s=>s.charCodeAt(0));id('model').remove();
 const src=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const obj=(await new GLTFLoader().parseAsync(src,'')).scene.children[0];
 let counter=0,parts=[];
 obj.children.forEach((g,t)=>{
   let op=document.createElement('option');op.value=t;op.textContent=rows[counter][1][0]+'　'+names[t];id('group').appendChild(op)
   for(const mesh of [...g.children]){
    const node=new T.Group(),p=new T.Group();node.add(p);p.add(mesh);p.scale.setScalar(1000);
    let i=counter++,data=rows[i];mesh.traverse(o=>{if(!o.isMesh)return;o.userData.ix=i;if(o.material.map)o.material.map.anisotropy=4});
    if(data[1][0]==='H'||data[1][0]==='W'){
      const h=data[1][0]==='H',targets=[];
      mesh.traverse(o=>{if(o.isMesh)targets.push(o)});
      for(const o of targets){
        if(h){o.material=o.material.clone();if(data[3]==='link'){o.material.color.set('#a7b1ba');o.material.metalness=.51;o.material.roughness=.46}}
        if(h)continue;
        const outline=new T.LineSegments(new T.EdgesGeometry(o.geometry,28),new T.LineBasicMaterial({color:0x8ca6b7,transparent:true,opacity:.36}));
        outline.raycast=()=>{};o.add(outline)
      }
    }
    scene.add(node);parts.push({i,t,data,node,p,key:data[1][0]});
   }
 });
 if(counter!==rows.length)throw Error('分件数异常');
 const plate=await new T.TextureLoader().loadAsync('data:image/png;base64,__PLATE07__');
 plate.flipY=false;plate.colorSpace=T.SRGBColorSpace;plate.anisotropy=4;
 const labels=[];parts[1].p.traverse(o=>{if(o.isMesh&&o.material.map){const old=o.material,m=old.clone();m.map=plate;m.normalMap=null;m.roughnessMap=null;m.metalnessMap=null;m.roughness=.52;m.metalness=.02;labels.push([o,old,m])}});
 if(!labels.length)throw Error('铭牌未载入');
 let current=0,box,span,selected=null,lights=[];
 function clear(){for(const [o,old]of lights){o.material.dispose();o.material=old}lights=[];id('readout').hidden=true;selected=null}
 const draw=()=>renderer.render(scene,cam); orbit.addEventListener('change',draw);
 function size(){
   if(!box)return;
   let x=el.clientWidth,y=el.clientHeight,k=x/y,w=Math.max(span.x*1.115,span.y*k*1.13);
   cam.left=-w/2;cam.right=w/2;cam.top=w/(2*k);cam.bottom=-cam.top;
   cam.updateProjectionMatrix();renderer.setSize(x,y);draw();
 }
 function frame(dir){
    scene.updateMatrixWorld(true);const points=[];
    for(const a of parts)if(a.node.visible)a.p.traverse(o=>{
      if(!o.isMesh)return;const pos=o.geometry.attributes.position;
      for(let k=0;k<pos.count;k+=Math.max(1,Math.floor(pos.count/1800)))points.push(V().fromBufferAttribute(pos,k).applyMatrix4(o.matrixWorld))
    })
    const v=V(...dir).normalize(),u=V(0,1,0).cross(v).normalize(),r=V().crossVectors(v,u).normalize();
    box=new T.Box3().setFromPoints(points.map(p=>V(p.dot(u),p.dot(r),p.dot(v))));span=box.getSize(V());
    let c=box.getCenter(V());let center=u.multiplyScalar(c.x).addScaledVector(r,c.y).addScaledVector(v,c.z);
    cam.position.copy(center).addScaledVector(v,340);orbit.target.copy(center);cam.zoom=1;cam.up.set(0,1,0);orbit.update();size();
 }
 const seam=new T.Line(new T.BufferGeometry().setFromPoints([V(-20.98,.598,0),V(20.98,.598,0)]),new T.LineBasicMaterial({color:0x171c20}));scene.add(seam);
 const marks=[];
 const markerGeo=new T.RingGeometry(.39,.47,48);
 for(const row of welds){
   let tag=row[0].split('-')[0],idW=({A:'L1',B1:'L1',C:row[0].startsWith('C-L')?'L2':'L3',BP:'L4',BN:'L3',LP:'L2'})[tag];
   const a=parts.find(a=>a.data[2].startsWith(idW+' '));
   let marker=new T.Mesh(markerGeo,new T.MeshBasicMaterial({color:0xf54712,side:T.DoubleSide,toneMapped:false}));
   let normal=row[4]==='z'?V(0,+row[5],0):V(0,0,-row[5]);
   marker.position.set(+row[1],+row[3],-row[2]).addScaledVector(normal,.022);marker.quaternion.setFromUnitVectors(V(0,0,1),normal);
   a.node.add(marker);marks.push(marker)
 }
 function show(m){
   seam.visible=m===11;
   current=m;clear();id('group').value=m>=N?m-N:-1;
   for(const [o,old,m7] of labels)o.material=m===18?m7:old;
   for(const flag of marks)flag.visible=id('dots').checked;
   document.querySelectorAll('nav button').forEach((b,n)=>b.classList.toggle('on',m===n));
   let d=modes[m]||['',names[m-N],'单组查看，点选可读取零件尺寸。位置与推定尺寸见核查页。'];
   id('title').textContent=d[1];id('info').textContent=d[2];
   for(const a of parts){
    const {i,t,p,node,key:k,data}=a;node.visible=true;node.position.set(0,0,0);p.position.set(0,0,0);node.rotation.set(0,0,0);
    if(m===0){
        if(i===0){node.position.x=-70;node.rotation.y=-.34}
        if(i===1){node.position.x=68;node.rotation.y=-.49}
        if([2,3].includes(i)){node.position.y=i===2?-14:-8;node.rotation.x=.18}
        if(k==='K'){node.position.x=38;p.position.z=7.6;node.rotation.y=pi+.31}
        if(k==='J'){node.position.x=-37;p.position.z=-7.7;node.rotation.y=.40}
    }else if([3,8,9,12].includes(m))node.visible=k!=='A';
    else if(m===4)node.visible=k==='W';
    else if(m===5)node.visible='JKW'.includes(k);
    else if(m===6)node.visible=k==='J';
    else if(m===7)node.visible=k==='H';
    else if(m===10){node.visible=i===0||i===1;if(i===0){node.rotation.y=pi-.22;node.position.x=-24}else{node.position.x=24;node.rotation.y=.25}}
    else if(m===11)node.visible=[0,1,3].includes(i);
    else if(m===13){node.visible='WEF'.includes(k);if(k==='E')node.position.x=-9;if(k==='F')node.position.x=9}
    else if(m===14)node.visible='JK'.includes(k);
    else if(m===15||m===16)node.visible='JKWH'.includes(k);
    else if(m===17)node.visible=k==='K';
    else if(m===19)node.visible='JW'.includes(k);
    else if(m>=N)node.visible=t===m-N;
    if(k==='W'&&!id('web').checked&&m<N&&![4,15,16].includes(m))node.visible=false;
   }
   id('web').disabled=![0,1,2,3,5,8,9,12,13].includes(m);
   renderer.toneMappingExposure=[8,9].includes(m)?.68:.93;
   frame([[.052,.227,1],[.45,.23,1],[-.20,.19,-1],[.37,.24,1],[.92,.53,1],[1,.36,.49],[-.99,.41,-.42],[.37,.57,-1],[0,1,-.025],[0,-1,.031],[.05,.23,1],[-.021,-1,.18],[-.1,.14,-1],[.55,-.74,1],[.64,.26,-1]][m]||(parts.find(a=>a.node.visible).key==='K'?[.22,.22,-1]:[.5,.3,1]));
   if([11,14].includes(m)){
      const v=cam.position.clone().sub(orbit.target);orbit.target.set(0,m===14?35:1,m===14?-7:0);cam.position.copy(v.add(orbit.target));orbit.update();span.x=m===14?19:46;span.y=m===14?16:26;size()
   }
   if([15,16,17].includes(m)){
      const [x,y,z,dx,dy,dz,width,height]=({15:[-1,52,-7.6,.27,.36,-1,12,10],16:[-.74,42.8,7.8,-.48,.4,1,9,8],17:[0,61.75,-7.6,.45,.42,-1,14,14]})[m];
      orbit.target.set(x,y,z);cam.position.copy(orbit.target).addScaledVector(V(dx,dy,dz).normalize(),340);orbit.update();span.x=width;span.y=height;size()
   }
   if(m===18||m===19){
      orbit.target.set(0,m===18?34.2:36.9,m===18?-10:7.8);cam.position.copy(orbit.target).addScaledVector(V(0,0,m===18?-1:1),340);
      orbit.update();cam.rotateZ(-pi/2);span.x=m===18?69:19;span.y=m===18?42.4:8.5;size()
   }
   document.body.dataset.mode=m;
 }
 id('dots').onchange=()=>{for(const flag of marks)flag.visible=id('dots').checked;draw()};
 let extras=[];
 modes.forEach(([title],i)=>{let b=document.createElement('button');b.textContent=title;b.onclick=()=>show(i);id('views').appendChild(b)});
 id('group').onchange=e=>show(+e.target.value<0?0:N+Number(e.target.value));
 id('web').onchange=()=>show(current);id('reset').onclick=()=>show(current);renderer.domElement.ondblclick=()=>show(current);
 const ray=new T.Raycaster();let down;
 renderer.domElement.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
 renderer.domElement.addEventListener('pointerup',e=>{
   if(!down||Math.hypot(down[0]-e.clientX,down[1]-e.clientY)>4||e.button!==0)return;
   const bb=el.getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-bb.left)*2/bb.width-1,1-(e.clientY-bb.top)*2/bb.height),cam);
   const hits=ray.intersectObjects([...parts.filter(a=>a.node.visible).map(a=>a.node),...extras],true);clear();
   if(hits.length){
    let idx=hits[0].object.userData.ix,a=parts[idx],x=a.data;selected=idx;
    for(const o of [a.node,...extras])o.traverse(n=>{if(n.isMesh&&n.userData.ix===idx){lights.push([n,n.material]);n.material=n.material.clone();n.material.emissive.setHex(0xbd6520)}});
    const rd=id('readout');rd.innerHTML='<b>'+names[a.t]+'　/　'+x[2]+'</b><span>XYZ 包围盒　'+[5,6,7].map(j=>(x[j+3]-x[j]).toFixed(3)).join(' × ')+' mm　 ·　'+x[12]+'</span>';rd.hidden=false;
   }draw()
 });
 new ResizeObserver(size).observe(el);show(0);id('status').hidden=true;window.modelLoaded=true;
}
start().catch(e=>{id('status').textContent='三维视图载入失败，请用支持 WebGL 2 的桌面浏览器打开。　'+e.message;console.error(e)});
