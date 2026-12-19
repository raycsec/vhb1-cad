import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id),D=JSON.parse($('data').textContent),fmt=n=>(Math.abs(n)<.00005?0:n).toFixed(2);
let design=0; const stages=[
['待插','销在槽口前，针板留在退让位。D 销接触的是导槽，六根电探针都在槽底以下。',0],
['沿槽推入','收口斜面推动 D 销横向移动。电池铜块依次经过针尖上方，触针仍保持退让。',165],
['越钩到底','销越过钩鼻，横向复位。推到硬挡后稍停，等横销落入回钩。勿急推后立即松手。',325],
['回弹贴肩','放手后两条拉杆推电池回弹，槽肩碰到 D 销。最后 0.18 mm 带动销座和联锁杆。',408],
['坐实未触','槽肩已顶住销的平边。销座到达硬挡，红色锁杆已退出缺口。此时六根针仍悬空。',470],
['接触压紧','侧簧推动斜槽，针板靠向电池。先消掉间隙，刚体行程对应 0.24 mm 压缩，实际会受针板挠度影响。',620],
['先退针','按键先带动针板离开铜块。按到 2.05 mm 针板已退足 0.58 mm，锁销仍扣着槽肩。',748],
['再退销','按键越过 2.55 mm 才带动销座离开电池。销头离开电池外表面，针板保持在低位。',845],
['顶出','尾端两只压簧牵引侧杆和顶鞋，推出 4.50 mm。按住按钮，手托电池抽出。',929],
['抽出复位','电池完全离开后松开按钮，联锁杆在 2.40 mm 的待插位重新拦住滑条。',1000]];
const desc=['透视显示内收针板、双斜槽和两侧顶出臂。','含电池及平面端片。按住橙色顶键退针和释放。','针筒颜色区分用途。橙色载流，绿色测压，紫色传输信号。','从针尖朝补强片看。铜线由同一份 KiCad 走线生成。','虚线框标出底部 BTB 预留空间，固定端留白。铜线只到预留区前。','红色锁杆由回弹到位的销座触发，橙色侧轨随即解锁。','顶出压簧放在电池背面两角，通过拉杆牵引绿色顶鞋。','按组件分层展示。点其他视角恢复装配位置。','红色为加宽的一体式锁舌，平面抵住槽肩。切换至「再退销」查看松脱。'];
desc.push('选择左、中、右槽，或直接点击顶键弹出。','顶键沿竖直方向运动，驱动隐藏横梁和两侧凸轮。','四开窗钢片与底托搭接，夹住柔性针板。','俯视三个独立插口。彩色端盖为当前槽。','虚线及橙色标出无实体的引线通道，青色为主板空间。','主机底板四个沉头安装孔，拆下底板后可操作底盖螺钉。');
$('metrics').innerHTML=[['整机外形','81.5 × 48.6 × 80.4','','含顶键'],['单槽主体','22.86','','限厚 22.90'],['薄款板背至护板','0.165','','原 0.075'],['居中顶键','10 × 3.1','','行程 4.4']].map(([l,n,d,r])=>'<div><small>'+l+'　/　'+r+'</small><b>'+n+' <i>mm</i> <em>'+d+'</em></b></div>').join('');
$('seq').innerHTML=stages.map(x=>'<button>'+x[0]+'</button>').join('');
const str=x=>x.toFixed(3),clamp=x=>Math.min(1,Math.max(0,x));
function point(s){
 let at=(a,b)=>clamp((s-a)/(b-a));
 let e=-72+64*at(0,205)+9.3400274595*at(205,268)+.2199725405*at(297,325)-1.38*at(345,405)-.18*at(405,450)-4.5*at(853,913)-67.5*at(935,982);
 let g=.18-.18*at(405,450)+.18*at(825,845);
 let b=2.4-2.4*at(470,610)+2.4*at(640,735)+2*at(750,824)-2*at(982,1000);
 let t=.58*clamp((b-.4)/1.65),q=.84*clamp((b-g-2.55)/1.45),d=52.99+e-g,x=0;
 if(s<=268){let a=0,z=D.roll.length-3;while(z-a>1){let i=(a+z)>>1;if(D.roll[i][0]<=d)a=i;else z=i}
 let [l,h]=D.roll[a],[r,j]=D.roll[z];x=Math.max(0,h-.4+(j-h)*clamp((d-l)/(r-l)))}
 else if(s<=297)x=2.4595913248*(1-at(268,297));
 let i=s<25?0:s<268?1:s<346?2:s<450?3:s<=470?4:s<=640?5:s<756?6:s<853?7:s<=935?8:9;
 return {s,e,g,b,t,q,x,i,press:Math.max(0,.24-t),gap:Math.max(0,t-.24),theta:Math.asin((.18-g)/4.31),stroke:Math.max(-4.5,Math.min(e,1.56))}
}
function pinPlot(p){
 const X=d=>172+(d-8.265-p.e)*48,Y=y=>24-(y+8.44)*44;
 let o='<defs><clipPath id="clip"><rect x="0" y="1" width="340" height="180"/></clipPath></defs><g clip-path="url(#clip)">';
 
 if(p.e>-13)o+='<rect x="'+(X(0))+'" y="0" width="4600" height="'+Y(-8.60)+'" fill="#394e55"/>';
 for(let d of [8.265,18.265]){
 let l=X(d-2.22);o+='<rect x="'+(l-2)+'" width="217.12" y="0" height="'+Y(-8.60)+'" fill="white"/><rect x="'+l+'" y="'+Y(-8.06)+'" width="213.12" height="16.72" rx="2" fill="#c28b36"/>'}
 for(let [d,col,id] of [[7.145,'#cc8027','F'],[9.385,'#069c9f','S']]){
 const x=172+(d-8.265)*48,y=Y(-8.44-p.gap),h=Y(-10.80-p.t),z=Y(-8.81-p.t);
 o+='<path d="M'+(x-25.6)+' '+z+'V'+(y+13)+'q0 -13 14 -13h23.2q14 0 14 13V'+z+'Z" fill="#e4b15a"/><rect x="'+(x-36)+'" y="'+z+'" width="72" height="61" rx="2" fill="'+col+'"/><rect x="'+(x-44)+'" y="'+(h-27)+'" width="88" height="27" fill="'+col+'"/><text x="'+x+'" y="'+(z+22)+'" fill="#fff" font-weight="700" text-anchor="middle" font-size="14">'+id+'</text>'}
 const a=Y(-10.8-p.t),h=Y(-9.04-p.t);
 for(const [x,w] of [[45,26],[166.4,12],[273.8,26]])o+='<rect x="'+x+'" y="'+h+'" width="'+w+'" height="60" rx="3" fill="#227f73"/>';
 o+='<rect x="45" y="'+a+'" width="255" height="5" rx="1" fill="#b87d37"/><rect x="45" y="'+(a+5)+'" width="255" height="11" fill="#516975"/>';
 o+='</g>'; $('near').innerHTML=o;
}
function charts(p){
 const scale=s=>12+316*s/4.4,tick=s=>scale(s).toFixed(1);
 let parts='<g fill="#4c646a" font-size="11"><text x="12" y="15">针板</text><text x="12" y="66">锁销</text><text x="12" y="111">0</text><text x="328" y="111" text-anchor="end">4.40 mm</text></g>';
 parts+='<rect x="'+tick(2.05)+'" width="'+(scale(2.55)-scale(2.05))+'" y="8" height="84" rx="4" fill="#e1f0ed"/><path d="M12 24H'+tick(.4)+'L'+tick(2.05)+' 45H328" fill="none" stroke="#00786f" stroke-width="3"/><path d="M12 74H'+tick(2.55)+'L'+tick(4.00)+' 94H328" stroke="#c35d25" stroke-width="3" fill="none"/><text x="'+tick(2.05)+'" y="32" font-size="11" text-anchor="end" fill="#06776a">2.05</text><text x="'+tick(2.55)+'" y="64" font-size="11" fill="#b44d22">2.55</text><path d="M'+tick(p.b)+' 5V99" stroke="#153a4d" stroke-dasharray="3 3"/><circle cx="'+tick(p.b)+'" cy="'+(24+21*p.t/.58)+'" r="4" fill="#00786f"/><circle cx="'+tick(p.b)+'" cy="'+(74+20*p.q/.84)+'" r="4" fill="#b44714"/>';
 $('timing').innerHTML=parts;
 const z=11.175+p.t,space=11.92-z;
 $('depth').innerHTML='<g font-size="13" fill="#365661"><text x="7" y="18">电池大面</text><text x="451" y="18" text-anchor="end">针板背面距薄型护板 '+space.toFixed(3)+' mm</text><rect x="8" y="23" width="444" height="11" fill="#32484c" rx="3"/><rect x="10" y="39" width="47" height="63" rx="2" fill="#8aa0ab"/><rect x="403" y="39" width="47" height="63" rx="2" fill="#8aa0ab"/><rect x="74" y="'+(34+39*(z-10.25-.375))+'" width="310" height="4.9" fill="#c98431"/><rect x="74" y="'+(34+39*(z-10.25-.25))+'" width="310" height="9.75" fill="#638595"/><path d="M8 102H452" stroke="#c94d2f" stroke-dasharray="4 2"/></g>';
}
let backFromWell=()=>{},pos=620,timer=0,paint=()=>{},choose=()=>{};
function set(n){
 pos=Number(n);$('rail').value=pos;const a=point(pos);
 let contact=a.press>.00001;
 for(let k of ['b','q','t','e'])$(k).textContent=fmt(a[k]);
 $('counter').textContent='STEP '+String(a.i+1).padStart(2,'0')+' / 10';
 $('status').dataset.free=contact?0:1;
 $('status').textContent=contact?'触针已受压':'触针未受压';
 $('name').textContent=stages[a.i][0];$('why').textContent=stages[a.i][1];
 $('touch').textContent=contact?'压缩 '+str(a.press)+' mm':Math.abs(a.e)<1.9?'间隙 '+str(a.gap)+' mm':'未对位';
 $('keyState').textContent='按钮 '+fmt(a.b)+' mm';$('dev').textContent='销座浮动 '+str(a.g)+' mm　·　顶杆伸出 '+fmt(Math.max(0,-a.stroke))+' mm';
 [...$('seq').children].forEach((b,i)=>b.classList.toggle('active',i===a.i));pinPlot(a);charts(a);paint(a);
}
function pause(){cancelAnimationFrame(timer)}
function play(start,end,duration){pause();backFromWell();let st=performance.now();function go(t){const f=clamp((t-st)/duration);set(Math.round(start+(end-start)*f));if(f<1)timer=requestAnimationFrame(go)}timer=requestAnimationFrame(go)}
$('all').onclick=()=>play(0,1000,16200);$('in').onclick=()=>play(0,620,9500);$('out').onclick=()=>play(620,924,6500);$('stop').onclick=pause;$('rail').oninput=e=>{pause();backFromWell();set(e.target.value)};
[...$('seq').children].forEach((b,i)=>b.onclick=()=>{pause();backFromWell();set(stages[i][2])});
const netColors={P_F:'#cf602b',P_S:'#087c81',P_L:'#ad7735',N_F:'#196599',N_S:'#0a8280',N_L:'#305487',SDA:'#9c4fb3',SCL:'#7454b5'};
const descriptions={P_F:['正极载流','J01'],P_L:['正极本地取样','J01'],P_S:['正极铜块取样','J02'],N_F:['负极载流','J03'],N_L:['负极本地取样','J03'],N_S:['负极铜块取样','J04'],SCL:['时钟','J05'],SDA:['数据','J06']};
let selected='',front=true;
function wiring(){
 const U=u=>front?u:15-u;
 $('sideText').textContent=(front?'元件面　+Y':'底面　−Y')+'　·　插孔端向上';
 $('bTop').classList.toggle('active',front);$('bBottom').classList.toggle('active',!front);
 const shape=pts=>'M'+pts.map(([u,v])=>U(u)+','+v).join('L');
 let s='<path d="'+shape(D.board.outline)+'Z" fill="#e3c586" fill-opacity=".32" stroke="#a68a56" stroke-width=".09"/><path d="M1.7 23H13.3M1.7 39H13.3" fill="none" stroke="#bba587" stroke-dasharray=".4 .4" stroke-width=".1"/>';
 let rows='';
 s+='<rect x="1.84" width="11.32" y="39.8" height="4.84" fill="#e3f2ed" stroke="#118075" stroke-width=".11" stroke-dasharray=".34 .28"/><text x="7.5" y="42.64" fill="#116c5d" font-size="1.2" font-weight="700" text-anchor="middle">BTB 留空</text>';
 for(let line of D.board.tracks){
 const match=!selected||line.role===selected;s+='<path data-net="'+line.role+'" d="'+shape(line.pts)+'" fill="none" stroke="'+netColors[line.role]+'" stroke-linecap="round" stroke-linejoin="round" stroke-width="'+line.width+'" opacity="'+(match?1:.15)+'"/>';
 }
 for(const pad of [...D.board.pads,...D.board.ports]){
 let {id,role,u,v,w,h,r}=pad,t=id.startsWith('T'),x=U(u);
 let same=selected&&descriptions[role][1]===descriptions[selected][1];
 let col=(!selected||selected===role||(!t&&same))?netColors[role]:'#a9b6b9';
 let rx=t?r:w/2;
 if(!t)s+='<rect data-net="'+role+'" x="'+(x-w/2)+'" y="'+(v-h/2)+'" width="'+w+'" height="'+h+'" rx="'+rx+'" fill="#f5c969" stroke="'+col+'" stroke-width=".17"/>';
 if(!t){
    const left=x<7.5;
    s+='<path d="M'+x+' '+v+'H'+(left?-1:16)+'" fill="none" stroke="'+col+'" stroke-width=".10"/><text data-net="'+role+'" x="'+(left?-1.4:16.4)+'" y="'+(v+.42)+'" font-weight="600" font-size="1.21" fill="'+col+'" text-anchor="'+(left?'end':'start')+'">'+id+' '+role+'</text>';
 }else{
    let i=Number(id.slice(1));
    s+='<text data-net="'+role+'" x="'+x+'" y="46.15" font-size=".91" font-weight="600" text-anchor="middle" fill="'+col+'">'+i+'</text>';
    rows+='<tr tabindex="0" style="cursor:pointer" data-net="'+role+'" class="'+(selected===role?'focus':'')+'"><td><b>'+id+'</b></td><td>'+descriptions[role][0]+'</td><td>'+descriptions[role][1]+'</td><td style="color:'+netColors[role]+';font-weight:bold">'+role+'</td></tr>';
 }
 }
 s+='<g fill="#536a72" font-size="1.2"><text x="7.5" y="-.83" text-anchor="middle">DC 端</text><text x="15.1" y="29">动态弯曲</text><text x="15.1" y="31">16 mm</text><text x="-8.6" y="42.8">预留区</text></g>';
 $('circuit').innerHTML=s;$('pins').innerHTML=rows;
 for(let a of document.querySelectorAll('[data-net]')){a.onclick=()=>{selected=selected===a.dataset.net?'':a.dataset.net;wiring();paint(point(pos))};a.onkeydown=ev=>{if(ev.key==='Enter')a.click()}}
}
$('bTop').onclick=()=>{front=true;wiring();choose(3)};$('bBottom').onclick=()=>{front=false;wiring();choose(4)};$('clear').onclick=()=>{selected='';wiring();paint(point(pos))};
wiring();

