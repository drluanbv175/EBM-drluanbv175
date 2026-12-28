/* Cảnh văn phòng 3D của bản đồ hệ nghiên cứu. Nhúng vào ban_do_3d_nghien_cuu.mau.html; dùng chung CT, M, S, sc, tt, ttTen, NGAN, VONG, VG, veVong.
   Bác sĩ 27/12/2026: «Điều phối tổng giải quyết tất cả vấn đề đưa thêm các bàn vào chỉ làm rối bản đồ 3D», rồi «Phản biện sao không còn». Nên
   giữa phòng chỉ có MỘT bàn, của điều phối tổng: người có thẩm quyền ngồi đầu bàn, ba phản biện ngồi đối diện. Quanh phòng là mười một cổng,
   mỗi cổng một agent. Chỉ điều phối tổng đi lại, mang MỘT tập hồ sơ: ra cổng theo làn này, về bàn theo làn kia, khoá xong thì sang cổng kế tiếp.
   Phản biện, thẩm định, trình, khoá đều làm tại bàn đó, KHÔNG dựng thêm bàn. Làn kẻ sàn, sơ đồ vòng và câu kể cùng đọc một biến VG;
   ai trao cho ai đọc từ VONG.TRAO, nhiệm vụ từng cổng đọc từ bảng phân công thật. */
const T=THREE,RX=12.6,Z0=-9.7,Z1=10.8,san=$('san'),nhanEl=$('nhan');
const MAU_TT={da_khoa:'#2f8a63',dat_cho_khoa:'#7fae3e',cho_tham_dinh:'#2f73c4',cho_quyet:'#e0a030',cho_nguoi:'#e0a030',agent_con_viec:'#2f73c4',cho_cong_truoc:'#8f98a6',chua_toi_luot:'#c5ccd6',khong_do:'#ffffff',loi_phan_cong:'#c8412c'};
const PB={tong:['#e0a030','#c47a12'],dp:['#3f8fd0','#1f3d73'],pb:['#7d5bb8','#6a48a6'],nguoi:['#0a2148','#f3f3ee']}; /* vai: chấm nhãn, áo */
const LO={l:-7.9,r:7.9,t:-5,b:Z1-.85},TL=1.25,BAN={z:2.45,w:4.6*TL,d:1.5*TL},THAM={x:0,z:2.2,a:5.15,b:2.8},LAN=.46; /* lối qua mười một cổng; bàn giữa lớn hơn vì mọi việc qua đây; thảm; nửa khoảng hai làn */

