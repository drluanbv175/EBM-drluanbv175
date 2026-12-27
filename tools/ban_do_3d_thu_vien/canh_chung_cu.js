/* Cảnh 3D của bản đồ hệ chứng cứ. Nhúng vào ban_do_3d_chung_cu.mau.html; dùng chung CT, M, D, chon, TT, tt, veNut, di với khuôn trang.
   Ba dãy là ba chặng, tám phòng, mỗi phòng một agent. Điều phối tổng ở sảnh đi giao việc từng phòng, nhận kết quả rồi báo bác sĩ (áo trắng).
   Khi có việc thật thì cảnh đi theo sự kiện máy chủ gửi về. */
const T=THREE,X0=-25.4,X1=13.2,Z0=-15,Z1=16,san=$('san'),nhanEl=$('nhan'),CHU='"Noto Serif","Times New Roman",Times,serif';
const MAU={khan:'#c8412c',can_quyet:'#e0a030',cho_bac_si:'#f1dca6',con_viec:'#2f73c4',so_cu:'#8f98a6',khong_do:'#ffffff',dat:'#2f8a63'},TOI=['cho_bac_si','khong_do','can_quyet'];
const AO={nguoi:'#fbfaf5',dp:'#1f3d73',0:'#1f7fa3',1:'#a86a16',2:'#2c7d56'},SAN=['#cfe0ec','#efe2c2','#cfe5d6'],CHAM={nguoi:'#0a2148',dp:'#1f3d73',0:'#2a9cc4',1:'#e0a030',2:'#2f8a63'};
const canh=new T.Scene();canh.background=new T.Color('#e6eef2');
let maVe;try{maVe=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch{san.classList.add('hong');throw Error('Trình duyệt không mở được WebGL')}
maVe.setPixelRatio(Math.min(2,devicePixelRatio));maVe.shadowMap.enabled=true;maVe.shadowMap.type=T.PCFShadowMap;maVe.outputColorSpace=T.SRGBColorSpace;san.prepend(maVe.domElement);
const cv=maVe.domElement;cv.tabIndex=0;cv.setAttribute('role','application');cv.setAttribute('aria-label','Văn phòng 3D: phím trái, phải đi qua các phòng; Esc về toàn cảnh. Nội dung đầy đủ ở khung bên.');
const may=new T.PerspectiveCamera(28,1,1,300),dk=new T.OrbitControls(may,cv);Object.assign(dk,{enableDamping:true,dampingFactor:.12,minPolarAngle:.2,maxPolarAngle:1.15,minAzimuthAngle:-1,maxAzimuthAngle:1,minDistance:14,maxDistance:190,zoomToCursor:true});
canh.add(new T.HemisphereLight('#ffffff','#b9c6c4',2.2));const den=new T.DirectionalLight('#fff6e8',2);den.position.set(-18,36,20);den.castShadow=true;den.shadow.mapSize.set(2048,2048);Object.assign(den.shadow.camera,{left:-36,right:34,top:28,bottom:-28,near:1,far:100});den.shadow.bias=-.0006;den.shadow.normalBias=.04;canh.add(den);

/* ── Đồ đạc tĩnh gộp một lưới ── */
const tinh=[],to=(g,m)=>{g=g.index?g.toNonIndexed():g;const c=new T.Color(m),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
const hop=(x,y,z,w,h,d,m,ds=tinh,q=0)=>{const g=new T.BoxGeometry(w,h,d);g.rotateY(q);g.translate(x,y+h/2,z);ds.push(to(g,m))},tru=(x,y,z,a,b,h,m,ds=tinh)=>{const g=new T.CylinderGeometry(a,b,h,20);g.translate(x,y+h/2,z);ds.push(to(g,m))},qua=(x,y,z,r,m,ds=tinh,k=1)=>{const g=new T.IcosahedronGeometry(r,2);g.scale(1,k,1);g.translate(x,y,z);ds.push(to(g,m))},cap=(r,l,m,x,y,z,ds)=>{const g=new T.CapsuleGeometry(r,l,4,10);g.translate(x,y,z);ds.push(to(g,m))},gop=ds=>T.mergeGeometries(ds);
const O=.4,CX=Math.ceil((X1-X0)/O),CZ=Math.ceil((Z1-Z0)/O),chan=new Uint8Array(CX*CZ),ban_=(x,z,w,d)=>{for(let i=Math.floor((x-w/2-X0)/O);i<=Math.floor((x+w/2-X0)/O);i++)for(let k=Math.floor((z-d/2-Z0)/O);k<=Math.floor((z+d/2-Z0)/O);k++)if(i>=0&&k>=0&&i<CX&&k<CZ)chan[k*CX+i]=1};
const anh=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t._g=c.getContext('2d');return t},tam=(w,h,t,x,y,z,rx,trong)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:!!trong,depthWrite:!trong}));m.position.set(x,y,z);m.rotation.x=rx;canh.add(m);return m};
{const s=new T.Mesh(new T.PlaneGeometry(X1-X0,Z1-Z0),new T.MeshLambertMaterial({color:'#dfe7e6'}));s.rotation.x=-Math.PI/2;s.position.set((X0+X1)/2,0,(Z0+Z1)/2);s.receiveShadow=true;canh.add(s);hop((X0+X1)/2,-.6,(Z0+Z1)/2,X1-X0+.6,.58,Z1-Z0+.6,'#a9b8bb')}
const ghe=(x,z)=>{hop(x,.5,z,.72,.12,.7,'#2a2d34');hop(x,.72,z-.36,.68,.9,.1,'#2a2d34');tru(x,.05,z,.05,.05,.45,'#555b66');tru(x,.02,z,.34,.38,.06,'#3a3e47')};
const ban=(x,z,go)=>{hop(x,.98,z,1.95,.1,1,go?'#8a6a4b':'#f5f3ee');hop(x-.75,0,z,.4,.98,.85,go?'#77583b':'#e4e6e3');hop(x+.88,0,z,.08,.98,.85,go?'#77583b':'#bfc3c8');if(go){hop(x-.2,1.08,z,.42,.03,.55,'#fff');tru(x+.5,1.08,z,.08,.08,.18,'#c4473c')}else{hop(x+.05,1.22,z+.12,.86,.52,.06,'#15181e');hop(x+.05,1.07,z+.12,.08,.2,.06,'#9aa1ab');hop(x+.05,1.07,z-.25,.5,.02,.17,'#d5d8dd')}ghe(x,z-.95);ban_(x,z,1.8,.7)};
const cay=(x,z)=>{tru(x,0,z,.4,.3,.7,'#f4f1ea');for(const[a,b,c,r]of[[0,1.55,0,.52],[.3,1.25,.15,.38],[-.28,1.3,-.12,.4]])qua(x+a,b,z+c,r,r>.4?'#3f8a45':'#55a257');ban_(x,z,.8,.8)};