function visual(){
 const host=$('stage'),scene=new THREE.Scene(),cam=new THREE.OrthographicCamera(-50,50,50,-50,.02,620),renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
 renderer.setPixelRatio(Math.min(2,devicePixelRatio));host.appendChild(renderer.domElement);
 const ctrl=new OrbitControls(cam,renderer.domElement);ctrl.minZoom=.32;ctrl.maxZoom=25;ctrl.zoomToCursor=true;
 const cutSide=new THREE.Plane(new THREE.Vector3(0,-1,0),0);const render=()=>renderer.render(scene,cam);
 scene.add(new THREE.HemisphereLight(0xfaffff,0xdce8f1,1.82));
 for(const [x,y,z,inten]of [[.5,-1,1,1.8],[-1,.6,.55,1.6],[.1,.4,-1,.77]]){let l=new THREE.DirectionalLight(0xfff9ee,inten);l.position.set(x,y,z);scene.add(l)}
 const parts=[],bin=(s,T)=>new T(Uint8Array.from(atob(s),ch=>ch.charCodeAt(0)).buffer);
 function spring(n){
   const h=n.startsWith('H11'),tail=n.startsWith('H91'),turns=h?78:tail?34:60,R=h?.1925:tail?1.2:.70,r=h?.030:tail?.16:.13,sign=n.endsWith('_L')||n.endsWith('_-1')?-1:1;
   class Helix extends THREE.Curve {getPoint(t){const u=2*Math.PI*turns*t,a=R*Math.cos(u),b=R*Math.sin(u);
    return h?new THREE.Vector3(5.5+r+t*(9.6-2*r),-10.71+a,15.41+b):new THREE.Vector3((tail?19.30:20.72)*sign+a,(tail?8.75:-9.30)+b,(tail?45:47.5)+r+t*((tail?17.3:23.5)-2*r))}}
   return new THREE.TubeGeometry(new Helix,turns*16,r,7,false)
 }
 function part(n,geo,color){
    const mat=new THREE.MeshStandardMaterial({color,metalness:n[0]==='0'?.06:.31,roughness:.48,side:THREE.DoubleSide});
    const m=new THREE.Mesh(geo,mat);m.name=n;m.frustumCulled=false;scene.add(m);
    if(!/^(W|H|F|K)|tip/.test(n)){
     const line=new THREE.LineSegments(new THREE.EdgesGeometry(geo,28),new THREE.LineBasicMaterial({color:0x112c34,transparent:true,opacity:.28,depthWrite:false}));m.add(line)
    }
    const distorts=/^(F01|J.*tip|K01|W)/.test(n);
    parts.push({m,n,color,raw:distorts?geo.attributes.position.array.slice():null})
 }
 const colors={A:0x637d8c,B:0x458999,F:0xad631f,J:0xf4bd45,T:0xffc650,P:0xffbd36,C:0xe87e21,R:0xd52c52,E:0x058b78,H:0xc28e46,L:0x21798c,K:0x955193,X:0x4b445f};
 for(let [idx,collection]of [[-1,D.mesh],[0,D.stack],[1,D.solo],[2,D.slim],[3,D.section]])for(let [n,v,i] of collection){
  let g=n[0]==='H'?spring(n):new THREE.BufferGeometry();
  if(n[0]!=='H'){g.setAttribute('position',new THREE.BufferAttribute(bin(v,Float32Array),3));g.setIndex(new THREE.BufferAttribute(bin(i,Uint16Array),1));g.computeVertexNormals()}
  part(n,g,n.startsWith('B07')?0x168274:n.startsWith('B08')?0xcacf8e:n.startsWith('B09')?0x9dc85e:n.startsWith('X01')?0xb54b28:n.startsWith('A17')?0x6197a4:n.startsWith('A19')?0x386476:n.startsWith('C03')?0xff8821:n.startsWith('C02')?0x527087:n.startsWith('Q03')?0xbccad0:n.startsWith('Q02')?0x344755:n.startsWith('Q')?0x1f424f:n.startsWith('V10')?0x11aaa1:n.startsWith('V')?0xed7022:n.startsWith('M70')?0x91a2a5:n.startsWith('M80')?0x6b7e86:n.startsWith('M81')?0xb5c7cd:n.startsWith('M')?0x344c57:n.startsWith('B05')?0x328d83:n.startsWith('B_J')?0xd59734:n.startsWith('X02')?0xb52339:n.startsWith('B04')?0x6d8998:colors[n[0]]||({1:0x30383e,2:0x393f43,3:0x4b525a,4:0x191c20})[+n[1]])
    parts[parts.length-1].groupId=idx;
  }
 const bow=(z,a)=>{const u=clamp((z-27.4)/16);return a*16*u*u*(1-u)*(1-u)};
 const gauge=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(11,1.015,4.30)),new THREE.LineDashedMaterial({color:0x006351,dashSize:.48,gapSize:.24,depthTest:false,transparent:true}));
 gauge.position.set(0,-11.3325,24.35);gauge.computeLineDistances();gauge.renderOrder=20;gauge.visible=false;scene.add(gauge);
 const wt=z=>{let v=clamp((z-27.4)/16);return v*v*(3-2*v)};
 for(let [net,outer,holes]of D.cu){
   const vec=ring=>ring.map(([u,v])=>new THREE.Vector2(u,v));
   const p=vec(outer),q=holes.map(vec),faces=THREE.ShapeUtils.triangulateShape(p,q),all=[...p,...q.flat()],coords=[];
   // Slice long triangles at each flex station so copper follows the neutral surface.
   function cut(poly,z,above){let o=[];
    poly.forEach((a,i)=>{const b=poly[(i+1)%poly.length],l=above?a.y>=z:a.y<=z,r=above?b.y>=z:b.y<=z;
     if(l)o.push(a);if(l!==r)o.push(a.clone().lerp(b,(z-a.y)/(b.y-a.y)))});
    return o}
   for(let f of faces){let tri=f.map(i=>all[i]);
     for(let j=-1;j<=16;j++){
      let v=j<0?tri:cut(tri,27.4+j,true);if(j<16)v=cut(v,28.4+j,false);
      for(let i=2;i<v.length;i++)for(let h of [v[0],v[i-1],v[i]])coords.push(h.x,-10.719-.075*wt(h.y)-bow(h.y,D.curve[0].A),h.y)
     }}
   let geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(coords,3));geo.computeVertexNormals();part('W'+net,geo,netColors[net])
 }
 let view=0,current=point(pos),wh=0,ww=0,scale=1,level=0;
 const passive=[];
 for(let group of [0,1]){
    const body=new THREE.Group();scene.add(body);
    for(const {m,n,raw,groupId}of parts){if(groupId>=0)continue;
      if('WMQV'.includes(n[0]))continue;
      const mat=m.material.clone();if(n.startsWith('C03'))mat.color.set(0xe79445);
      if(n.startsWith('03_'))mat.color.set(0x3b4853);
      let obj=new THREE.Mesh(raw?m.geometry.clone():m.geometry,mat);obj.name=n;obj.frustumCulled=false;
      for(let e of m.children)obj.add(e.clone());
      body.add(obj)
    }
    passive.push(body)
 }
 const exit=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(16.88,.1,4.4)),new THREE.LineDashedMaterial({color:0xda5a24,dashSize:.48,gapSize:.24,depthTest:false,transparent:true}));
 exit.position.set(-13.94,-11.80,24.65);exit.computeLineDistances();exit.renderOrder=19;scene.add(exit);
 desc.push('铝框、组件、主机底板和四枚安装螺钉分离。','沿插入方向看空仓。蓝绿色为成形内衬，底部两边是顶出机构。','沿内腔中心剖去背面。入口侧短槽供锁舌横移，深处异形口让六孔塑料块伸缩。','整圈内衬和底板 · 拖动查看两侧弧面和顶出槽。','沿正极两根针剖开。绿色塑料托住针筒，金色针芯可伸缩。','六孔塑料块 · 每极两针，中间两针传输信号。','一体式锁舌 · 平肩宽 1.172 mm，根部 R0.12。','独立组件 · 已移除主机铝框、主机底板及四枚安装螺钉。','底部锁紧 · 浅灰为主机底板，四枚螺钉穿过底板和底盖，锁入底托。','按键、铝框与端片齐平。慢放查看细压头动作。','一体外筒、入口盖和封闭底座。已隐藏电池及机芯。');
 const layers=[...$('layers').querySelectorAll('button')];
 function putLayers(){
    const stacked=[1,9,10,12,13,14,15,16,22,23,24,25].includes(view);
    let offsets=[1,0,-1].filter(x=>x!==level);
    passive.forEach((ob,i)=>{ob.visible=stacked&&design===0&&view!==25;ob.position.y=27*offsets[i];for(let m of ob.children){m.visible=view===16?!'0P'.includes(m.name[0]):view!==13||/^[BFJ]/.test(m.name);if(view===16&&m.name.startsWith('C0'))m.position.z=2.40;else m.position.z=0;m.material.transparent=false;m.material.opacity=1;}});
    layers.forEach((b,i)=>b.classList.toggle('active',stacked&&i===1-level))
 }
 layers.forEach((b,i)=>b.onclick=()=>{level=1-i;choose([12,10,24].includes(view)?view:9)});
 
 const mode=[
 [[.43,-1,-.30],[-1,0,0],[0,-1,35],94,70],
 [[-.86,-1,-.65],[0,0,-1],[0,-2,38],133,127],
 [[1,.105,-.18],[0,1,0],[0,-9.32,55.26],20.8,9.7],
 [[0,1,0],[0,0,1],[0,-10.9,44],31,56],
 [[0,-1,0],[0,0,1],[0,-10.9,44],43,58],
 [[.2,-1,.36],[-1,0,0],[5,-10,26],52,44],
 [[.56,1,.58],[1,0,0],[0,7,53],68,65],
 [[.92,-1,-.65],[-1,0,0],[0,-1,35],128,115],[[.15,-1,-.21],[-1,0,0],[1,-9.58,13.8],21,16],
 [[1,.55,-1.20],[0,0,-1],[0,-2,39],127,126],
 [[.58,.5,-1],[0,0,-1],[0,-12,1],35,25],
 [[.52,1,.46],[0,0,1],[0,-10.5,55],47,36],
 [[.0001,0,-1],[-1,0,0],[0,-2,25],100,70],
 [[-1,.42,-.22],[0,0,-1],[0,-2,37],128,121],
 [[.35,.26,1],[1,0,0],[0,-2,71],103,77],[[1,.52,-.55],[0,0,-1],[0,-2,44],165,176],
 [[.085,.14,-1],[-1,0,0],[0,-2,35],98,65],
 [[.23,1,-.25],[-1,0,0],[0,-5.4,36],88,55],
 [[.62,-1,-.54],[-1,0,0],[0,0,36],91,63],
 [[1,.095,.07],[0,1,0],[1,-9.67,60.36],6.7,5.45],
 [[.44,1,-.32],[-1,0,0],[.12,-10,55],22,12.6],
 [[-.47,.69,.53],[0,0,1],[.45,-10,15.35],7,5.5],
 [[1,.54,-1.12],[0,0,-1],[0,-2,40],130,128],
 [[.42,.52,1],[1,0,0],[0,-2,84],122,108],
 [[.6,-.35,-1],[0,0,-1],[0,-11,-4],47,37],
 [[-.7,-1,-.77],[0,0,-1],[0,-2,39],136,124]];
 const off=i=>[0,1,7,9].includes(view)?Math.min(0,i.e)*.5:0;
 function resize(){
  const w=host.clientWidth,h=host.clientHeight,k=w/h,m=mode[view],s=Math.max((m[3]-2*off(current))/k,m[4]-Math.abs(off(current))*(view===9?-1.36:-.35))/2;
  if(ww===w&&wh===h&&scale===s)return;
  if(w!==ww||h!==wh)renderer.setSize(w,h,false);ww=w;wh=h;scale=s;
  Object.assign(cam,{left:-k*s,right:k*s,top:s,bottom:-s});cam.updateProjectionMatrix();render()
 }
 const btns=Array.from($('views').children).slice(0,26);
 const focus=(a)=>{let dz=off(a)-off(current);current=a;cam.position.z+=dz;ctrl.target.z+=dz;if(dz)resize()};
 const lock=Math.asin(.18/4.31);
 paint=a=>{
   focus(a);gauge.visible=view===4;exit.visible=view===4;const stack=[1,9,10,12,13,14,15,16,22,23,24,25].includes(view);const deltaBow=D.curve[Math.round(a.t*1000)].A-D.curve[0].A;
   for(let el of document.querySelectorAll('#pchoice [data-pos]'))el.classList.toggle('active',Number(el.dataset.pos)===pos);
   const ang=a.theta-lock,co=Math.cos(ang),si=Math.sin(ang);
   for(let {m,n,color,raw,groupId} of parts){
    if((view===19?groupId!==3:groupId>=0&&groupId!==design)||(groupId===-1&&design===2&&['A21','C02','C03'].includes(n.slice(0,3)))){m.visible=false;continue}
    const c=n[0],id=n.slice(0,3),board=/^(B|J|F|T|W)/.test(n),fixed=c==='A',cell=c==='0',pad=c==='P';
    const hostPart=/^M[78]/.test(n),fixture=id==='V20';
    const opacity=(c==='M'||c==='Q')?(stack&&!(hostPart&&view===22)?(view===13?.10:1):0):c==='V'?(fixture?(view===24?1:0):view===13?(id==='V10'?.70:1):0):([
     ()=>cell?.105:fixed?.12:id==='B01'?.42:1,()=>1,
     ()=>pad||c==='J'||id==='B_J'||id==='F01'?1:0,
     ()=>board&&!/^B0/.test(n)?1:0,
     ()=>board?1:0,
     ()=>/^(R|K|X|L|C|H1|A1[234])/.test(n)?1:id==='01_'?.22:0,
     ()=>/^(E9|H9|A9)/.test(n)?1:cell?.18:0,
     ()=>id==='A01'?.4:1,()=>id==='X01'?1:id==='01_'?.38:0,()=>1,()=>1,()=>board?1:0,()=>1,()=>board?1:fixed?.08:cell?.05:0,()=>1,()=>1,()=>cell||pad?0:1,()=>/^A(17|19)/.test(n)?1:0,()=>/^A(17|19)/.test(n)?1:0,()=>1,()=>c==='J'||id==='B07'||id==='B08'||id==='B09'||id==='B05'?1:0,()=>id==='X01'?1:0,()=>1,()=>1,()=>1,()=>0
    ])[view]();
    m.visible=opacity>0;if(!m.visible)continue;
    let mat=m.material,alpha=opacity;
    if(id==='A17'||id==='A19'){
     mat.clippingPlanes=view===17?[cutSide]:null;
     for(let l of m.children)l.material.clippingPlanes=mat.clippingPlanes
    }
    if(view===19&&c==='J')mat.color.set(n.endsWith('tip')?0xffd167:0xc47c35);else if(view===8&&id==='01_')mat.color.set(0x99b5be);else if(view===2&&c==='J')mat.color.set(n.endsWith('tip')?0xffce6b:(/^J0[13]/.test(n)?0xd58a27:/^J0[24]/.test(n)?0x089b94:0x616bb1));else mat.color.set(color);
    if(stack&&id==='03_')mat.color.set(0x246966);
    if(view===10&&id==='A21')alpha=.55;
    if(view===0&&id==='B07')alpha=.32; if(view===20&&id==='B05')alpha=.14; if(view===17&&id==='A17')mat.color.set(0x6197a4); if(view===0&&(id==='B05'||id==='B06'))alpha=.09;
    if(view===0&&id==='A21')alpha=.15;
    if(view===13&&id==='F01')alpha=.34; if(view===4&&id==='F01')alpha=.26;
    if(view===0&&c==='W')alpha=.19;
    if(view===0&&id==='B01')alpha=.15;
    if(view===0&&id==='F01')alpha=.17;
    if(view===0&&id==='X01')alpha=.40;
    if(view===5&&id==='X01')alpha=.45;
    if(id==='B04'||id==='F01')alpha*=view===4?.60:.63;
    if((view===0||view===7)&&id==='B04')alpha=.10;
    if(c==='W'&&selected&&descriptions[n.slice(1)][1]!==descriptions[selected][1])alpha=.1;
    if(m.children.length)m.children[0].material.opacity=(view===8?.65:alpha<.30?.06:.22);
    mat.transparent=alpha<1;mat.opacity=alpha;mat.depthWrite=alpha===1;
    m.position.set(0,0,0);
    if(cell||pad)m.position.z=a.e;if(view===19&&c==='F')m.position.y=-a.t;
    if(c==='C')m.position.z=a.b;
    if(c==='B'||c==='J')m.position.y=-a.t;
    if(c==='X'||c==='L')m.position.set(c==='X'?a.x:0,-a.q,a.g);
    if(c==='R'){m.rotation.y=-ang;m.position.set(16.2-16.2*co+24*si,0,24-16.2*si-24*co)}
    if(c==='E')m.position.z=a.stroke;
    if(id==='H91'||id==='H12'){let tail=id==='H91';m.scale.z=1-(tail?a.stroke/17.30:a.b/23.5);m.position.z=(tail?62.3:71)*(1-m.scale.z)}
    if(id==='H11'){m.scale.x=1-a.x/9.6;m.position.set(15.1*(1-m.scale.x),-a.q,a.g)}
    if(c==='J'&&n.endsWith('tip'))m.position.y+=Math.min(a.t,.24);
    if(raw&&c!=='J'&&view!==19){
     const attr=m.geometry.attributes.position,v=attr.array;
     for(let i=0;i<v.length;i+=3){
      const y=raw[i+1],z=raw[i+2];
      if(c==='K')v[i]=raw[i]-ang*13.5*clamp((z-29.6)/7.9)**2;
      else v[i+1]=y-a.t*wt(z)-bow(z,deltaBow);
     }
     attr.needsUpdate=true
    }
    if(stack&&!'MQV'.includes(c))m.position.y+=27*level;
    if(fixture){m.position.z=a.b-(a.s<640?Math.min(4,(640-a.s)*.1):a.s>935?Math.min(4,(a.s-935)*.1):0);m.position.y+=27*level}
    if(view===23){
        if(id==='M80')m.position.z+=10;
        if(id==='M81')m.position.z+=20;
    }
    if(view===15){
      if(id==='M70')m.position.z-=22;
      if(id==='M80')m.position.z+=16;
      if(id==='M81')m.position.z+=29;
    }
    if(view===7){
      let d=cell||pad?20:c==='E'||id==='H91'?33:fixed?0:board?-34:/[XL]/.test(c)?-21:-10;
      if(id==='A01')d=9;if(id==='A17')d=-8;if(id==='A19')m.position.z+=10;if(id==='B01')d-=5;if(id==='B05'||id==='B06')d+=5;if(id==='03_'||id==='04_')m.position.z-=id==='03_'?14:7;
      m.position.y+=d
    }
   }
   render()
 };
 choose=j=>{
  renderer.localClippingEnabled=j===17;
  view=j;putLayers();$('pchoice').style.display=[8,10,19,20,21,24].includes(j)?'flex':'none';if(j>=16&&j<=18){pause();set(1000)}else if(pos===1000&&j!==16)set(620);btns.forEach((b,i)=>b.classList.toggle('active',i===j));$('hint').textContent=desc[j];
  const [eye,up,center]=mode[j];cam.zoom=1;cam.up.fromArray(up);ctrl.target.fromArray(center);ctrl.target.z+=off(current);
  if(view===10||view===24){ctrl.target.set(design===2?19.4062:0,(design===2?-9.156:-13.75)+level*27,view===24?-4:1)}
  if(design!==0&&[9,1,22,25].includes(view))cam.zoom=1.06;
  if(design!==0&&[14,23].includes(view))cam.zoom=1.20;
   if(view===13&&design===2)ctrl.target.set(0,-.6,38);if(view===15)cam.zoom=1.04;
  if(view===12&&design!==0)cam.zoom=1.19;
  if(view===16&&design!==0)cam.zoom=1.10;
  
  cam.position.copy(ctrl.target).add(new THREE.Vector3(...eye).normalize().multiplyScalar(170));
  cam.lookAt(ctrl.target);cam.updateProjectionMatrix();ctrl.update();resize();paint(current)
 };
 backFromWell=()=>{if(view>=16&&view<=18)choose(9)};
 for(let el of document.querySelectorAll('#pchoice [data-pos]'))el.onclick=()=>{pause();set(el.dataset.pos)};
 $('pslow').onclick=()=>view===24?play(620,929,8500):play(465,850,10500);
 btns.forEach((el,j)=>el.onclick=()=>{if(j<16&&view>=16)set(620);choose(j);const hash=['mechanism','unit','pins','circuit','tail','cam','eject','explode','lock',['hub','solo','slim'][design],'button','plate','front','route','base','assembly','empty','liner','well','probe','block','hook','insert','mount','flush','case'][j];history.replaceState(null,'','#'+hash)});$('reset').onclick=()=>choose(view);
 const ray=new THREE.Raycaster();let down;
 renderer.domElement.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY]);
 renderer.domElement.addEventListener('pointerup',e=>{
  if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5||![9,10,12,22].includes(view))return;
  let rect=renderer.domElement.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2((e.clientX-rect.left)*2/rect.width-1,1-(e.clientY-rect.top)*2/rect.height),cam);
  let first=ray.intersectObjects(scene.children,true).find(h=>h.object.isMesh&&h.object.visible&&h.object.parent.visible);
  if(first&&/^C03/.test(first.object.name)){let lev=design?0:Math.round((first.point.y+13.75)/27);if(Math.abs(lev)<=1){level=lev;choose(view);play(620,924,4600)}}
 });
 ctrl.addEventListener('change',render);new ResizeObserver(resize).observe(host);
 const jumps={mechanism:0,circuit:3,eject:6,pins:2,tail:4,lock:8,explode:7,cam:5,stack:9,button:10,plate:11,front:12,route:13,base:14,unit:1,assembly:15,empty:16,liner:17,well:18,probe:19,block:20,hook:21,insert:22,mount:23,flush:24,case:25,hub:9,solo:9,slim:9};
 const variants=[...$('versions').querySelectorAll('button')];
 function select(k,j=9){
   pause();design=k;level=0;
   $('insertfile').href=['G4_HUB_INSERT.step','G4_SOLO_INSERT.step','G4_SLIM_INSERT.step'][k];$('insertfile').textContent='独立组件 STEP';
   btns[9].textContent=['三槽总装','单槽总装','薄型总装'][k];variants.forEach((b,i)=>b.classList.toggle('active',i===k));
   $('layers').style.display=k?'none':'flex';
   const details=[['81.5 × 48.6 × 80.4','三槽总成','10 × 3.1','顶部居中','27.00','槽距','G4_HUB'],['27.5 × 48.6 × 80.4','单槽总成','10 × 3.1','顶部居中','3.50','主板区高度','G4_SOLO'],['23.41 × 48.6 × 80.4','薄型单槽','10.00','顶部斜键','3.50','主板区高度','G4_SLIM']][k];
   $('metrics').innerHTML=[[details[1],details[0],'含主机示例上下板'],['模块厚向',k===0?'81.50':k===1?'27.50':'22.86','不含主机'],['上框厚度','1.00','端片与按键齐平'],[details[3],details[2],details[5]+' '+details[4]]].map(([l,n,r])=>'<div><small>'+l+'　/　'+r+'</small><b>'+n+' <i>mm</i></b></div>').join('');
   $('stepfile').href=details[6]+'.step';$('stepfile').textContent=details[1]+' STEP ↗';
   desc[9]=k===0?'选择左、中、右槽，或点击橙色顶键弹出。':k===1?'单槽独立底座。顶键居中，沿竖直方向按下。':'薄型单槽。模块厚 22.86 mm，主机上框局部外包 0.55 mm。';
   desc[12]=k?'从上方观察端盖与按键的间距。':'顶视图。青色端盖为当前槽，三颗按键各自独立。';
   desc[10]=k===2?'顶面斜键与电池齐平。按键与横梁一体成形。':'顶键与横梁一体成形，锁定后与端片齐平。';
   set(620);choose(j)
 }
 variants.forEach((b,i)=>b.onclick=()=>{history.replaceState(null,'','#'+['hub','solo','slim'][i]);select(i,[16,17,18,22,23,24,25].includes(view)?view:9)});
 function jump(){const key=location.hash.slice(1);if(['solo','slim','hub'].includes(key))select(['hub','solo','slim'].indexOf(key));else if(key in jumps)choose(jumps[key])}
 select(0,jumps[location.hash.slice(1)]??9);jump();window.ready=true;window.addEventListener('hashchange',jump)

}
try{visual()}catch(error){$('hint').textContent='三维需要 WebGL 2。仍可拖动时间轴查看右侧剖面。';set(620);console.error(error);window.ready=false}