const canh=new T.Scene();canh.background=new T.Color('#e8eef7');
let maVe;try{maVe=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch{san.classList.add('hong');throw Error('Trình duyệt không mở được WebGL')}
maVe.setPixelRatio(Math.min(2,devicePixelRatio));maVe.shadowMap.enabled=true;maVe.shadowMap.type=T.PCFShadowMap;maVe.outputColorSpace=T.SRGBColorSpace;san.prepend(maVe.domElement);
const cv=maVe.domElement;cv.id='ve';cv.tabIndex=0;cv.setAttribute('role','application');cv.setAttribute('aria-label','Văn phòng 3D: phím trái, phải đi qua các cổng; Esc về toàn cảnh. Nội dung đầy đủ ở khung bên.');
const may=new T.PerspectiveCamera(30,1,1,300),dk=new T.OrbitControls(may,cv);
Object.assign(dk,{enableDamping:true,dampingFactor:.12,minPolarAngle:.12,maxPolarAngle:1.25,minAzimuthAngle:-1.1,maxAzimuthAngle:1.1,minDistance:12,maxDistance:200,zoomToCursor:true});
canh.add(new T.HemisphereLight('#ffffff','#cfc6b6',2.1));
const den=new T.DirectionalLight('#fff6e8',2);den.position.set(-14,34,18);den.castShadow=true;den.shadow.mapSize.set(2048,2048);
Object.assign(den.shadow.camera,{left:-22,right:22,top:20,bottom:-20,near:1,far:90});den.shadow.bias=-.0006;den.shadow.normalBias=.04;canh.add(den);

/* ── Dựng khối: đồ đạc tĩnh gộp vào MỘT lưới để nhẹ máy ── */
const tinh=[],to=(g,m)=>{g=g.index?g.toNonIndexed():g;const c=new T.Color(m),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
const hop=(x,y,z,w,h,d,m,ry=0,ds=tinh)=>{const g=new T.BoxGeometry(w,h,d);g.rotateY(ry);g.translate(x,y+h/2,z);ds.push(to(g,m))};
const tru=(x,y,z,r1,r2,h,m,ds=tinh,n=20)=>{const g=new T.CylinderGeometry(r1,r2,h,n);g.translate(x,y+h/2,z);ds.push(to(g,m))};
const qua=(x,y,z,r,m,ds=tinh,k=1)=>{const g=new T.IcosahedronGeometry(r,2);g.scale(1,k,1);g.translate(x,y,z);ds.push(to(g,m))};
const O=.4,CX=Math.ceil(RX*2/O),CZ=Math.ceil((Z1-Z0)/O),chan=new Uint8Array(CX*CZ);
const ban_=(x,z,w,d)=>{for(let i=Math.floor((x-w/2+RX)/O);i<=Math.floor((x+w/2+RX)/O);i++)for(let k=Math.floor((z-d/2-Z0)/O);k<=Math.floor((z+d/2-Z0)/O);k++)if(i>=0&&k>=0&&i<CX&&k<CZ)chan[k*CX+i]=1};
const anhChu=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t._g=c.getContext('2d');return t};
const CHU='"Noto Serif","Times New Roman",Times,serif',goc_=q=>((q+Math.PI*3)%(Math.PI*2))-Math.PI;

/* phòng: tường sau có cửa sổ, hai bên và mặt trước để thấp cho dễ nhìn */
hop(0,-.7,(Z0+Z1)/2,RX*2+.8,.68,Z1-Z0+.8,'#aeb8c7');hop(0,0,Z0-.2,RX*2+.8,2.7,.4,'#dde3ec');hop(0,2.7,Z0-.2,RX*2+1,.14,.56,'#f6f7f9');hop(0,0,Z0+.03,RX*2,.28,.06,'#f6f7f9');
for(let i=-2;i<=2;i++){const x=i*RX*.4;hop(x,1,Z0+.02,3.7,1.45,.06,'#f6f7f9');hop(x,1.1,Z0+.05,3.5,1.25,.06,'#c7dcf0');for(const d of[-.6,.6])hop(x+d,1.1,Z0+.08,.08,1.25,.06,'#f6f7f9')}
for(const s of[-1,1])hop(s*(RX+.2),0,(Z0+Z1)/2,.4,.5,Z1-Z0,'#dde3ec');

/* bàn làm việc của một cổng, và ghế quay mặt về phía q */
const datQ=(ds,x,z,q)=>{for(const g of ds){g.rotateY(q);g.translate(x,0,z);tinh.push(g)}};
const ghe=(x,z,q,k=1,lung=.95)=>{const ds=[],h=(...a)=>hop(...a,0,ds);h(0,.5,0,.72,.12,.7,'#2a2d34');h(0,.72,-.36,.68,lung,.1,'#2a2d34');tru(0,.08,0,.05,.05,.45,'#555b66',ds);tru(0,.02,0,.34,.38,.07,'#3a3e47',ds);ds.forEach(g=>g.scale(k,k,k));datQ(ds,x,z,q);ban_(x,z,.4*k,.4*k)};
const dsBan=[],ban=(x,z)=>{dsBan.push([x,z]);const ds=[],h=(a,b,c,w,k,d,m,r=0)=>hop(a,b,c,w,k,d,m,r,ds);h(0,.98,0,2.1,.09,1,'#fbf9f5');h(-.8,0,0,.42,.98,.85,'#e8e5de');h(.95,0,0,.08,.98,.85,'#bfc3c8');
for(const[d,r]of[[-.45,.16],[.45,-.16]]){h(d,1.22,-.06,.82,.5,.06,'#15181e',r);h(d,1.07,-.06,.08,.2,.06,'#9aa1ab');tru(d,1.06,-.06,.17,.17,.03,'#9aa1ab',ds)}datQ(ds,x,z,0);ban_(x,z,1.9,.7);ghe(x,z-.95,0)};

/* ── Người: thân gộp một khối, tay chân có khớp ── */
const NG={},DS=[],mNg=new T.MeshLambertMaterial({vertexColors:true}),gop=ds=>T.mergeGeometries(ds),da_=['#efc4a0','#e3b088','#f3cfae'],toc=['#2b1d17','#1d1a1c','#4a3022'];
const cap=(r,l,m,x,y,z,ds)=>{const g=new T.CapsuleGeometry(r,l,4,10);g.translate(x,y,z);ds.push(to(g,m))};
function nguoi(id,nha,ph,q=0,k=1){const so=DS.length,ao=PB[ph][1],da=da_[so%3],tc=toc[(so*7)%3],nu=so%2,g=new T.Group(),th=[],L=(m,c)=>{const k=new T.Mesh(m,mNg);k.castShadow=true;c.add(k);return k};
{const b=new T.CapsuleGeometry(.24,.42,6,14);b.scale(1.08,1,.72);b.translate(0,1.3,0);th.push(to(b,ao))}cap(.08,.06,da,0,1.7,0,th);qua(0,1.96,0,.2,da,th,1.12);qua(0,2.05,-.045,.215,tc,th,.92);if(nu)qua(0,1.98,-.2,.13,tc,th,1.5);
if(so%3===0){hop(-.08,1.95,.19,.12,.07,.02,'#222',0,th);hop(.08,1.95,.19,.12,.07,.02,'#222',0,th);hop(0,1.98,.195,.06,.015,.02,'#222',0,th)}hop(0,1.0,0,.42,.12,.28,'#20242e',0,th);hop(.1,1.42,.17,.09,.13,.02,'#fff',0,th);
L(gop(th),g);const tay=[],chan_=[];for(const s of[-1,1]){const v=new T.Group();v.position.set(s*.32,1.56,0);const m=[];cap(.075,.28,ao,0,-.2,0,m);L(gop(m),v).castShadow=false;const kh=new T.Group();kh.position.y=-.4;const n=[];cap(.06,.24,da,0,-.16,0,n);L(gop(n),kh).castShadow=false;v.add(kh);g.add(v);tay.push([v,kh]);
const c=new T.Group();c.position.set(s*.13,.98,0);const d=[];cap(.095,.3,'#20242e',0,-.22,0,d);L(gop(d),c);const g2=new T.Group();g2.position.y=-.46;const e=[];cap(.08,.28,'#20242e',0,-.2,0,e);hop(0,-.5,.07,.15,.1,.3,'#101216',0,e);L(gop(e),g2);c.add(g2);g.add(c);chan_.push([c,g2])}
const p={id,g,tay,chan:chan_,nha,k,q0:q,buoc:0,ph,so,ten:''},chup=new T.Mesh(new T.CylinderGeometry(.55,.55,2.3),new T.MeshBasicMaterial({visible:false}));chup.position.y=1.15;chup.userData.p=p;p.chup=chup;g.add(chup);
g.scale.setScalar(1.14*k);canh.add(g);NG[id]=p;DS.push(p);veCho(p);return p}
/* o: đang ở đâu ('nha', 'cong') · noi, b: lời và số bước trên nhãn · cam: đang bưng hồ sơ · go: đang làm tại bàn */
const veCho=p=>{p.g.position.set(p.nha[0],0,p.nha[1]);p.g.rotation.y=p.q0;Object.assign(p,{ngoi:1,go:0,cam:0,di:0,noiChuyen:0,noi:'',b:0,ten:'',dung:'',xong:false,o:'nha'});dang(p,0)};
function dang(p,t){const n=p.ngoi,b=p.di?Math.sin(p.buoc):0;p.g.position.y=-.3*n*p.k+(p.di?Math.abs(Math.cos(p.buoc))*.04:0);p.chan.forEach(([a,k],i)=>{const s=(i?-1:1)*b;a.rotation.x=n?-1.5*n:s*.62;k.rotation.x=n?1.5*n:Math.max(0,-s)*.8});
p.tay.forEach(([a,k],i)=>{const s=(i?1:-1)*b,g=p.go?Math.sin(t*9+i*2+p.so)*.07:0;if(p.cam){a.rotation.x=-.6;k.rotation.x=-1}else if(n){a.rotation.x=-.62+g;k.rotation.x=-.75-g}else if(p.noiChuyen){a.rotation.x=i?-.7+Math.sin(t*4)*.2:0;k.rotation.x=i?-1:-.1}else{a.rotation.x=s*.55;k.rotation.x=-.25}})}

/* ── Bố trí: G0–G2 bên trái, G3–G7 phía sau, G8–G10 bên phải, cùng chiều kim đồng hồ; giữa phòng là bàn điều phối tổng ──
   ben: điều phối tổng đứng bên nào của bàn cổng · cua: đầu làn ở cổng · dung: chỗ đứng trao hồ sơ (x, z, hướng nhìn) */
const cua={},P2=Math.PI/2,BUOC_Z=5.25,hangO=h=>-2.35+h*BUOC_Z; /* đủ xa để đầu người không che tấm tên cổng phía sau */
CT.cong.forEach((c,i)=>{const h=i<3?2-i:i>7?i-8:-1,s=i<3?-1:1,x=h<0?(i-5)*RX*.4:s*10.4,z=h<0?Z0+1.9:hangO(h),ben=h<0?(x>0?-1:1):-s,
k=cua[c.id]=h<0?{x,z,ben,mx:x-2.4,mz:z+.92,mw:4.8,md:1.35,cua:[Math.max(-7.05,Math.min(7.05,x)),LO.t]}:{x,z,ben,mx:s<0?-12.45:8.3,mz:z+.7,mw:4.15,md:1.4,cua:[s*8.1,z+.15]};
k.dung=[x+ben*2.1,z+.15,Math.atan2(-ben*2.1,-.9)];ban(x,z);nguoi(c.dieu_phoi,[x,z-.95],'dp');
k.o=new T.Mesh(new T.PlaneGeometry(k.mw,k.md),new T.MeshBasicMaterial({visible:false}));k.o.rotation.x=-P2;k.o.position.set(k.mx+k.mw/2,.03,k.mz+k.md/2);k.o.userData.id=c.id;canh.add(k.o)});
/* MỘT bàn giữa phòng: điều phối tổng ngồi chính giữa, ba phản biện ngồi đối diện, chủ nhiệm ngồi đầu bên trái. Cổng thuộc thẩm quyền người khác (G2, G8) thì người ấy ngồi đầu bên phải */
{const ds=[],h=(a,b,c,w,k,d,m,r=0)=>hop(a,b,c,w,k,d,m,r,ds);h(0,.98,0,4.6,.1,1.5,'#a67f55');h(0,.3,-.1,4,.6,.06,'#8f6d48');for(const s of[-1,1])h(s*2.1,0,0,.14,.98,1.26,'#82623f');
h(-.62,1.08,-.34,.68,.03,.44,'#c3c8d0',-.2);h(-.66,1.1,-.1,.68,.46,.035,'#15181e',-.2);tru(-2,1.08,-.42,.08,.1,.16,'#c4473c',ds);ds.forEach(g=>g.scale(TL,TL,TL));datQ(ds,0,BAN.z,0);dsBan.push([0,BAN.z]);ban_(0,BAN.z,BAN.w-.1,BAN.d-.1)}
const NGOI_X=3.02*TL,NGOI_Z=BAN.z-1.2*TL;ghe(0,NGOI_Z,0,TL);ghe(-NGOI_X,BAN.z,P2,TL);
const TONG=nguoi(CT.dieu_phoi_tong,[0,NGOI_Z],'tong',0,TL),PI=nguoi('nguoi:PI',[-NGOI_X,BAN.z],'nguoi',P2,TL),khac=CT.vai_nguoi.filter(v=>v.id!=='PI');
const KHACH=khac.length?nguoi('nguoi:'+khac[0].id,[NGOI_X,BAN.z],'nguoi',-P2,TL):PI;khac.forEach(v=>NG['nguoi:'+v.id]=KHACH);ban_(NGOI_X,BAN.z,.5,.5);PI.duoi=KHACH.duoi=true; /* nhãn đặt dưới chân để không đè nhãn điều phối tổng */
const PHB=VONG.PHAN_BIEN.map(([id],i)=>{const x=(i-1)*1.44*TL,z=BAN.z+1.24*TL;ghe(x,z,Math.PI,TL,.22);const p=nguoi(id,[x,z],'pb',Math.PI,TL);p.duoi=true;return p});
PHB[1].nhom='Ba phản biện độc lập'; /* lúc nghỉ ba người chung một nhãn; ai đang soát thì hiện tên người đó */
{const m=new T.Mesh(gop(tinh),new T.MeshLambertMaterial({vertexColors:true}));m.castShadow=m.receiveShadow=true;canh.add(m)}
/* chốt kiểm đầu ra do điều phối tổng làm · agent chuyên môn là sổ tay của cổng: gặp agent của cổng ấy */
for(const v of CT.vai_chung)NG[v.id]??=TONG;
for(const a of CT.agent)if(!NG[a.id])NG[a.id]=NG[CT.cong.find(c=>c.id===CT.cho[a.id])?.dieu_phoi||CT.dieu_phoi_tong];
/* chỗ hồ sơ nằm ở từng bước: 1 trước mặt chủ nhiệm · 3 trên bàn cổng · 5 trước mặt người xác thực · còn lại trước mặt điều phối tổng */
const namO=(b,c=VG.c)=>{const k=cua[c.id];return b===3?new T.Vector3(k.x+k.ben*.74,1.07,k.z+.14):new T.Vector3((b===1||b===5&&K.q===PI?-1.6:b===5?1.6:.5)*TL,1.08*TL,BAN.z+(b===1||b===5?.1:-.1)*TL)};
const truocPB=p=>new T.Vector3(p.nha[0],1.08*TL,BAN.z+.4*TL); /* hồ sơ đẩy sang trước mặt người đang soát */

/* ── Một vòng khép kín giữa bàn điều phối tổng và cổng, cùng chiều kim đồng hồ: ra làn bên trái, về làn bên phải ── */
function tuyen(c){const[x,z]=cua[c.id].cua,dx=x-THAM.x,dz=z-THAM.z,l=Math.hypot(dx,dz),u=dx/l,v=dz/l,r=Math.min(THAM.a/Math.max(1e-6,Math.abs(u)),THAM.b/Math.max(1e-6,Math.abs(v)))-.15,
d=(t,s)=>[THAM.x+u*t+v*LAN*s,THAM.z+v*t-u*LAN*s],vong=[];for(let i=0;i<=12;i++){const a=i/12*Math.PI,p=d(l+Math.sin(a)*LAN,Math.cos(a));vong.push(p)}
return{'2-3':[d(r,1),...vong.slice(0,7)],'3-4':[...vong.slice(6),d(r,-1)]}}

/* ── Kẻ sàn: tấm tên cổng, lối qua mười một cổng, vòng của cổng đang xem. Vẽ trên MỘT tấm, chỉ vẽ lại khi bước đổi ── */
const PX=Math.min(96,Math.floor(Math.min(4096,maVe.capabilities.maxTextureSize)/(RX*2+1))),san_=anhChu(Math.round(RX*2*PX),Math.round((Z1-Z0)*PX)),gs=san_._g;
{const m=new T.Mesh(new T.PlaneGeometry(RX*2,Z1-Z0),new T.MeshLambertMaterial({map:san_}));m.rotation.x=-P2;m.position.z=(Z0+Z1)/2;m.receiveShadow=true;canh.add(m)}
const xp=x=>(x+RX)*PX,zp=z=>(z-Z0)*PX;
const chuSan=(t,x,z,co,mau,{can='center',dam=600,rong=99}={})=>{gs.fillStyle=mau;gs.textAlign=can;for(;;co*=.94){gs.font=`${dam} ${co*PX}px ${CHU}`;if(co<.2||gs.measureText(t).width<=rong*PX)break}gs.fillText(t,xp(x),zp(z))};
const oSan=(x,z,w,d,r,mau)=>{gs.beginPath();gs.roundRect(xp(x),zp(z),w*PX,d*PX,r*PX);gs.fillStyle=mau;gs.fill()};
const muiTen=(ds,mau,cach=1.5,co=.15)=>{gs.strokeStyle=mau;gs.lineWidth=.075*PX;gs.lineCap=gs.lineJoin='round';let du=cach*.55;for(let i=1;i<ds.length;i++){const[a,b]=[ds[i-1],ds[i]],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l<1e-6)continue;const u=(b[0]-a[0])/l,v=(b[1]-a[1])/l;for(;du<=l;du+=cach){const x=a[0]+u*du,z=a[1]+v*du;gs.beginPath();gs.moveTo(xp(x-u*co-v*co),zp(z-v*co+u*co));gs.lineTo(xp(x+u*co),zp(z+v*co));gs.lineTo(xp(x-u*co+v*co),zp(z-v*co-u*co));gs.stroke()}du-=l}};
const vet=(ds,rong,mau,mui,net)=>{gs.strokeStyle=mau;gs.lineWidth=rong*PX;gs.lineCap=net?'butt':'round';gs.lineJoin='round';gs.setLineDash(net?[.42*PX,.24*PX]:[]);gs.beginPath();ds.forEach((p,i)=>gs[i?'lineTo':'moveTo'](xp(p[0]),zp(p[1])));gs.stroke();gs.setLineDash([]);if(mui)muiTen(ds,mui)};
/* bo góc một đường gấp khúc */
const boGoc=(ds,r=.95)=>{const k=[ds[0]];for(let i=1;i<ds.length-1;i++){const[a,b,c]=[ds[i-1],ds[i],ds[i+1]],lu=Math.hypot(a[0]-b[0],a[1]-b[1]),lv=Math.hypot(c[0]-b[0],c[1]-b[1]),q=Math.min(r,lu/2,lv/2);if(q<.06){k.push(b);continue}const p=[b[0]+(a[0]-b[0])/lu*q,b[1]+(a[1]-b[1])/lu*q],s=[b[0]+(c[0]-b[0])/lv*q,b[1]+(c[1]-b[1])/lv*q];for(let j=0;j<=6;j++){const t=j/6,u=1-t;k.push([u*u*p[0]+2*u*t*b[0]+t*t*s[0],u*u*p[1]+2*u*t*b[1]+t*t*s[1]])}}k.push(ds[ds.length-1]);return k};
/* đoạn lối đi trước cửa từng cổng, theo chiều kim đồng hồ */
const zc=h=>hangO(h)+2.6,X4=[-6.6,-RX*.2,RX*.2,6.6],doanLon=CT.cong.map((c,i)=>i<3?[[LO.l,i?zc(2-i):LO.b-.6],[LO.l,i===2?-4.1:zc(1-i)]]:i===3?boGoc([[LO.l,-4.1],[LO.l,LO.t],[X4[0],LO.t]],.9):i<7?[[X4[i-4],LO.t],[X4[i-3],LO.t]]:
i===7?boGoc([[X4[3],LO.t],[LO.r,LO.t],[LO.r,-4.1]],.9):[[LO.r,i===8?-4.1:zc(i-9)],[LO.r,i===10?LO.b-.6:zc(i-8)]]);
const khoTam=new Set(); /* cổng vừa khoá trong lượt mô phỏng: chỉ viền, không tô như khoá thật */
function veSan(){gs.fillStyle='#eef1f7';gs.fillRect(0,0,san_.image.width,san_.image.height);
/* phần đã khoá tô xanh lá, nên nhìn là biết đề tài đi tới đâu */
const day=boGoc([[LO.r,LO.b-.6],[LO.r,LO.b],[LO.l,LO.b],[LO.l,LO.b-.6]],.9),khoa_=c=>tt(c.id)==='da_khoa';vet(day,.5,'#d8dfeb');doanLon.forEach(d=>vet(d,.5,'#d8dfeb'));CT.cong.forEach((c,i)=>{if(khoa_(c))vet(doanLon[i],.5,'#8cc9a8')});
muiTen(day,'#93a5c0',2.2,.13);doanLon.forEach((d,i)=>muiTen(d,khoa_(CT.cong[i])?'#ffffff':'#93a5c0',2.2,.13));
oSan(-6.4,LO.b-.36,12.8,.72,.3,'#d8dfeb');chuSan('Hết G10: bài học vào sổ tay nghề, đề tài sau bắt đầu lại từ bước 1',0,LO.b+.16,.46,'#33496f',{rong:12.2});
/* vòng của cổng đang xem: bàn điều phối tổng nằm ngay trong vòng */
if(VG.c){const R=tuyen(VG.c);for(const i in R)vet(R[i],.44,VG.qua.includes(i)?'#7fa9de':'#c9d9f0',VG.lo?null:VG.qua.includes(i)?'#ffffff':'#7795c4');if(VG.lo)vet(VG.lo,.44,VG.lui?'#c8412c':'#1f5fb8','#ffffff',!!VG.lui)}
oSan(THAM.x-THAM.a,THAM.z-THAM.b,THAM.a*2,THAM.b*2,1.1,'#c9d9f0');
for(const c of CT.cong){const k=cua[c.id],s=tt(c.id),v=sc(c.id),mau=s?MAU_TT[s]:'#5b7196',toi=!s?0:['chua_toi_luot','khong_do'].includes(s),chu=toi?'#26344d':['cho_nguoi','cho_quyet'].includes(s)?'#231700':'#ffffff',x1=k.mx+.2,x2=k.mx+(c.id.length>2?2.15:1.55);
oSan(k.mx,k.mz,k.mw,k.md,.22,mau);if(s==='khong_do'){gs.strokeStyle='#26344d';gs.lineWidth=.06*PX;gs.setLineDash([.25*PX,.18*PX]);gs.beginPath();gs.roundRect(xp(k.mx+.08),zp(k.mz+.08),(k.mw-.16)*PX,(k.md-.16)*PX,.18*PX);gs.stroke();gs.setLineDash([])}
if(c===VG.c||khoTam.has(c.id)){gs.strokeStyle=c===VG.c?'#0a2148':'#3aa876';gs.lineWidth=.13*PX;gs.beginPath();gs.roundRect(xp(k.mx),zp(k.mz),k.mw*PX,k.md*PX,.22*PX);gs.stroke()}
chuSan(c.id,x1,k.mz+.88,.98,chu,{can:'left',dam:700});chuSan(NGAN[c.id]||c.ten,x2,k.mz+(s?.6:.84),.52,chu,{can:'left',rong:k.mx+k.mw-.15-x2});
if(s)chuSan(ttTen(c.id,s)+(v?.so_tieu_chi&&s!=='chua_toi_luot'&&s!=='da_khoa'?` ${v.so_dat}/${v.so_tieu_chi}`:''),x2,k.mz+1.12,.44,chu,{can:'left',dam:400,rong:k.mx+k.mw-.15-x2})}
san_.needsUpdate=true}
const veBien=()=>{veSan();veVong()};