/* ── Người ── */
const NG={},DS=[],mNg=new T.MeshLambertMaterial({vertexColors:true}),DA=['#efc4a0','#e3b088','#f3cfae'],TOC=['#2b1d17','#1d1a1c','#4a3022'];
function nguoi(id,x,z,ph,phong){const so=DS.length,ao=AO[ph],da=DA[so%3],tc=TOC[(so*7)%3],g=new T.Group(),th=[],L=(m,c)=>{const k=new T.Mesh(gop(m),mNg);k.castShadow=true;c.add(k)},tay=[],cg=[];
{const b=new T.CapsuleGeometry(.24,.42,6,14);b.scale(1.08,1,.72);b.translate(0,1.3,0);th.push(to(b,ao))}cap(.08,.06,da,0,1.7,0,th);qua(0,1.96,0,.2,da,th,1.12);qua(0,2.05,-.045,.215,tc,th,.92);if(so%2)qua(0,1.98,-.2,.13,tc,th,1.5);hop(0,1,0,.42,.12,.28,'#20242e',th);if(ph==='nguoi'){hop(0,.62,-.02,.5,.42,.34,ao,th);hop(0,1.42,.17,.1,.34,.02,'#2f73c4',th)}
L(th,g);for(const s of[-1,1]){const v=new T.Group();v.position.set(s*.32,1.56,0);const m=[],n=[],kh=new T.Group();cap(.075,.28,ao,0,-.2,0,m);L(m,v);kh.position.y=-.4;cap(.06,.24,da,0,-.16,0,n);L(n,kh);v.add(kh);g.add(v);tay.push([v,kh]);
{const c=new T.Group(),g2=new T.Group(),d=[],e=[];c.position.set(s*.13,.98,0);cap(.095,.3,'#20242e',0,-.22,0,d);L(d,c);g2.position.y=-.46;cap(.08,.28,'#20242e',0,-.2,0,e);hop(0,-.5,.07,.15,.1,.3,'#101216',e);L(e,g2);c.add(g2);g.add(c);cg.push([c,g2])}}
const hs=new T.Mesh(new T.BoxGeometry(.46,.06,.34),new T.MeshLambertMaterial({color:'#f7c948'}));hs.position.set(.12,1.3,.46);hs.rotation.x=.35;hs.visible=false;g.add(hs);
const chup=new T.Mesh(new T.CylinderGeometry(.6,.6,2.4),new T.MeshBasicMaterial({visible:false}));chup.position.y=1.2;chup.userData.id=id;g.add(chup);g.scale.setScalar(1.12);canh.add(g);
const p=NG[id]={id,g,tay,chan:cg,hs,chup,nha:[x,z],ph,phong,so,buoc:0,noi:''};DS.push(p);veCho(p);return p}
const veCho=p=>{p.g.position.set(p.nha[0],0,p.nha[1]);p.g.rotation.y=0;Object.assign(p,{ngoi:1,go:0,di:0,noi:'',xong:false,noiChuyen:0,treo:0,o:'nha'});p.hs.visible=false;dang(p,0)};
function dang(p,t){const n=p.ngoi,b=p.di?Math.sin(p.buoc):0;p.g.position.y=-.3*n+(p.di?Math.abs(Math.cos(p.buoc))*.04:0);p.chan.forEach(([a,k],i)=>{const s=(i?-1:1)*b;a.rotation.x=n?-1.5*n:s*.62;k.rotation.x=n?1.5*n:Math.max(0,-s)*.8});
p.tay.forEach(([a,k],i)=>{const s=(i?1:-1)*b,g=p.go?Math.sin(t*9+i*2+p.so)*.07:0;if(p.hs.visible){a.rotation.x=-.55;k.rotation.x=-1.05}else if(n||p.go){a.rotation.x=-.62+g;k.rotation.x=-.75-g}else if(p.noiChuyen){a.rotation.x=i?-.5+Math.sin(t*4)*.2:0;k.rotation.x=i?-1.1:-.1}else{a.rotation.x=s*.55;k.rotation.x=-.25}})}