function calc(){
 const t=Number($('stroke').value)/1000;
 const fit=D.fit,V=($('limits').checked?fit.loose:fit.vals);
 const rows=fit.cases.map(([l,g,ii],i)=>{
   if(i===1)g=.745-t;if(i===2)g=t-.400;
   let tol=ii.reduce((o,n)=>o+V[n],0),left=g-tol;
   return '<tr><td>'+l+'</td><td>'+g.toFixed(3)+'</td><td>'+tol.toFixed(3)+'</td><td class="'+(left<.00005?'ng':'ok')+'">'+left.toFixed(3)+'</td></tr>'
 });
 $('limitsBody').innerHTML=rows.join('');
 $('val').textContent=t.toFixed(3)+' mm';
 $('risk').textContent=$('limits').checked?'宽松来料会造成擦针或无法可靠接触，必须筛选并复测。':'精配预算仍要求控制板翘、导向间隙和装针后高度。';
}
$('stroke').oninput=calc;$('limits').onchange=calc;$('nom').onclick=()=>{$('stroke').value=580;$('limits').checked=false;calc()};calc();


let useLocal=true;
function dropDemo(){
 const a=+$('amps').value; $('ampsread').textContent=a.toFixed(1)+' A';
 $('local').classList.toggle('active',useLocal);$('far').classList.toggle('active',!useLocal);
 $('take').setAttribute('cx',useLocal?330:68);
 $('senseplus').setAttribute('d',useLocal?'M330 60V117H115':'M68 60V101');
 $('taptext').textContent=useLocal?'T01 本地取样':'从供电线起点取样';
 $('bracket').setAttribute('d',useLocal?'M305 210v8H410v-8':'M68 210v8H410v-8');
 $('bracketText').setAttribute('x',useLocal?358:239);
 $('bracketText').textContent=useLocal?'测针及接触':'测针及接触，含 FPC 主线';
 const p=8.14322,n=5.67956;
 $('drops').innerHTML=[['正极',p],['负极',n],['合计',p+n]].map(([label,r])=>'<tr><td>'+label+'</td><td>'+r.toFixed(3)+' mΩ</td><td>'+(a*r).toFixed(2)+' mV</td></tr>').join('');
 $('sensewhy').textContent=useLocal?'取压线接在载流针焊盘上，避开两条载流线约 '+(a*(p+n)).toFixed(2)+' mV 的压降。只测电池电压可直接读 T03 与 T04。':'从主板端代替焊盘取压，正极测值多约 '+(a*p).toFixed(2)+' mV，负极多约 '+(a*n).toFixed(2)+' mV。两极相加会把约 13.823 mΩ 主线电阻计入。';
}
$('far').onclick=()=>{useLocal=false;dropDemo()};$('local').onclick=()=>{useLocal=true;dropDemo()};$('amps').oninput=dropDemo;dropDemo();