/* ── Tập hồ sơ mang cờ tên cổng: ở đâu thì việc đang ở đó ── */
const HS=(()=>{const g=new T.Group(),k=(q,m,y,x=0,cha=g)=>{const o=new T.Mesh(q,m);o.position.set(x,y,0);o.castShadow=true;cha.add(o);return o},can=new T.Group(),anh=anhChu(320,128);
k(new T.BoxGeometry(.64,.1,.46),new T.MeshLambertMaterial({color:'#f3b229'}),.05);k(new T.BoxGeometry(.57,.06,.4),new T.MeshLambertMaterial({color:'#fffdf5'}),.12);g.add(can);k(new T.CylinderGeometry(.03,.03,1.5,8),new T.MeshLambertMaterial({color:'#5a4630'}),.8,0,can);
const co=k(new T.PlaneGeometry(1.3,.52),new T.MeshBasicMaterial({map:anh,side:T.DoubleSide}),1.3,.66,can);g.scale.setScalar(TL);canh.add(g);return{g,can,co,anh,giu:null}})();
const veCo=(t,khoa_)=>{const g=HS.anh._g;g.fillStyle=khoa_?'#2f8a63':'#b8480f';g.fillRect(0,0,320,128);g.fillStyle='#fff';g.textAlign='center';g.font=`700 ${t.length>4?56:92}px ${CHU}`;g.fillText(t,160,t.length>4?84:97);HS.anh.needsUpdate=true};
const vongSang=new T.Mesh(new T.RingGeometry(.5,.62,40),new T.MeshBasicMaterial({color:'#e0a030',transparent:true,depthWrite:false}));vongSang.rotation.x=-P2;canh.add(vongSang);