/* ── Bố trí phòng ── */
const DAY=i=>CT.khau[i].chang,VT=i=>{const c=DAY(i),d=CT.khau.findIndex(k=>k.chang===c);return[i-d,CT.khau.filter(k=>k.chang===c).length]},BUOC=i=>28.8/VT(i)[1],RONG=i=>BUOC(i)-.5,PX=i=>-16+BUOC(i)*(VT(i)[0]+.5),PZ=i=>-9.6+DAY(i)*10.4,cua={},vtBang=i=>[PX(i)+RONG(i)/2-1.5,PZ(i)+2.7];
CT.khau.forEach((k,i)=>{const x=PX(i),z=PZ(i),c=k.chang,R=RONG(i),nen=new T.Mesh(new T.PlaneGeometry(R,7.9),new T.MeshLambertMaterial({color:SAN[c]}));nen.rotation.x=-Math.PI/2;nen.position.set(x,.02,z);nen.receiveShadow=true;canh.add(nen);
hop(x,0,z-3.75,R,1.7,.22,'#f7f7f3');ban_(x,z-3.75,R,.3);for(const s of[-1,1]){hop(x+s*(R/2-.05),0,z-2.3,.12,.95,2.9,'#f7f7f3');ban_(x+s*(R/2-.05),z-2.3,.1,2.8)}
const t=anh(1024,288),m=tam(8.7,2.45,t,x,2.85,z-3.62,-.12);m.userData.id=k.id;cua[k.id]={t,m,x,z,i};hop(x,1.6,z-3.86,8.95,2.7,.14,'#3b4757');
/* kệ công cụ của phòng */hop(x-3.2,0,z-1.05,1.9,1,.8,'#54667a');hop(x-3.2,1,z-1,1.7,.08,.7,'#dfe8f0');hop(x-3.75,1.08,z-1,.4,.34,.4,'#39c5a5');tru(x-2.75,1.08,z-1,.14,.14,.26,'#e0a030');ban_(x-3.2,z-1.05,1.8,.7);ban(x+1.2,z-1.05);nguoi(k.agent,x+1.2,z-2,c,k.id)});
const NHANCHANG=[];
/* băng chuyền mỗi dãy, chừa lối đi giữa các phòng */
for(let r=0;r<CT.chang.length;r++){const d=CT.khau.findIndex(k=>k.chang===r),z=PZ(d)+2.7;CT.khau.forEach((k,i)=>{if(k.chang!==r)return;const x=PX(i),L=RONG(i)-1.9;hop(x,.42,z,L,.16,.95,'#46525f');hop(x,.58,z,L-.2,.03,.74,'#6e7d8c');for(const s of[-1,1])hop(x+s*(L/2-.5),0,z,.16,.44,.7,'#8a98a6');ban_(x,z,L-.3,.6)});
const t=anh(1024,120),g=t._g;g.font='600 66px '+CHU;g.fillStyle='rgba(10,33,72,.75)';g.fillText(`Chặng ${r+1}. ${CT.chang[r]}`,6,82);NHANCHANG.push(tam(9.4,1.1,t,r?-11:.6,.05,z+1.65,-Math.PI/2,true))}
/* sảnh: điều phối tổng và bàn bác sĩ */
const TONG=CT.dieu_phoi;{const x=-20.9,n=new T.Mesh(new T.PlaneGeometry(7.4,25.6),new T.MeshLambertMaterial({color:'#dcdfe6'}));n.rotation.x=-Math.PI/2;n.position.set(x,.02,-.6);canh.add(n);
[[TONG,-7.4,'dp','Nhận việc, giao việc, chịu trách nhiệm'],['bac-si',4.6,'nguoi','Bác sĩ xác thực']].forEach(([id,z,ph,chu])=>{ban(x,z,ph==='nguoi');nguoi(id,x,z-.95,ph,'sanh');const t=anh(1024,120),g=t._g;let c=78;g.textAlign='center';g.fillStyle='rgba(10,33,72,.75)';do g.font=`600 ${c-=4}px `+CHU;while(g.measureText(chu).width>1000);g.fillText(chu,512,84);tam(7,.82,t,x,.05,z+3.1,-Math.PI/2,true)});
cay(-24,-12.6);cay(-17.9,8);cay(-24,14);cay(12.2,15)}
{const m=new T.Mesh(gop(tinh),new T.MeshLambertMaterial({vertexColors:true}));m.castShadow=m.receiveShadow=true;canh.add(m)}
/* hồ sơ đi trên băng chuyền */
const the={g:new T.Group()};{const m=new T.Mesh(new T.BoxGeometry(.95,.1,.66),new T.MeshLambertMaterial({color:'#f7c948'})),n=new T.Mesh(new T.BoxGeometry(.7,.02,.44),new T.MeshLambertMaterial({color:'#fff'}));n.position.y=.06;m.castShadow=true;the.g.add(m,n);the.g.visible=false;canh.add(the.g)}

const ngat=(g,s,w)=>{const r=[''];for(const t of String(s).split(' ')){const u=(r[r.length-1]+' '+t).trim();g.measureText(u).width<=w?r[r.length-1]=u:r.push(t)}return r};
/* biển của khâu: tên bên trái, số thật bên phải */
const MB={on:'con_viec',luu_y:'can_quyet',chan:'khan',chua_biet:'khong_do'};
function veBien(){veSoi();CT.khau.forEach((k,i)=>{const c=cua[k.id],g=c.t._g,v=D.khau[k.id],bc=bCua(k.id),s=bc?MB[bc.tt]:v.tt,toi=TOI.includes(s),mc=toi?'#14233d':'#fff';g.clearRect(0,0,1024,288);g.fillStyle=MAU[s];g.fillRect(0,0,1024,288);if(s==='khong_do'){g.strokeStyle='#14233d';g.lineWidth=8;g.setLineDash([26,18]);g.strokeRect(8,8,1008,272);g.setLineDash([])}
if(bc){g.fillStyle=mc;g.textAlign='left';g.beginPath();g.arc(66,70,46,0,7);g.fillStyle=toi?'#14233d':'#fff';g.fill();g.fillStyle=toi?'#fff':'#14233d';g.textAlign='center';g.font='700 62px '+CHU;g.fillText(i+1,66,92);g.textAlign='left';g.fillStyle=mc;let a=58,q;do{g.font=`400 ${a-=2}px `+CHU;q=ngat(g,bc.hoi,860)}while(q.length>2);q.forEach((d,j)=>g.fillText(d,132,62+j*50));let z=100,r;do{g.font=`700 ${z-=4}px `+CHU;r=ngat(g,bc.dap,960)}while(r.length>(q.length>1?1:2)&&z>44||r.some(d=>g.measureText(d).width>965)&&z>30);r.slice(0,2).forEach((d,j)=>g.fillText(d,34,(r.length>1?178:q.length>1?218:196)+j*z*1.05));c.t.needsUpdate=true;return}
g.fillStyle=mc;g.textAlign='left';g.font='700 68px '+CHU;ngat(g,`${i+1}. ${k.ten}`,600).slice(0,2).forEach((d,j)=>g.fillText(d,34,88+j*72));g.font='400 44px '+CHU;g.fillText(TT[s],34,252);
const o=v.do[0];if(!o.trong&&!o.an_so){g.textAlign='right';const t=soDo(o);let c=104;do g.font=`700 ${c-=4}px `+CHU;while(g.measureText(t).width>350);g.fillText(t,990,146)}c.t.needsUpdate=true})}

/* sợi chỉ của mạch: nối tám biển theo thứ tự suy nghĩ, đoạn đã đi thì đậm */
const SOI=[],soiM=[new T.MeshBasicMaterial({color:'#0a2148',transparent:true,opacity:.2,depthTest:false}),new T.MeshBasicMaterial({color:'#0a2148',depthTest:false})];let toiBuoc=-1;
/* một mũi tên: thân và đầu nằm dọc trục z của nhóm, nhóm quay về phía đích */
const muiTen=(A,B,r=.11)=>{const l=A.distanceTo(B),m=new T.Group(),mui=Math.min(r*6.5,l*.7),ong=(a,b,h,z)=>{const g=new T.CylinderGeometry(a,b,h,12);g.rotateX(Math.PI/2);const x=new T.Mesh(g,soiM[0]);x.position.z=z;x.renderOrder=5;m.add(x)};if(l>mui)ong(r,r,l-mui,(l-mui)/2);ong(0,r*3.2,mui,l-mui/2);m.position.copy(A);canh.add(m);m.lookAt(B);return m},V3=(x,y,z)=>new T.Vector3(x,y,z);
CT.khau.slice(1).forEach((k,n)=>{const a=cua[CT.khau[n].id],b=cua[k.id];SOI.push(a.z===b.z?muiTen(V3(a.x+4.45,2.9,a.z-3.5),V3(b.x-4.45,2.9,b.z-3.5)):muiTen(V3(a.x-2,1.5,a.z-3.5),V3(b.x+(b.x<a.x?2.5:0),4.35,b.z-3.6)))});
/* đường khép kín trên sàn: từ phòng cuối vòng qua sảnh về phòng đầu */
const VE=[],veChu=anh(1400,110);{const n=CT.khau.length-1,z=15.45,x=-16.6,z1=PZ(0)-1.2;VE.push(muiTen(V3(PX(n),.1,PZ(n)+3.2),V3(PX(n),.1,z),.09),muiTen(V3(PX(n),.1,z),V3(x,.1,z),.09),muiTen(V3(x,.1,z),V3(x,.1,z1),.09),muiTen(V3(x,.1,z1),V3(PX(0)-4.5,.1,z1),.09));VE.forEach(m=>m.children.forEach(c=>c.material=new T.MeshBasicMaterial({color:'#0a2148'})));const g=veChu._g;g.font='600 60px '+CHU;g.fillStyle='#0a2148';g.fillText('Có điều mới thì quay lại bước 1',20,74);VE.push(tam(12.5,.98,veChu,-3,.06,14.55,-Math.PI/2,true))}
function veSoi(){VE.forEach(m=>m.visible=!!BC());NHANCHANG.forEach(m=>m.visible=!BC());SOI.forEach((m,n)=>{m.visible=!!BC();m.children.forEach(x=>x.material=soiM[+(n<toiBuoc)])})}