/* ── Tìm đường tránh bàn ghế ── */
const o_=(x,z)=>[Math.max(0,Math.min(CX-1,Math.floor((x+RX)/O))),Math.max(0,Math.min(CZ-1,Math.floor((z-Z0)/O)))],t_=(i,k)=>[(i+.5)*O-RX,(k+.5)*O+Z0];
const gan=(x,z)=>{const[i,k]=o_(x,z);for(let r=0;r<9;r++)for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++)if(Math.max(Math.abs(a),Math.abs(b))===r){const u=i+a,v=k+b;if(u>=0&&v>=0&&u<CX&&v<CZ&&!chan[v*CX+u])return[u,v]}return[i,k]};
const thong=(a,b)=>{const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.15);for(let i=0;i<=n;i++){const x=a[0]+(b[0]-a[0])*i/n,z=a[1]+(b[1]-a[1])*i/n;for(const[u,v]of[[.2,0],[-.2,0],[0,.2],[0,-.2]]){const[p,q]=o_(x+u,z+v);if(chan[q*CX+p])return false}}return true};
function duong(a,b){const s=gan(...a),e=gan(...b),tu=new Int32Array(CX*CZ).fill(-1),h=[s[1]*CX+s[0]],d=e[1]*CX+e[0];tu[h[0]]=h[0];for(let i=0;i<h.length&&tu[d]<0;i++){const u=h[i],x=u%CX,y=u/CX|0;for(const[p,q]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const m=x+p,n=y+q,w=n*CX+m;if(m<0||n<0||m>=CX||n>=CZ||tu[w]>=0||chan[w]||(p&&q&&(chan[y*CX+m]||chan[n*CX+x])))continue;tu[w]=u;h.push(w)}}
if(tu[d]<0)return[b];const r=[];for(let u=d;u!==tu[u];u=tu[u])r.unshift(t_(u%CX,u/CX|0));const g=[a,...r,b],k=[];let i=0;while(i<g.length-1){let j=Math.min(g.length-1,i+60);while(j>i+1&&!thong(g[i],g[j]))j--;k.push(g[j]);i=j}return k}