/* ── Tìm đường ── */
const o_=(x,z)=>[Math.max(0,Math.min(CX-1,Math.floor((x-X0)/O))),Math.max(0,Math.min(CZ-1,Math.floor((z-Z0)/O)))],t_=(i,k)=>[(i+.5)*O+X0,(k+.5)*O+Z0];
const gan=(x,z)=>{const[i,k]=o_(x,z);for(let r=0;r<9;r++)for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++)if(Math.max(Math.abs(a),Math.abs(b))===r){const u=i+a,v=k+b;if(u>=0&&v>=0&&u<CX&&v<CZ&&!chan[v*CX+u])return[u,v]}return[i,k]};
const thong=(a,b)=>{const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.15);for(let i=0;i<=n;i++){const x=a[0]+(b[0]-a[0])*i/n,z=a[1]+(b[1]-a[1])*i/n;for(const[u,v]of[[.2,0],[-.2,0],[0,.2],[0,-.2]]){const[p,q]=o_(x+u,z+v);if(chan[q*CX+p])return false}}return true};
function duong(a,b){const s=gan(...a),e=gan(...b),tu=new Int32Array(CX*CZ).fill(-1),h=[s[1]*CX+s[0]],d=e[1]*CX+e[0];tu[h[0]]=h[0];for(let i=0;i<h.length&&tu[d]<0;i++){const u=h[i],x=u%CX,y=u/CX|0;for(const[p,q]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const m=x+p,n=y+q,w=n*CX+m;if(m<0||n<0||m>=CX||n>=CZ||tu[w]>=0||chan[w]||(p&&q&&(chan[y*CX+m]||chan[n*CX+x])))continue;tu[w]=u;h.push(w)}}
if(tu[d]<0)return[b];const r=[];for(let u=d;u!==tu[u];u=tu[u])r.unshift(t_(u%CX,u/CX|0));const g=[a,...r,b],k=[];let i=0;while(i<g.length-1){let j=Math.min(g.length-1,i+60);while(j>i+1&&!thong(g[i],g[j]))j--;k.push(g[j]);i=j}return k}

/* ── Động tác ── */
function*nghi(s){while(s>0)s-=yield}
function*xoay(p,q){for(;;){const d=((q-p.g.rotation.y+Math.PI*3)%(Math.PI*2))-Math.PI,t=yield;if(Math.abs(d)<.06){p.g.rotation.y=q;return}p.g.rotation.y+=Math.sign(d)*Math.min(Math.abs(d),t*9)}}
function*di_(p,x,z){p.go=0;while(p.ngoi>0)p.ngoi=Math.max(0,p.ngoi-(yield)*4);p.o='';p.di=1;for(const[u,v]of duong([p.g.position.x,p.g.position.z],[x,z]))for(;;){const a=u-p.g.position.x,b=v-p.g.position.z,l=Math.hypot(a,b),t=yield;if(l<.06)break;const q=Math.atan2(a,b),d=((q-p.g.rotation.y+Math.PI*3)%(Math.PI*2))-Math.PI;p.g.rotation.y+=d*Math.min(1,t*10);const s=Math.min(l,t*5.2);p.g.position.x+=a/l*s;p.g.position.z+=b/l*s;p.buoc+=s*3.1}p.di=0}
function*toi(p,q){if(p.o===q.id)return;const[x,z]=q.o==='nha'?q.nha:[q.g.position.x,q.g.position.z];yield*di_(p,x+.3,z+1.95);p.o=q.id;yield*xoay(p,Math.PI)}
function*ve(p){if(p.o==='nha')return;p.noi='';yield*di_(p,...p.nha);yield*xoay(p,0);while(p.ngoi<1)p.ngoi=Math.min(1,p.ngoi+(yield)*4);p.g.position.set(p.nha[0],0,p.nha[1]);p.o='nha'}
function*cung(...g){g=g.map(x=>(x.next(),x));while(g.length){const t=yield;g=g.filter(x=>!x.next(t).done)}}
function*trao(a,s=.9){a.noiChuyen=1;yield*nghi(s);a.noiChuyen=0}
function*theDi(i,j){const[x,z]=i<0?[-14.5,PZ(0)+2.7]:vtBang(i),[u,v]=vtBang(j),b=the.g;b.visible=true;const doan=i>=0&&DAY(i)!==DAY(j);if(doan||i<0)b.position.set(doan?-14.5:x,.68,v);else b.position.set(x,.68,z);for(;;){const d=PX(j)-b.position.x,t=yield;if(Math.abs(d)<.08)break;b.position.x+=Math.sign(d)*Math.min(Math.abs(d),t*4.5)}}
/* một phòng: điều phối tổng tới giao, agent của phòng làm trọn, trả kết quả; cuối dây chuyền điều phối tổng báo bác sĩ */
function*chayKhau(k,truoc){let ke;const c=cua[k.id],P=NG[TONG],A=NG[k.agent];ke=t=>{loiKe=`${c.i+1}. ${k.ten}: ${t}`;veKe()};khauChay=k.id;lien=new Set([TONG,A.id]);
const b=bCua(k.id);if(b){toiBuoc=c.i;veSoi();document.querySelectorAll('.mach>.dang').forEach(e=>e.classList.remove('dang'));const e=$('b-'+k.id);e?.classList.add('dang');if(theoDoi)e?.scrollIntoView({block:'center',behavior:Y.matches?'auto':'smooth'});ke=t=>{loiKe=`${c.i+1}. ${t}`;veKe()}}ke(b?b.hoi:k.y);P.noi=b?'hỏi: '+hanCau(b.hoi):'giao việc: '+k.ten.toLowerCase();P.hs.visible=true;theo=P;yield*cung(toi(P,A),theDi(truoc,c.i));yield*trao(P);P.hs.visible=false;P.noi='';
theo=A;if(b){A.go=1;A.noi='đang tìm câu trả lời';yield*nghi(1.6);A.go=0;A.noi=b.dap;ke(`${b.hoi} ${b.dap}.`);yield*nghi(3);ke(b.vi_vay);yield*nghi(3.6);A.noi='';A.xong=true;return}
for(const v of k.buoc){ke(v);A.noi=v;A.go=1;yield*nghi(2.4);A.go=0}
A.noi='trả kết quả cho '+tenN(TONG);A.hs.visible=true;yield*nghi(1.1);A.hs.visible=false;A.noi='';A.xong=true;
loiKe=`${c.i+1}. ${k.ten}. Số đo thật: ${cauDo(D.khau[k.id])}`;veKe();P.noi='kiểm lại kết quả';yield*nghi(2.2);P.noi=''}
function*chayChuoi(ds){let i=ds[0]?cua[ds[0].id].i-1:-1;for(const k of ds){DS.forEach(p=>p.xong=false);yield*chayKhau(k,i);i=cua[k.id].i}
const P=NG[TONG],B=NG['bac-si'];khauChay=null;theo=P;the.g.visible=false;if(ds.length>1){lien=new Set([TONG,'bac-si']);P.hs.visible=true;P.noi=BC()?D.mach.ket:'thẩm định bảy bước rồi trình một gói';loiKe=BC()?`Trả lời: ${D.mach.ket}. ${D.mach.diem}`:'Điều phối tổng gom kết quả, thẩm định bảy bước, trình bác sĩ một gói';veKe();
yield*toi(P,B);yield*trao(P,1.4);P.hs.visible=false;P.noi='';B.treo=1;yield*nghi(2);B.treo=0}
yield*ve(P);theo=null}