/* ── Động tác: mỗi hàm là một generator, nhận số giây đã trôi ── */
const vt=p=>[p.g.position.x,p.g.position.z],noi_=(p,chu,b=VG.b)=>{p.noi=chu;p.b=chu?b:0};
function*cho(s){while(s>0)s-=yield}
function*xoay(p,q){for(;;){const d=goc_(q-p.g.rotation.y),t=yield;if(Math.abs(d)<.06){p.g.rotation.y=q;return}p.g.rotation.y+=Math.sign(d)*Math.min(Math.abs(d),t*9)}}
function*dungDay(p){p.go=0;p.o='';while(p.ngoi>0)p.ngoi=Math.max(0,p.ngoi-(yield)*4)}
function*buocTheo(p,ds,v=5.6){p.di=1;for(let i=0;i<ds.length;){const t=yield;let con=t*v;while(con>0&&i<ds.length){const a=ds[i][0]-p.g.position.x,b=ds[i][1]-p.g.position.z,l=Math.hypot(a,b),s=Math.min(l,con);if(l>1e-4){p.g.position.x+=a/l*s;p.g.position.z+=b/l*s;p.g.rotation.y+=goc_(Math.atan2(a,b)-p.g.rotation.y)*Math.min(1,s*2.6)}con-=l;if(l<=s+1e-6)i++}p.buoc+=t*v*2.6}p.di=0}
function*ngoiVao(p){yield*dungDay(p);yield*buocTheo(p,duong(vt(p),p.nha));yield*xoay(p,p.q0);while(p.ngoi<1)p.ngoi=Math.min(1,p.ngoi+(yield)*4);p.g.position.set(p.nha[0],0,p.nha[1]);p.o='nha'}
function*cung(...g){g.forEach(x=>x.next());while(g.length){const t=yield;g=g.filter(x=>!x.next(t).done)}}
const tayO=p=>new T.Vector3(p.g.position.x+Math.sin(p.g.rotation.y)*.56*p.k,p.g.position.y+1.3*p.k,p.g.position.z+Math.cos(p.g.rotation.y)*.56*p.k);
function*bayHS(den_){const tu=HS.g.position.clone();for(let u=0;u<1;){u=Math.min(1,u+(yield)*3.2);HS.g.position.lerpVectors(tu,den_(),u);HS.g.position.y+=Math.sin(u*Math.PI)*.45}}
const buongTay=()=>{if(HS.giu)HS.giu.cam=0;HS.giu=null};
function*cam(p){if(HS.giu===p)return;buongTay();p.cam=1;yield*bayHS(()=>tayO(p));HS.giu=p}
function*datHS(v){buongTay();yield*bayHS(()=>v)}