/* ── Việc thật: cảnh đi theo sự kiện máy chủ gửi về ── */
const hangSK=[];let songAi=null,songXong=false;
const nhanLam=(id,chu)=>{const p=NG[id];if(!p)return;p.viecThat=chu;if(!p.di)p.noi=chu;p.go=p.ngoi>.5?1:0;lien.add(id)};
function*chaySong(chinh){const A=NG[chinh];lien=new Set([chinh]);theo=A;nhanLam(chinh,A.viecThat||'đang đọc lời giao');for(;;){const e=hangSK.shift();if(!e){if(songXong)break;yield;continue}const a=NG[e.ai]||A,b=NG[e.den];
if(e.loai==='giao'){if(!b||a===b){nhanLam(a.id,'nhờ trợ lý: '+(e.chu||'việc phụ'));continue}a.go=0;a.noi='giao việc cho '+tenN(b.id);b.xong=false;theo=a;yield*toi(a,b);yield*trao(a);nhanLam(b.id,b.viecThat||e.chu||'nhận việc');yield*ve(a);if(a.viecThat)nhanLam(a.id,'đợi '+tenN(b.id));theo=b}
else if(e.loai==='xong'&&b&&a!==b){a.go=0;a.viecThat='';a.hs.visible=true;a.noi='trả kết quả cho '+tenN(b.id);theo=a;yield*toi(a,b);yield*trao(a,.6);a.hs.visible=false;a.xong=true;yield*ve(a);nhanLam(b.id,'đọc kết quả');theo=b}}
DS.forEach(p=>{p.go=0;p.viecThat='';p.noi=''});A.xong=true;theo=null}
function batDauSong(chinh){datLai();DS.forEach(p=>p.viecThat='');hangSK.length=0;songAi=NG[chinh]?chinh:TONG;songXong=false;loiKe=tenN(songAi)+' đang làm việc bác sĩ giao';veKe();phim=chaySong(songAi);tamDung=false;theoDoi=true;veNut()}
function suKienSong(e){if(e.loai==='lam')nhanLam(NG[e.ai]?e.ai:songAi,e.chu);else if(e.loai!=='noi')hangSK.push(e)}
let phim=null,khauChay=null,lien=new Set(),loiKe='',theo=null,nhanh=1,tamDung=false,theoDoi=false,that={};
const veKe=()=>{const k=$('ke');k.classList.toggle('that',!!songAi);k.textContent=(songAi?'Việc thật. ':BC()?'':'Mô phỏng. ')+(loiKe||(BC()?'Đọc biển từ 1 tới 8: mỗi phòng trả lời một câu hỏi, câu sau dựa vào câu trước':'Bấm một phòng để xem phòng đó làm gì'))};
function datLai(){phim=null;khauChay=null;lien=new Set();theo=null;loiKe='';toiBuoc=-1;veSoi();the.g.visible=false;DS.forEach(veCho);veKe()}
function batDau(id){if(songAi)return;datLai();const k=CT.khau.find(x=>x.id===id);phim=chayChuoi(k?[k]:CT.khau);tamDung=false;veNut()}

/* ── Nhãn: người ngồi yên mang tên dưới bàn để không che biển của khâu; đang làm hay đang đi thì nhãn ở trên đầu ── */
const nh={};for(const p of DS){const e=document.createElement('button');e.className='n';e.tabIndex=-1;e.dataset.di=p.id;e.innerHTML=`<i style="background:${CHAM[p.ph]}"></i><span><b></b><small></small></span>`;e.querySelector('b').textContent=tenN(p.id);nhanEl.append(e);nh[p.id]={e,s:e.querySelector('small'),k:'',w:0,h:0}}
const V=new T.Vector3();let W=1,H=1,ro=null;
function veNhan(){const ds=[],an=n=>{if(n.an!==1){n.e.style.visibility='hidden';n.an=1}};for(const p of DS){const n=nh[p.id],lm=that[p.id]||p.noi;const duoi=!lm&&p.o==='nha';V.set(p.g.position.x,duoi?0:p.ngoi>.5?2.3:2.75,p.g.position.z+(duoi?1.75:0)).project(may);const x=(V.x+1)/2*W,y=(1-V.y)/2*H,u=p.id===chon?0:p.id===ro?1:that[p.id]?2:p.noi?3:p.treo?3:lien.has(p.id)?5:khauChay?99:7,k=lm+'|'+duoi+p.xong+(p.id===chon)+p.treo;
if(n.k!==k){n.k=k;n.s.textContent=lm;n.e.classList.toggle('lam',!!lm);n.e.classList.toggle('duoi',duoi);n.e.classList.toggle('treo',!!p.treo);n.e.classList.toggle('xong',p.xong&&!lm);n.e.classList.toggle('chon',p.id===chon);n.w=0}if(u<99&&V.z<1&&x>-20&&x<W+20&&y>0&&y<H)ds.push([u,x,duoi?y+n.h+9:y,n]);else an(n)}
ds.sort((a,b)=>a[0]-b[0]||b[2]-a[2]);const da=[];for(const[u,x,y,n]of ds){if(!n.w){n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}const cx=Math.max(n.w/2+4,Math.min(W-n.w/2-4,x)),o=[cx-n.w/2-2,y-n.h-9,cx+n.w/2+2,y-6];if(u>1&&da.some(q=>o[0]<q[2]&&o[2]>q[0]&&o[1]<q[3]&&o[3]>q[1])){an(n);continue}da.push(o);if(n.an!==0){n.e.style.visibility='visible';n.an=0}n.e.style.transform=`translate(${Math.round(o[0]+2)}px,${Math.round(o[1])}px)`}}