/* ── Kịch bản: K là cổng đang diễn, agent của nó và người xác thực nó ── */
let K=null,laThat=false,phim=null,loiKe='',nhanh=1,tamDung=false,theoDoi=false,that={};const gapNhau=[],nhatKy=[]; /* ai trao cho ai, đã qua bước nào: để phép thử đọc */
const veKe=()=>{const k=$('ke');k.classList.toggle('that',laThat);k.textContent=(laThat?'Việc thật. ':phim?'Mô phỏng. ':'')+(loiKe||'Bấm một cổng để xem hồ sơ đi hết một vòng')},ke=t=>{loiKe=t;veKe()},keB=t=>ke(`${VG.c.id}, bước ${VG.b}: ${t}`);
const hienKhach=q=>{if(KHACH!==PI)KHACH.g.visible=q===KHACH};
function datCong(c){const v=sc(c.id),vai=VONG.nguoiQuyet(c,v,vaiTen),q=vai[0]==='PI'?PI:KHACH;if(q!==PI)KHACH.id='nguoi:'+vai[0];hienKhach(q);
K={c,v,dp:NG[c.dieu_phoi],q,tenQ:vai.map(x=>vaiTen[x]).join(' hoặc '),R:tuyen(c)};Object.assign(VG,{c,b:0,lan:1,lui:null,lo:null,qua:[],that:thatO(c),ai:K.tenQ});veCo(c.id)}
function datBuoc(b){VG.b=b;VG.lui=VG.lo=null;nhatKy.push([VG.c.id,b,VG.lan]);veBien()}
/* hồ sơ sang bước khác. Ra cổng hay về bàn thì điều phối tổng tự mang; các bước tại bàn thì chỉ chuyển qua mặt bàn. Ai trao cho ai: VONG.TRAO */
function*chuyen(tu,den_,lui=den_<tu&&tu!==VONG.SO_BUOC){const o={chu_nhiem:PI,tham_quyen:K.q,tong:TONG,cong:K.dp},[a,b]=VONG.TRAO[tu+'-'+den_]||[],lan=den_===3?'2-3':tu===3?'3-4':null;VG.lui=lui?[tu,den_]:null;VG.lo=lan&&K.R[lan];veBien();
if(lan){noi_(TONG,den_!==3?'mang hồ sơ về bàn':lui?`trả hồ sơ về ${K.c.id} để sửa`:`mang hồ sơ tới ${K.c.id}`,tu);yield*cung(dungDay(TONG),cam(TONG));
yield*buocTheo(TONG,duong(vt(TONG),VG.lo[0]));yield*buocTheo(TONG,VG.lo.slice(1));
if(den_===3){const[x,z,h]=cua[K.c.id].dung;yield*buocTheo(TONG,duong(vt(TONG),[x,z]));yield*xoay(TONG,h);TONG.o='cong'}else yield*ngoiVao(TONG);noi_(TONG,'');if(!lui&&!VG.qua.includes(lan))VG.qua.push(lan)}
yield*datHS(namO(den_));if(a&&b&&o[a]!==o[b])gapNhau.push(o[a].id+' > '+o[b].id)}
/* việc làm tại từng bước; nh: nhịp, sai: bước này sẽ trả hồ sơ về */
const LAM={
*1(){keB('chủ nhiệm giao đề tài một lần cho điều phối tổng');noi_(PI,'giao đề tài');PI.go=1;yield*cho(1.6);PI.go=0;noi_(PI,'')},
*2(nh){keB(VG.lan>1?'điều phối tổng xử lý chỗ chưa thông qua, giao lại':`điều phối tổng đo hồ sơ, giao phiếu cho agent ${K.c.id}`);noi_(TONG,'đo hồ sơ, giao phiếu');TONG.go=1;yield*cho(1.6*nh);TONG.go=0;noi_(TONG,'')},
*3(nh){const p=K.dp,v=K.v,nv=K.c.nhiem_vu.filter(n=>n.dieu_kien?v?.ap_dung[n.ma]===true:v?.ap_dung[n.ma]!==false);p.go=1;p.xong=false;if(VG.lan>1){keB('agent sửa đúng chỗ sai rồi tự chấm lại');noi_(p,'sửa tại nguồn');yield*cho(1.8)}
else for(const n of nv){keB(n.viec);noi_(p,`đang làm ${n.ma}`);yield*cho(Math.max(.8,Math.min(2,7/nv.length))*nh)}p.go=0;noi_(p,'');p.xong=true},
*4(nh,sai){const n=K.c.quyet_dinh.length;PHB.forEach(p=>p.xong=false);for(const[i,p]of PHB.entries()){const viec=VONG.PHAN_BIEN[i][1]+(i===1&&n?`, xét ${n} điểm phải quyết`:'');yield*datHS(truocPB(p));gapNhau.push(TONG.id+' > '+p.id);
keB(`phản biện độc lập ${i+1}/${PHB.length}, ${viec}`);noi_(p,viec);p.go=1;yield*cho(1.2*nh);if(sai&&i===PHB.length-1){noi_(p,'lỗi có căn cứ, phải sửa');yield*cho(1.3)}p.go=0;noi_(p,'')}if(sai)return;PHB.forEach(p=>p.xong=true);yield*datHS(namO(4));TONG.go=1;
keB('kiểm đầu ra lần cuối và đối chiếu các cổng');noi_(TONG,'kiểm nguồn, số liệu, định danh');yield*cho(1.2*nh);
for(let i=0;i<7;i++){keB(`thẩm định bảy bước, ${i+1}. ${VONG.BAY_BUOC[i]}`);noi_(TONG,`thẩm định ${i+1}/7: ${VONG.BAY_BUOC[i]}`);yield*cho(.62*nh)}TONG.go=0;noi_(TONG,'')},
*5(nh,sai){const q=K.q,g2=K.c.id==='G2';keB(g2?'nộp Hội đồng Đạo đức một bộ hồ sơ, không cần ký':`${K.tenQ.toLowerCase()} đọc một gói, xác thực một lần`);noi_(q,g2?'nhận hồ sơ, xét duyệt':'đọc gói, xác thực');q.go=1;yield*cho(2.2*nh);if(sai){noi_(q,'chưa thông qua');yield*cho(1.2)}q.go=0;noi_(q,'');q.xong=!sai},
*6(){keB(`khoá bản đạt chuẩn của ${K.c.id}`);noi_(TONG,'khoá bản đạt chuẩn');veCo(K.c.id+' ✓',true);khoTam.add(K.c.id);veSan();yield*cho(1.5);noi_(TONG,'')}};
/* một vòng nhỏ. `hong`: bước cho hỏng một lần để thấy hồ sơ quay về nơi sinh ra lỗi */
function*motVong(c,{tu=2,hong=0,nhip=1}={}){if(VG.c!==c)datCong(c);let bao=true,cao=0;for(let b=tu;b<=VONG.SO_BUOC;){datBuoc(b);
if(bao&&b===VG.that){bao=false;ke('Đề tài đang dừng thật ở đây. '+VONG.loiThat(c,K.v,b,K.tenQ.toLowerCase()));yield*cho(3.4);ke('Phần sau là mô phỏng: bước này đạt thì hồ sơ đi tiếp');yield*cho(1.2)}
const sai=b===hong;yield*LAM[b](nhip*(b<=cao?.4:1),sai);cao=Math.max(cao,b);
if(sai){const ve=VONG.keTiep(b,false);hong=0;ke(`Nếu ${b===4?'phản biện thấy lỗi':'chưa được thông qua'}: hồ sơ quay về bước ${ve}, sửa tại nguồn`);yield*chuyen(b,ve);VG.lan++;b=ve;continue}
if(b<VONG.SO_BUOC)yield*chuyen(b,b+1);b++}}
/* nối vòng: cổng vừa khoá trao đầu ra cho cổng kế tiếp, chủ nhiệm không phải giao lại */
function*noiTiep(truoc,c){ke(`${truoc.id} khoá xong thì ${c.id} tự bắt đầu: đầu ra thành đầu vào, không cần giao lại`);noi_(TONG,`${truoc.id} xong, sang ${c.id}`,0);yield*cho(1.3);datCong(c);veBien();yield*cho(.7);noi_(TONG,'')}
function*hetVong(){ke('Hết G10: bài học của đề tài vào sổ tay nghề');veCo('Bài học',true);noi_(TONG,'ghi bài học vào sổ tay nghề',0);TONG.go=1;yield*cho(2.4);TONG.go=0;noi_(TONG,'');
datCong(CT.cong[0]);yield*datHS(namO(1));datBuoc(1);ke('Đề tài sau bắt đầu lại từ bước 1, dùng sổ tay nghề đã bổ sung');yield*cho(2)}
/* cả chuỗi: hai đường trả về đều được thấy */
const HONG_MAU=[4,0,0,5,0,0,4,0,0,5,0];
function*dien(ds,chuoi){const i0=CT.cong.indexOf(ds[0]);if(i0){const c=CT.cong[i0-1];datCong(c);VG.b=VONG.DA_XONG;veCo(c.id+' ✓',true);HS.g.position.copy(namO(6));veBien()}else HS.g.position.copy(namO(1,ds[0]));
for(const c of ds){const i=CT.cong.indexOf(c);DS.forEach(p=>p.xong=false);if(i)yield*noiTiep(CT.cong[i-1],c);yield*motVong(c,{tu:i?2:1,hong:chuoi?HONG_MAU[i]:4,nhip:chuoi?.6:1})}
const c=ds[ds.length-1],n=CT.cong[CT.cong.indexOf(c)+1];if(n){yield*noiTiep(c,n);datBuoc(2);ke(`Vòng khép lại: ${n.id} đã ở bước 2, không ai phải giao lại`);noi_(TONG,`bắt đầu ${n.id}`);yield*cho(2.4)}else yield*hetVong();
DS.forEach(p=>{p.xong=false;noi_(p,'')});datYen()}
/* cảnh yên: hồ sơ nằm đúng bước thật của đề tài */
function datYen(){laThat=false;const s=S(),mo=CT.cong.find(c=>c.id===s?.khau_dang_mo),het=s&&!mo&&CT.cong.every(c=>tt(c.id)==='da_khoa');buongTay();khoTam.clear();datCong(mo||CT.cong[het?CT.cong.length-1:0]);const b=dt<0?1:s?VG.that:null,dang_=b>0&&b<=VONG.SO_BUOC;HS.g.visible=b!==VONG.DA_XONG;HS.g.position.copy(namO(dang_?b:2));
if(dang_)datBuoc(b);else VG.b=b||0;loiKe=dt<0?'':D.de_tai[dt].doi&&s?'Hồ sơ vừa đổi, máy đang đo lại; vài phút nữa cảnh hiện đúng bước mới':s?VONG.loiThat(VG.c,K.v,b,K.tenQ.toLowerCase()):'Đề tài này chưa được đo nên chưa biết hồ sơ đang ở bước nào';phim=null;veBien();veKe()}
function datLai(){phim=null;laThat=false;buongTay();khoTam.clear();loiKe='';DS.forEach(p=>{p.viecThat='';veCho(p)});HS.g.visible=true}
function batDau(id){if(songAi)return;datLai();nhatKy.length=gapNhau.length=0;const c=CT.cong.find(c=>c.id===id);phim=dien(c?[c]:CT.cong,!c);tamDung=false;veKe();veNut()}

/* ── Việc THẬT đang chạy: cùng sân khấu, nhưng bước và người lấy từ sự kiện máy chủ gửi về ── */
const hangSK=[],luot={};let songAi=null,songXong='',choSK=false;
const nhanLam=(p,chu)=>{if(!p)return;p.viecThat=chu;if(!p.di)noi_(p,chu);p.go=p.ngoi>.5?1:0};
/* agent nhận việc ngồi ở đâu: soát và kiểm thì ở hàng ghế phản biện (ghế của mình, đang bận thì ghế rảnh), còn lại là nghề của cổng đang làm */
const ghePB=id=>{const cu=PHB.find(p=>p.dung===id);if(cu)return cu;const p=PHB.find(p=>p.id===id&&!p.dung)||PHB.find(p=>!p.dung)||PHB[0];p.dung=id;p.ten=tenA(id);return p};
const ngoiO=id=>{if(id===TONG.id)return TONG;if(VONG.SOAT.includes(id))return ghePB(id);const c=CT.cong.find(c=>c.dieu_phoi===id);if(c)return NG[id];if(!NG[id])return null;K.dp.ten=tenA(id);return K.dp};
const lamThat=(id,chu)=>nhanLam(ngoiO(id)||TONG,chu);
function*sangBuoc(b,lui=false){if(b===VG.b)return;yield*chuyen(VG.b,b,lui);if(lui)VG.lan++;datBuoc(b)}
function*chaySong(cong){datCong(CT.cong.find(c=>c.id===(cong||S()?.khau_dang_mo))||CT.cong[0]);HS.g.position.copy(namO(1));datBuoc(1);PI.go=1;yield*cho(.8);PI.go=0;yield*sangBuoc(2);nhanLam(TONG,TONG.viecThat||'đang đọc lời giao');
for(;;){const e=hangSK.shift();choSK=!e;if(!e){if(songXong)break;yield;continue}const b=VONG.buocSuKien(e,VG.b,TONG.id);
if(VONG.laQuayLai(e)){yield*sangBuoc(b,true);nhanLam(TONG,e.chu)}
else if(e.loai==='giao'){const g=CT.cong.find(c=>c.dieu_phoi===e.den),n=ngoiO(e.den);if(!n||n===TONG){nhanLam(ngoiO(e.ai)||TONG,'nhờ trợ lý: '+(e.chu||'việc phụ'));continue}
if(g&&g!==K.c){if(VG.b===3)yield*sangBuoc(4);const cu=VG.b;datCong(g);Object.assign(VG,{b:cu,lan:luot[g.id]||1});veBien()}
n.xong=false;TONG.viecThat='';/* cổng đã làm rồi mà nhận lại hồ sơ từ bàn: là trả về sửa, không phải đi tiếp */yield*sangBuoc(b,b===3&&VG.b>3&&K.c.id in luot);if(b===3)luot[K.c.id]=VG.lan;gapNhau.push(TONG.id+' > '+n.id);if(PHB.includes(n)){noi_(TONG,'');TONG.go=0;yield*datHS(truocPB(n))}lamThat(e.den,e.chu||'nhận việc')}
else if(e.loai==='xong'){const n=ngoiO(e.ai);if(!n||e.den!==TONG.id)continue;if(n!==TONG){n.viecThat='';n.go=0;noi_(n,'');n.xong=true}yield*sangBuoc(b);if(PHB.includes(n)){n.dung=n.ten='';yield*datHS(namO(VG.b))}nhanLam(TONG,PHB.includes(n)?`đọc nhận xét của ${tenA(e.ai).toLowerCase()}`:'đọc kết quả')}
else{yield*sangBuoc(b);nhanLam(TONG,e.chu)}}
DS.forEach(p=>{p.viecThat=p.dung=p.ten='';p.go=0;noi_(p,'')});if(songXong==='xong'){K.q=PI;hienKhach(PI);yield*sangBuoc(5);noi_(TONG,'báo cáo chủ nhiệm')}else if(VG.b===3)yield*sangBuoc(4)}
function batDauSong(cong){datLai();hangSK.length=0;for(const k in luot)delete luot[k];songAi=TONG.id;songXong='';laThat=true;phim=chaySong(cong);tamDung=false;ke('Điều phối tổng nhận việc bác sĩ giao');veNut()}
function suKienSong(e){if(e.loai==='lam'&&!/^Máy đo lại/.test(e.chu||''))K?lamThat(e.ai,e.chu):nhanLam(TONG,e.chu);else if(e.loai!=='noi'||VONG.laQuayLai(e))hangSK.push(e)}
/* mở trang giữa một việc đang chạy: tua thẳng tới chỗ đang làm, không diễn bù từng bước đã qua */
function kipViec(sk){choSK=false;for(let i=0;!choSK&&phim&&i<4e4;i++)tien(.05);const e=sk[sk.length-1];if(e?.loai==='lam')suKienSong(e)}

/* ── Bác sĩ đang xác thực THẬT (28/12/2026: «Tất cả phải được thực hiện chi tiết trên bản đồ 3D»): hồ sơ nằm ở bước 5 trước mặt chủ nhiệm; máy bắt đầu ghi
   thì sang bước 6, mục nào đang ghi hiện ngay trên đầu điều phối tổng. Trang đặt xtGhi, xtChu theo lời của công cụ. ── */
let xtGhi=false,xtChu='';
function*dienXT(cong){datCong(CT.cong.find(c=>c.id===cong)||CT.cong[0]);K.q=PI;hienKhach(PI);HS.g.position.copy(namO(5));datBuoc(5);
for(let cu='';!songXong;){if(xtGhi&&VG.b===5){PI.viecThat='';PI.go=0;noi_(PI,'');yield*sangBuoc(6)}if(xtChu!==cu){cu=xtChu;nhanLam(xtGhi?TONG:PI,cu)}yield}
DS.forEach(p=>{p.viecThat='';p.go=0;noi_(p,'')});if(songXong==='xong'){veCo(K.c.id+' ✓',true);noi_(TONG,'đã ghi, đang đo lại')}}
function batDauXT(cong){datLai();songAi=PI.id;songXong='';laThat=true;xtGhi=false;xtChu='sắp được hỏi';phim=dienXT(cong);tamDung=false;veNut()}

/* ── Nhãn ── */
for(const p of DS){const e=document.createElement('button');e.className=p.duoi?'n duoi':'n';e.tabIndex=-1;e.innerHTML=`<i style="background:${PB[p.ph][0]}"></i><span><b></b><small></small></span>`;nhanEl.append(e);p.n={e,i:e.querySelector('i'),b:e.querySelector('b'),s:e.querySelector('small'),k:'',w:0,h:0}}
const V=new T.Vector3();let W=1,H=1,ro=null;
function veNhan(){const ds=[],lq=chon&&!M[chon].c?lienQuan(chon):null;for(const p of DS){const n=p.n,lm=that[p.id]||p.noi;V.set(p.g.position.x,p.duoi?0:(p.ngoi>.5?2.4:2.75)*p.k,p.g.position.z+(p.duoi?.7*p.k:0)).project(may);const x=(V.x+1)/2*W,y=(1-V.y)/2*H,u=!p.g.visible?99:p.id===chon?0:p.id===ro?1:lm?2:lq?.has(p.id)?4:p===TONG||(p===PI||p.nhom)&&W>=620?6:99; /* agent cổng chỉ có nhãn lúc đang làm: tấm tên cổng dưới sàn đã nói đủ */
const k=[p.id,p.ten,lm,p.b,p.xong,p.id===chon].join('|');if(n.k!==k){n.k=k;n.e.dataset.di=p.id;n.b.textContent=p.ten||!lm&&p.nhom||M[p.id].ten;n.s.textContent=lm;n.i.textContent=lm&&p.b||'';for(const[l,co]of[['lam',lm],['xong',p.xong&&!lm],['chon',p.id===chon]])n.e.classList.toggle(l,!!co);n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}if(u<99&&V.z<1&&x>-20&&x<W+20&&y>0&&y<H)ds.push([u,x,y,n,p.duoi]);else n.an||(n.e.style.visibility='hidden',n.an=1)}
ds.sort((a,b)=>a[0]-b[0]||b[2]-a[2]);const da=[];for(const[u,x,y,n,duoi]of ds){if(!n.w){n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}const cx=Math.max(n.w/2+4,Math.min(W-n.w/2-4,x)),tr=duoi?y+7:y-n.h-9,o=[cx-n.w/2-2,tr,cx+n.w/2+2,tr+n.h+3];if(u>1&&da.some(q=>o[0]<q[2]&&o[2]>q[0]&&o[1]<q[3]&&o[3]>q[1])){n.an||(n.e.style.visibility='hidden',n.an=1);continue}da.push(o);if(n.an!==0){n.e.style.visibility='visible';n.an=0}n.e.style.transform=`translate(${Math.round(o[0]+2)}px,${Math.round(o[1])}px)`}}