/* ── Máy ảnh ── */
const GOC={canh:[0,.62],tren:[0,.24]},GIUA=new T.Vector3((X0+X1)/2,0,.6);let bay=null;
const thu=new T.PerspectiveCamera(),goc8=[];for(const x of[X0,X1])for(const z of[Z0,Z1])for(const y of[0,z<0?4:.6])goc8.push(new T.Vector3(x,y,z));
const dat=([a,p],d,r)=>[new T.Vector3(d.x+r*Math.sin(p)*Math.sin(a),d.y+r*Math.cos(p),d.z+r*Math.sin(p)*Math.cos(a)),d.clone()];
/* lùi dần tới khi cả văn phòng nằm trong khung, chừa chỗ cho câu kể và hàng nút */
const xa=(goc=GOC.canh)=>{thu.fov=may.fov;thu.aspect=may.aspect;thu.updateProjectionMatrix();const v=new T.Vector3();for(let r=30;r<185;r+=1.5){const[c,t]=dat(goc,GIUA,r);thu.position.copy(c);thu.lookAt(t);thu.updateMatrixWorld();if(goc8.every(q=>{v.copy(q).project(thu);return Math.abs(v.x)<.985&&v.y<1-104/H&&v.y>-1+118/H}))return r}return 185};
const bayToi=(goc,d,r)=>{const[c,t]=dat(goc,d,r);if(Y.matches){may.position.copy(c);dk.target.copy(t);return}bay={c0:may.position.clone(),t0:dk.target.clone(),c,t,u:0}};
const toanCanh=(g='canh')=>{theoDoi=false;bayToi(GOC[g],GIUA,xa(GOC[g]));veNut()};
const ngam=id=>{const p=NG[id],k=cua[id];if(p||k)bayToi([dk.getAzimuthalAngle(),dk.getPolarAngle()],p?new T.Vector3(p.g.position.x,1,p.g.position.z):new T.Vector3(k.x,1,k.z-.4),Math.min(xa(),W<620?38:30))};
dk.addEventListener('start',()=>{bay=null;if(theoDoi){theoDoi=false;veNut()}});
const tia=new T.Raycaster(),tm=new T.Vector2(),trung=e=>{tm.set(e.offsetX/W*2-1,1-e.offsetY/H*2);tia.setFromCamera(tm,may);return tia.intersectObjects([...DS.map(p=>p.chup),...Object.values(cua).map(k=>k.m)])[0]?.object.userData.id||null};
let an0=null;cv.addEventListener('pointerdown',e=>an0=[e.clientX,e.clientY]);cv.addEventListener('pointerup',e=>{if(an0&&Math.hypot(e.clientX-an0[0],e.clientY-an0[1])<5){const r=trung(e);if(r)di(r)}an0=null});
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const r=trung(e);if(r!==ro){ro=r;cv.style.cursor=r?'pointer':''}});cv.addEventListener('pointerleave',()=>ro=null);
new ResizeObserver(()=>{const dau=W===1;W=san.clientWidth;H=san.clientHeight;maVe.setSize(W,H,false);may.aspect=W/H;may.updateProjectionMatrix();if(dau||!phim&&!chon){const[c,t]=dat(GOC.canh,GIUA,xa());may.position.copy(c);dk.target.copy(t)}for(const k in nh)nh[k].w=0}).observe(san);
let truoc_=0,gio_=0;const dV=new T.Vector3(),buocPhim=t=>{if(phim.next(t).done){if(BC()&&theoDoi)toanCanh();phim=null;theo=null;khauChay=null;veNut();return false}return true};
function khung_(t){const d=Math.min(.05,(t-truoc_)/1000||0);truoc_=t;gio_+=d*nhanh;if(phim&&!tamDung)for(let s=d*nhanh;s>0;s-=.05)if(!buocPhim(Math.min(.05,s)))break;
for(const p of DS){const dong=p.di||p.go||p.noiChuyen||p.hs.visible||that[p.id]||p.ngoi<1;if(that[p.id])p.go=1;if(dong||p._d)dang(p,gio_);p._d=dong}
if(bay){bay.u=Math.min(1,bay.u+d/.8);const k=1-(1-bay.u)**3;may.position.lerpVectors(bay.c0,bay.c,k);dk.target.lerpVectors(bay.t0,bay.t,k);if(bay.u===1)bay=null}
else if(theoDoi&&theo&&!tamDung){dV.set(theo.g.position.x,1,theo.g.position.z-.8).sub(dk.target).multiplyScalar(Math.min(1,d*2.2));dk.target.add(dV);may.position.add(dV);const r=may.position.distanceTo(dk.target),m=Math.min(xaNho(),W<620?38:36);dV.copy(may.position).sub(dk.target).multiplyScalar((m-r)/r*Math.min(1,d*1.5));may.position.add(dV)}
dk.update();maVe.render(canh,may);veNhan();xinKhung()}
let _xa=0,_xk='';const xaNho=()=>{const k=W+'x'+H;if(k!==_xk){_xk=k;_xa=xa()}return _xa};
let choKhung=0;const xinKhung=()=>{if(!document.hidden&&!choKhung)choKhung=requestAnimationFrame(t=>{choKhung=0;khung_(t)})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(choKhung);choKhung=0}else{truoc_=performance.now();xinKhung()}});
/* cho phép thử tua nhanh mô phỏng: ai ra ngoài sàn, ai chưa về chỗ */
globalThis.banDo3D={chay:batDau,tua(giay){let n=0;for(;n<giay&&phim;n+=.05)buocPhim(.05);return{giay:+n.toFixed(1),xong:!phim,ke:loiKe,ngoai:DS.filter(p=>{const{x,z}=p.g.position;return!(x>=X0&&x<=X1&&z>=Z0&&z<=Z1)}).map(p=>p.id),chuaVe:DS.filter(p=>p.o!=='nha').map(p=>p.id)}},ve:()=>({goi:maVe.info.render.calls,tam:maVe.info.render.triangles})};