/* ── Máy ảnh ── */
const GOC={canh:[.07,.72],tren:[0,.14]},GIUA=new T.Vector3(0,0,.4);let bay=null;
/* khoảng cách vừa khít: lùi dần tới khi cả văn phòng nằm trong khung, chừa chỗ cho câu kể và hàng nút */
const thu=new T.PerspectiveCamera(),goc8=[];for(const x of[-RX-.4,RX+.4])for(const z of[Z0-.4,Z1+.4])for(const y of[-.5,z<0?2.9:.6])goc8.push(new T.Vector3(x,y,z));
const dat=(goc,dich,r)=>{const[a,p]=goc;return[new T.Vector3(dich.x+r*Math.sin(p)*Math.sin(a),dich.y+r*Math.cos(p),dich.z+r*Math.sin(p)*Math.cos(a)),dich.clone()]};
const xa=(goc=GOC.canh)=>{thu.fov=may.fov;thu.aspect=may.aspect;thu.updateProjectionMatrix();const v=new T.Vector3();for(let r=26;r<190;r+=1){const[c,t]=dat(goc,GIUA,r);thu.position.copy(c);thu.lookAt(t);thu.updateMatrixWorld();if(goc8.every(q=>{v.copy(q).project(thu);return Math.abs(v.x)<.985&&v.y<1-100/H&&v.y>-1+110/H}))return r}return 190};
const bayToi=(goc,dich,r)=>{const[c,t]=dat(goc,dich,r);if(Y.matches){may.position.copy(c);dk.target.copy(t);return}bay={c0:may.position.clone(),t0:dk.target.clone(),c,t,u:0}};
const toanCanh=(g='canh')=>{theoDoi=false;bayToi(GOC[g],GIUA,xa(GOC[g]));veNut()},gan_=()=>Math.min(xa(),W<620?30:36);
const ngam=id=>{const p=NG[id],k=cua[id];if(!p&&!k)return;bayToi([dk.getAzimuthalAngle(),dk.getPolarAngle()],new T.Vector3(p?p.g.position.x:k.x,1,p?p.g.position.z:k.z),gan_())};
dk.addEventListener('start',()=>{bay=null;if(theoDoi){theoDoi=false;veNut()}});
const tia=new T.Raycaster(),tm=new T.Vector2(),vat=()=>[...DS.filter(p=>p.g.visible).map(p=>p.chup),...Object.values(cua).map(k=>k.o)];
const trung=e=>{tm.set(e.offsetX/W*2-1,1-e.offsetY/H*2);tia.setFromCamera(tm,may);const u=tia.intersectObjects(vat())[0]?.object.userData;return u?.p?.id||u?.id||null};
let nhan0=null;cv.addEventListener('pointerdown',e=>nhan0=[e.clientX,e.clientY]);cv.addEventListener('pointerup',e=>{if(nhan0&&Math.hypot(e.clientX-nhan0[0],e.clientY-nhan0[1])<5){const r=trung(e);if(r)di(r)}nhan0=null});
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const r=trung(e);if(r!==ro){ro=r;cv.style.cursor=r?'pointer':''}});cv.addEventListener('pointerleave',()=>ro=null);
const doRong=new ResizeObserver(()=>{const lan1=W===1;W=san.clientWidth;H=san.clientHeight;maVe.setSize(W,H,false);may.aspect=W/H;may.updateProjectionMatrix();if(lan1){const[c,t]=dat(GOC.canh,GIUA,xa());may.position.copy(c);dk.target.copy(t);if(W<620){theoDoi=true;veNut()}}else if(!theoDoi&&!bay)toanCanh();for(const p of DS)p.n.w=0});doRong.observe(san);

let truoc_=0,gio_=0;const dV=new T.Vector3();
/* một nhịp; hồ sơ bám tay người đang bưng */
function tien(s){if(phim&&phim.next(s).done){phim=null;veNut()}if(HS.giu)HS.g.position.copy(tayO(HS.giu))}
function khung_(t){const d=Math.min(.05,(t-truoc_)/1000||0);truoc_=t;const n=laThat?(hangSK.length>4?3:1):nhanh;gio_+=d;if(!tamDung)for(let s=d*n;s>1e-6;s-=.05)tien(Math.min(.05,s));
for(const p of DS)if(p.di||p.go||p.noiChuyen||p.cam||p.ngoi<1||p._d||that[p.id]){if(that[p.id])p.go=1;dang(p,gio_);p._d=p.di||p.go||p.noiChuyen||p.cam||p.ngoi<1}
const az=dk.getAzimuthalAngle(),nhip=.5+.5*Math.sin(gio_*3.4);HS.can.rotation.y=az;HS.co.position.x=HS.g.position.x>LO.r&&!HS.giu?-.66:.66;vongSang.visible=HS.g.visible&&!HS.giu;vongSang.position.copy(HS.g.position);vongSang.position.y+=.01;vongSang.scale.setScalar(1+nhip*.16);vongSang.material.opacity=1-nhip*.65;
if(bay){bay.u=Math.min(1,bay.u+d/.8);const k=1-(1-bay.u)**3;may.position.lerpVectors(bay.c0,bay.c,k);dk.target.lerpVectors(bay.t0,bay.t,k);if(bay.u===1)bay=null}
else if(theoDoi&&!tamDung){dV.set(HS.g.position.x,1,HS.g.position.z).sub(dk.target).multiplyScalar(Math.min(1,d*2.2));dk.target.add(dV);may.position.add(dV);const r=may.position.distanceTo(dk.target);dV.copy(may.position).sub(dk.target).multiplyScalar((gan_()-r)/r*Math.min(1,d*1.5));may.position.add(dV)}
dk.update();maVe.render(canh,may);veNhan();xinKhung()}
let choKhung=0;const xinKhung=()=>{if(!document.hidden&&!choKhung)choKhung=requestAnimationFrame(t=>{choKhung=0;khung_(t)})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(choKhung);choKhung=0}else{truoc_=performance.now();xinKhung()}});
/* cho phép thử tua nhanh rồi đọc: hồ sơ qua những bước nào, ai trao cho ai, có ai kẹt hay đi ra ngoài phòng không */
globalThis.banDo3D={tua(giay){let n=0;const ngoai=new Set();for(;n<giay&&phim;n+=.05){tien(.05);for(const p of DS){const{x,z}=p.g.position;if(!(Math.abs(x)<=RX&&z>=Z0&&z<=Z1))ngoai.add(p.id)}}return{giay:+n.toFixed(1),xong:!phim,ke:loiKe,ngoai:[...ngoai],chuaVe:DS.filter(p=>p.o!=='nha').map(p=>p.id),gap:gapNhau.splice(0),buoc:nhatKy.splice(0),hoSo:HS.g.position.toArray().map(v=>+v.toFixed(2)),vg:[VG.c?.id,VG.b,VG.that]}},ve:()=>({goi:maVe.info.render.calls,tam:maVe.info.render.triangles}),nguoi:()=>DS.map(p=>[p.id,p.di,p.g.visible,p.noi,p.ten,p.nha]),ban:()=>dsBan,dien:batDau,song:batDauSong,suKien:suKienSong,hetSong:k=>{songXong=k;songAi=null}};
