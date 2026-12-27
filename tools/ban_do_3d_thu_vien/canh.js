/* Cảnh văn phòng 3D của bản đồ hệ nghiên cứu. Nhúng vào ban_do_3d_nghien_cuu.mau.html; dùng chung CT, M, S, sc, tt, TT, NGAN.
   Mỗi cổng là một phòng có MỘT agent làm trọn; agent chuyên môn là sổ tay nghề của nó (CT.cho: agent → cổng). Đường đi sinh từ bảng nhiệm vụ thật, không viết sẵn kịch bản. */
const T=THREE,RX=16.6,Z0=-9.4,Z1=8.6,san=$('san'),nhanEl=$('nhan');
const MAU_TT={da_khoa:'#2f8a63',dat_cho_khoa:'#7fae3e',cho_nguoi:'#e0a030',agent_con_viec:'#2f73c4',cho_cong_truoc:'#8f98a6',chua_toi_luot:'#c5ccd6',khong_do:'#ffffff',loi_phan_cong:'#c8412c'};
/* màu theo vai: [chấm nhãn, sàn, áo] */
const PB={dp:['#e0a030','','#1f3d73'],agent:['#3f8fd0','','#1f8fae'],cham:['#7666c8','','#5b4bab'],hoi_dong:['#d65f55','','#a8323a'],nguoi:['#0a2148','','#f3f3ee']},SAN=['#e6dfcd','#d6e1e6','#dbe4d6'];

const canh=new T.Scene();canh.background=new T.Color('#e8eef7');
let maVe;try{maVe=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch{san.classList.add('hong');throw Error('Trình duyệt không mở được WebGL')}
maVe.setPixelRatio(Math.min(2,devicePixelRatio));maVe.shadowMap.enabled=true;maVe.shadowMap.type=T.PCFShadowMap;maVe.outputColorSpace=T.SRGBColorSpace;san.prepend(maVe.domElement);
const cv=maVe.domElement;cv.id='ve';cv.tabIndex=0;cv.setAttribute('role','application');cv.setAttribute('aria-label','Văn phòng 3D: phím trái, phải đi qua các cổng; Esc về toàn cảnh. Nội dung đầy đủ ở khung bên.');
const may=new T.PerspectiveCamera(30,1,1,300),dk=new T.OrbitControls(may,cv);Object.assign(dk,{enableDamping:true,dampingFactor:.12,minPolarAngle:.25,maxPolarAngle:1.25,minAzimuthAngle:-1.1,maxAzimuthAngle:1.1,minDistance:14,maxDistance:170,zoomToCursor:true});
canh.add(new T.HemisphereLight('#ffffff','#c9b797',2.1));const den=new T.DirectionalLight('#fff4e2',2.2);den.position.set(-16,34,20);den.castShadow=true;den.shadow.mapSize.set(2048,2048);Object.assign(den.shadow.camera,{left:-32,right:32,top:30,bottom:-30,near:1,far:90});den.shadow.bias=-.0006;den.shadow.normalBias=.04;canh.add(den);

/* ── Đồ đạc tĩnh: gộp vào MỘT lưới để nhẹ máy ── */
const tinh=[],to=(g,m)=>{g=g.index?g.toNonIndexed():g;const c=new T.Color(m),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
const hop=(x,y,z,w,h,d,m,ry=0,ds=tinh)=>{const g=new T.BoxGeometry(w,h,d);g.rotateY(ry);g.translate(x,y+h/2,z);ds.push(to(g,m))};
const tru=(x,y,z,r1,r2,h,m,ds=tinh,n=20)=>{const g=new T.CylinderGeometry(r1,r2,h,n);g.translate(x,y+h/2,z);ds.push(to(g,m))};
const qua=(x,y,z,r,m,ds=tinh,k=1)=>{const g=new T.IcosahedronGeometry(r,2);g.scale(1,k,1);g.translate(x,y,z);ds.push(to(g,m))};
const O=.4,CX=Math.ceil(RX*2/O),CZ=Math.ceil((Z1-Z0)/O),chan=new Uint8Array(CX*CZ);
const ban_=(x,z,w,d)=>{for(let i=Math.floor((x-w/2+RX)/O);i<=Math.floor((x+w/2+RX)/O);i++)for(let k=Math.floor((z-d/2-Z0)/O);k<=Math.floor((z+d/2-Z0)/O);k++)if(i>=0&&k>=0&&i<CX&&k<CZ)chan[k*CX+i]=1};
const anhChu=(w,h,ve)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');ve(g,w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t._g=g;return t};
const tam=(w,h,t,x,y,z,rx=0,ry=0,trong=false)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:trong,depthWrite:!trong}));m.position.set(x,y,z);m.rotation.set(rx,ry,0,'YXZ');canh.add(m);return m};
const CHU='"Noto Serif","Times New Roman",Times,serif';

{/* sàn gỗ */const t=anhChu(1024,1024,(g,w,h)=>{const m=['#dcb67f','#e3c08c','#d6ad74','#e8c898','#dfba86'];for(let r=0;r<16;r++)for(let x=-((r*137)%260),i=r*7;x<w;i++){const l=190+(i*61)%130;g.fillStyle=m[(i*3+r)%5];g.fillRect(x,r*64,l,64);g.strokeStyle='rgba(120,80,30,.22)';g.lineWidth=2;g.strokeRect(x,r*64,l,64);x+=l}});t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(4.2,3.5);
const s=new T.Mesh(new T.PlaneGeometry(RX*2,Z1-Z0),new T.MeshLambertMaterial({map:t}));s.rotation.x=-Math.PI/2;s.position.z=(Z0+Z1)/2;s.receiveShadow=true;canh.add(s);
hop(0,-.7,(Z0+Z1)/2,RX*2+.8,.68,Z1-Z0+.8,'#b4bdc9')}
const tuong={sau:[],trai:[],phai:[]},CT_=5.2,mTuong='#dcd3c6',mGo='#efe9df';
hop(0,0,Z0-.2,RX*2+.8,CT_,.4,mTuong,0,tuong.sau);hop(0,0,Z0+.03,RX*2,.35,.08,mGo,0,tuong.sau);hop(0,CT_,Z0-.2,RX*2+1,.16,.6,mGo,0,tuong.sau);
for(const[k,s]of[['trai',-1],['phai',1]]){const d=tuong[k],x=s*(RX+.2),L=Z1-Z0;hop(x,0,(Z0+Z1)/2,.4,CT_,L,mTuong,0,d);hop(x,CT_,(Z0+Z1)/2,.6,.16,L,mGo,0,d);hop(x-s*.23,0,(Z0+Z1)/2,.08,.35,L,mGo,0,d);
for(const z of k==='trai'?[]:[-6.4,-.4,5.6]){hop(x-s*.2,1.3,z,.1,2.9,3.2,'#f7f5f0',0,d);hop(x-s*.23,1.5,z,.1,2.5,2.8,'#cfe2f3',0,d);for(let i=0;i<6;i++)hop(x-s*.25,1.5,z-1.15+i*.46,.1,.5+((i*37)%9)*.11,.36,'#b5cbe0',0,d);hop(x-s*.29,1.5,z,.08,2.5,.1,'#f7f5f0',0,d);hop(x-s*.29,2.7,z,.08,.1,2.8,'#f7f5f0',0,d)}}
/* cây ở hai đầu lối đi giữa */
const cay=(x,z)=>{tru(x,0,z,.42,.32,.75,'#ece7dd');tru(x,.75,z,.05,.06,.6,'#7a5a3a');for(const[a,b,c,r]of[[0,1.75,0,.55],[.32,1.45,.15,.4],[-.3,1.5,-.12,.42],[.05,2.15,.05,.38]])qua(x+a,b,z+c,r,r>.41?'#3f8a45':'#55a257');ban_(x,z,.8,.8)};
[[-15.8,2.4],[15.8,-3.4],[15.8,2.2],[-9.2,-.6]].forEach(p=>cay(...p));

/* ── Bàn, ghế ── */
const ghe=(x,z,q=0)=>{const c=Math.cos(q),s=Math.sin(q),p=(a,b)=>[x+a*c+b*s,z-a*s+b*c];hop(...[p(0,0)[0],.5,p(0,0)[1]],.72,.12,.7,'#2a2d34',q);const l=p(0,-.36);hop(l[0],.72,l[1],.68,.95,.1,'#2a2d34',q);tru(x,.08,z,.05,.05,.45,'#555b66');tru(x,.02,z,.34,.38,.07,'#3a3e47')};
const ban=(x,z,doi)=>{hop(x,.98,z,2.1,.09,1,'#f5f3ee');hop(x-.8,0,z,.42,.98,.85,'#e8e5de');hop(x+.95,0,z,.08,.98,.85,'#bfc3c8');const mh=(dx,q)=>{hop(x+dx,1.22,z+.1,.86,.52,.06,'#15181e',q);hop(x+dx,1.07,z+.1,.08,.2,.06,'#9aa1ab');tru(x+dx,1.06,z+.1,.17,.17,.03,'#9aa1ab')};doi?(mh(-.42,.16),mh(.48,-.16)):mh(.05,0);
tru(x-.85,1.07,z+.2,.13,.15,.04,'#1b1e25');tru(x-.85,1.1,z+.2,.02,.02,.38,'#1b1e25');tru(x-.8,1.44,z+.16,.07,.16,.16,'#1b1e25');tru(x+.78,1.07,z-.1,.05,.05,.13,(x*7|0)%2?'#c4473c':'#26406f');hop(x+.05,1.07,z-.27,.5,.02,.17,'#d5d8dd');ghe(x,z-.95);ban_(x,z,1.9,.7);ban_(x,z-1,.5,.3)};

/* ── Người: thân gộp một khối, tay chân có khớp ── */
const NG={},DS=[],mNg=new T.MeshLambertMaterial({vertexColors:true}),gop=ds=>T.mergeGeometries(ds),da_=['#efc4a0','#e3b088','#f3cfae'],toc=['#2b1d17','#1d1a1c','#4a3022'];
const cap=(r,l,m,x,y,z,ds)=>{const g=new T.CapsuleGeometry(r,l,4,10);g.translate(x,y,z);ds.push(to(g,m))};
function nguoi(id,x,z,ph,so){const ao=PB[ph][2],da=da_[so%3],tc=toc[(so*7)%3],nu=so%2,g=new T.Group(),th=[],L=(m,c)=>{const k=new T.Mesh(m,mNg);k.castShadow=true;c.add(k);return k};
{const b=new T.CapsuleGeometry(.24,.42,6,14);b.scale(1.08,1,.72);b.translate(0,1.3,0);th.push(to(b,ao))}cap(.08,.06,da,0,1.7,0,th);qua(0,1.96,0,.2,da,th,1.12);qua(0,2.05,-.045,.215,tc,th,.92);if(nu)qua(0,1.98,-.2,.13,tc,th,1.5);
if(so%3===0){hop(-.08,1.95,.19,.12,.07,.02,'#222',0,th);hop(.08,1.95,.19,.12,.07,.02,'#222',0,th);hop(0,1.98,.195,.06,.015,.02,'#222',0,th)}hop(0,1.0,0,.42,.12,.28,'#20242e',0,th);if(ph==='dp'||ph==='nguoi')hop(.1,1.42,.17,.09,.13,.02,'#fff',0,th);
L(gop(th),g);const tay=[],chan_=[];for(const s of[-1,1]){const v=new T.Group();v.position.set(s*.32,1.56,0);const m=[];cap(.075,.28,ao,0,-.2,0,m);L(gop(m),v).castShadow=false;const kh=new T.Group();kh.position.y=-.4;const n=[];cap(.06,.24,da,0,-.16,0,n);L(gop(n),kh).castShadow=false;v.add(kh);g.add(v);tay.push([v,kh]);
const c=new T.Group();c.position.set(s*.13,.98,0);const d=[];cap(.095,.3,'#20242e',0,-.22,0,d);L(gop(d),c);const g2=new T.Group();g2.position.y=-.46;const e=[];cap(.08,.28,'#20242e',0,-.2,0,e);hop(0,-.5,.07,.15,.1,.3,'#101216',0,e);L(gop(e),g2);c.add(g2);g.add(c);chan_.push([c,g2])}
const hs=new T.Mesh(new T.BoxGeometry(.42,.05,.32),new T.MeshLambertMaterial({color:PB[ph][0]}));hs.position.set(.18,1.32,.42);hs.rotation.x=.35;hs.visible=false;hs.castShadow=true;g.add(hs);
const chup=new T.Mesh(new T.CylinderGeometry(.55,.55,2.3),new T.MeshBasicMaterial({visible:false}));chup.position.y=1.15;chup.userData.id=id;g.add(chup);
g.scale.setScalar(1.12);canh.add(g);const p=NG[id]={id,g,tay,chan:chan_,hs,chup,nha:[x,z],huong:0,ngoi:1,buoc:0,go:0,noi:'',xong:false,ph,so,dang:0};DS.push(p);veCho(p);return p}
const veCho=p=>{p.g.position.set(p.nha[0],0,p.nha[1]);p.g.rotation.y=0;p.ngoi=1;p.go=0;p.hs.visible=false;p.noi='';p.xong=false;p.dang=0;p.o='nha';dang(p,0)};
function dang(p,t){const n=p.ngoi,b=p.di?Math.sin(p.buoc):0;p.g.position.y=-.3*n+(p.di?Math.abs(Math.cos(p.buoc))*.04:0);p.chan.forEach(([a,k],i)=>{const s=(i?-1:1)*b;a.rotation.x=n?-1.5*n:s*.62;k.rotation.x=n?1.5*n:Math.max(0,-s)*.8});
p.tay.forEach(([a,k],i)=>{const s=(i?1:-1)*b,g=p.go?Math.sin(t*9+i*2+p.so)*.07:0;if(p.hs.visible&&i){a.rotation.x=-.55;k.rotation.x=-1.05}else if(n){a.rotation.x=-.62+g;k.rotation.x=-.75-g}else if(p.noiChuyen){a.rotation.x=i?-.5+Math.sin(t*4)*.2:0;k.rotation.x=i?-1.1:-.1}else{a.rotation.x=s*.55;k.rotation.x=-.25}})}

/* ── Bố trí: mỗi cổng một phòng, một agent; lối đi giữa là điều phối tổng, ba phản biện độc lập, chốt kiểm và chủ nhiệm ── */
const cua={},ZG=.1;let so=0;
const kinh=new T.MeshLambertMaterial({color:'#bcd3e6',transparent:true,opacity:.28,side:T.DoubleSide,depthWrite:false});
const vach=(x,z0,z1)=>{const k=new T.Mesh(new T.PlaneGeometry(z1-z0,1.25),kinh);k.position.set(x,.62,(z0+z1)/2);k.rotation.y=Math.PI/2;canh.add(k);hop(x,1.25,(z0+z1)/2,.1,.07,z1-z0,'#2b313b');for(let i=0;i<=2;i++)hop(x,0,z0+(z1-z0)*i/2,.09,1.25,.09,'#2b313b');for(let z=z0;z<=z1;z+=.3)ban_(x,z,.1,.1)};
function phongCong(c,x0,x1,z0,sau,mau){const x=(x0+x1)/2,s=new T.Mesh(new T.PlaneGeometry(x1-x0-.12,sau),new T.MeshLambertMaterial({color:mau}));s.rotation.x=-Math.PI/2;s.position.set(x,.014,z0+sau/2);s.receiveShadow=true;canh.add(s);
hop(x,0,z0+.25,4.9,3.4,.2,c.ky.length?'#0a2148':'#f4f0e8');ban_(x,z0+.25,4.9,.2);const t=anhChu(880,448,()=>{}),m=tam(4.7,2.39,t,x,2.08,z0+.36);m.userData.id=c.id;
cua[c.id]={t,m,c,x,z:z0+2.6};ban(x,z0+2.6,1);nguoi(c.dieu_phoi,x,z0+1.65,'dp',so++)}
{const n=Math.ceil(CT.cong.length/2),rong=RX*2-.4;[CT.cong.slice(0,n),CT.cong.slice(n)].forEach((ds,r)=>{const z0=r?3.3:Z0+.1,w=rong/ds.length;ds.forEach((c,i)=>{const x=-rong/2+i*w;phongCong(c,x,x+w,z0,5.2,SAN[(i+r)%3]);if(i)vach(x,z0,z0+4.9)})})}
ban(-5.4,ZG,1);nguoi(CT.dieu_phoi_tong,-5.4,ZG-.95,'dp',so++);
CT.vai_chung.forEach((v,i)=>{const x=-1.2+i*3.1;ban(x,ZG,0);nguoi(v.id,x,ZG-.95,v.id==='tham-dinh-dau-ra'?'cham':'hoi_dong',so++)});
if(CT.vai_nguoi.some(v=>v.id==='PI')){const x=12.2;hop(x,.98,ZG,2.2,.1,1,'#8a6a4b');hop(x,0,ZG,1.9,.98,.7,'#77583b');hop(x-.2,1.09,ZG,.42,.03,.55,'#fff');tru(x+.35,1.08,ZG,.09,.09,.16,'#c4473c');ghe(x,ZG-.95);ban_(x,ZG,2,.7);ban_(x,ZG-1,.5,.3);nguoi('nguoi:PI',x,ZG-.95,'nguoi',so++)}
/* agent chuyên môn không có ghế riêng: ai gọi tới nó thì gặp agent của cổng */
for(const a of CT.agent)if(!NG[a.id])NG[a.id]=NG[CT.cong.find(c=>c.id===CT.cho[a.id])?.dieu_phoi||CT.dieu_phoi_tong];
{const m=new T.Mesh(gop(tinh),new T.MeshLambertMaterial({vertexColors:true}));m.castShadow=m.receiveShadow=true;canh.add(m)}
const lTuong={};for(const k in tuong){const m=lTuong[k]=new T.Mesh(gop(tuong[k]),new T.MeshLambertMaterial({vertexColors:true}));m.receiveShadow=true;canh.add(m)}
/* màn hình tiến độ và bảng việc, treo tường trái phía trong */
const manHinh=tam(5.4,3.1,anhChu(1080,620,()=>{}),-RX+.12,2.9,-5.9,0,Math.PI/2),bangViec=tam(5.4,3.1,anhChu(1080,620,()=>{}),-RX+.12,2.9,-.2,0,Math.PI/2);

const ngat=(g,s,w)=>{const r=[''];for(const t of String(s).split(' ')){const u=(r[r.length-1]+' '+t).trim();g.measureText(u).width<=w?r[r.length-1]=u:r.push(t)}return r};
function veBien(){for(const c of CT.cong){const k=cua[c.id],g=k.t._g,s=tt(c.id),v=sc(c.id),m=s?MAU_TT[s]:'#5b7196',toi=['chua_toi_luot','khong_do'].includes(s),chu=toi?'#26344d':'#fff';g.fillStyle=m;g.fillRect(0,0,880,448);if(s==='khong_do'){g.strokeStyle='#26344d';g.lineWidth=8;g.setLineDash([26,18]);g.strokeRect(12,12,856,424);g.setLineDash([])}
g.fillStyle=chu;g.textAlign='left';g.font='700 176px '+CHU;g.fillText(c.id,36,176);const le=c.id.length>2?380:290;g.font='600 72px '+CHU;const ten=ngat(g,NGAN[c.id]||c.ten,880-le-30).slice(0,2);ten.forEach((d,i)=>g.fillText(d,le,(ten.length>1?100:140)+i*78));
if(s){g.font='600 58px '+CHU;g.fillText(ttTen(c.id,s),44,268);if(v?.so_tieu_chi&&s!=='chua_toi_luot'){g.fillStyle='rgba(0,0,0,.22)';g.fillRect(540,240,300,22);g.fillStyle=chu;g.fillRect(540,240,300*v.so_dat/v.so_tieu_chi,22)}}
if(c.ky.length){g.font='400 46px '+CHU;g.fillStyle=chu;ngat(g,c.id==='G2'?'Giao hồ sơ nộp Hội đồng, không cần ký':'Thông qua: '+c.ky.map(x=>vaiTen[x]).join(', '),800).slice(0,2).forEach((d,i)=>g.fillText(d,44,(s?344:268)+i*54))}k.t.needsUpdate=true}
const s=S(),g=manHinh.material.map._g;g.fillStyle='#0a2148';g.fillRect(0,0,1080,620);g.textAlign='left';g.fillStyle='#9fb6dc';g.font='36px '+CHU;g.fillText('Tiến độ đề tài',60,84);g.fillStyle='#fff';
if(s){const kh=CT.cong.filter(c=>tt(c.id)==='da_khoa').length;g.font='700 150px '+CHU;g.fillText(`${kh}/11`,60,250);g.font='44px '+CHU;g.fillText('cổng đã khoá',400,246);CT.cong.forEach((c,i)=>{g.fillStyle=MAU_TT[tt(c.id)];g.fillRect(60+i*88,300,78,34)});g.fillStyle='#ffe2a0';g.font='600 58px '+CHU;const k=s.khau_dang_mo;ngat(g,k?`Dừng ở ${k}: ${ttTen(k,tt(k)).toLowerCase()}`:'Không có khâu nào đang mở',960).forEach((d,i)=>g.fillText(d,60,440+i*70))}
else{g.font='600 60px '+CHU;g.fillText(dt<0?'Đang xem cấu trúc hệ':'Đề tài này chưa được đo',60,250)}manHinh.material.map.needsUpdate=true;
const h=bangViec.material.map._g;h.fillStyle='#8a6a4b';h.fillRect(0,0,1080,620);h.fillStyle='#fbfaf6';h.fillRect(20,20,1040,580);h.fillStyle='#0a2148';h.font='600 40px '+CHU;const cot=[['Chờ người',['cho_nguoi'],'#f6dfa8'],['Agent làm',['agent_con_viec'],'#c4dcf5'],['Chờ trước',['cho_cong_truoc','chua_toi_luot'],'#e2e5ea'],['Đã khoá',['da_khoa','dat_cho_khoa'],'#c9e6d6']];
cot.forEach(([t,ds,m],i)=>{const x=44+i*254;h.fillStyle='#0a2148';h.textAlign='left';h.font='600 38px '+CHU;h.fillText(t,x,80);if(s)CT.cong.filter(c=>ds.includes(tt(c.id))).forEach((c,j)=>{const px=x+(j%2)*116,py=108+(j>>1)*92;h.fillStyle=m;h.fillRect(px,py,106,80);h.fillStyle='#0a2148';h.font='600 38px '+CHU;h.fillText(c.id,px+16,py+53)})});bangViec.material.map.needsUpdate=true}

/* ── Tìm đường tránh bàn ghế ── */
const o_=(x,z)=>[Math.max(0,Math.min(CX-1,Math.floor((x+RX)/O))),Math.max(0,Math.min(CZ-1,Math.floor((z-Z0)/O)))],t_=(i,k)=>[(i+.5)*O-RX,(k+.5)*O+Z0];
const gan=(x,z)=>{const[i,k]=o_(x,z);for(let r=0;r<9;r++)for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++)if(Math.max(Math.abs(a),Math.abs(b))===r){const u=i+a,v=k+b;if(u>=0&&v>=0&&u<CX&&v<CZ&&!chan[v*CX+u])return[u,v]}return[i,k]};
const thong=(a,b)=>{const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.15);for(let i=0;i<=n;i++){const x=a[0]+(b[0]-a[0])*i/n,z=a[1]+(b[1]-a[1])*i/n;for(const[u,v]of[[.2,0],[-.2,0],[0,.2],[0,-.2]]){const[p,q]=o_(x+u,z+v);if(chan[q*CX+p])return false}}return true};
function duong(a,b){const s=gan(...a),e=gan(...b),tu=new Int32Array(CX*CZ).fill(-1),h=[s[1]*CX+s[0]],d=e[1]*CX+e[0];tu[h[0]]=h[0];for(let i=0;i<h.length&&tu[d]<0;i++){const u=h[i],x=u%CX,y=u/CX|0;for(const[p,q]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]]){const m=x+p,n=y+q,w=n*CX+m;if(m<0||n<0||m>=CX||n>=CZ||tu[w]>=0||chan[w]||(p&&q&&(chan[y*CX+m]||chan[n*CX+x])))continue;tu[w]=u;h.push(w)}}
if(tu[d]<0)return[b];const r=[];for(let u=d;u!==tu[u];u=tu[u])r.unshift(t_(u%CX,u/CX|0));const g=[a,...r,b],k=[];let i=0;while(i<g.length-1){let j=Math.min(g.length-1,i+60);while(j>i+1&&!thong(g[i],g[j]))j--;k.push(g[j]);i=j}return k}

/* ── Động tác: mỗi hàm là một generator, nhận số giây đã trôi ── */
function*cho(s){while(s>0)s-=yield}
function*xoay(p,q){for(;;){let d=((q-p.g.rotation.y+Math.PI*3)%(Math.PI*2))-Math.PI;const t=yield;if(Math.abs(d)<.06){p.g.rotation.y=q;return}p.g.rotation.y+=Math.sign(d)*Math.min(Math.abs(d),t*9)}}
function*di_(p,x,z){if(p.ngoi){p.go=0;while(p.ngoi>0)p.ngoi=Math.max(0,p.ngoi-(yield)*4)}p.o='';const ds=duong([p.g.position.x,p.g.position.z],[x,z]);p.di=1;for(const[u,v]of ds){for(;;){const a=u-p.g.position.x,b=v-p.g.position.z,l=Math.hypot(a,b),t=yield;if(l<.06)break;const q=Math.atan2(a,b),d=((q-p.g.rotation.y+Math.PI*3)%(Math.PI*2))-Math.PI;p.g.rotation.y+=d*Math.min(1,t*10);const s=Math.min(l,t*4.6);p.g.position.x+=a/l*s;p.g.position.z+=b/l*s;p.buoc+=s*3.1}}p.di=0}
const LUI=1.15,truoc=(p,le=.35)=>[p.nha[0]+le,p.nha[1]+.95+LUI];
function*toi(p,q,le){if(p===q||p.o===q.id)return;yield*di_(p,...truoc(q,le));p.o=q.id;yield*xoay(p,Math.PI)}
function*ve(p){if(p.o==='nha')return;p.noi='về bàn';yield*di_(p,p.nha[0]+.05,p.nha[1]);yield*xoay(p,0);while(p.ngoi<1)p.ngoi=Math.min(1,p.ngoi+(yield)*4);p.g.position.set(p.nha[0],0,p.nha[1]);p.o='nha';p.noi=''}
function*cung(...g){g=g.map(x=>(x.next(),x));while(g.length){const t=yield;g=g.filter(x=>!x.next(t).done)}}
const gapNhau=[];/* ai đã gặp ai, để phép thử thấy cổng không gặp chủ nhiệm */
function*trao(a,b,s=1){gapNhau.push(a.id+' > '+b.id);a.noiChuyen=1;yield*cho(s);a.noiChuyen=0}
/* một cổng: điều phối tổng giao → agent của cổng làm trọn → phản biện độc lập → chốt kiểm → bàn giao điều phối tổng → điều phối tổng trình chủ nhiệm */
function*chayCong(c){const tong=NG[CT.dieu_phoi_tong],dp=NG[c.dieu_phoi],v=sc(c.id),st=tt(c.id),nv=c.nhiem_vu.filter(n=>n.dieu_kien?v?.ap_dung[n.ma]===true:v?.ap_dung[n.ma]!==false),vai=[...new Set([...c.ky,...(v?.cho_nguoi||[]).flatMap(x=>String(x.vai||'').split(/[\s,/|]+/)).filter(x=>vaiTen[x])])];
congChay=c.id;lien=new Set([tong.id,dp.id]);const ke=(t)=>{loiKe=`${c.id}. ${t}`;veKe()};
ke(`Điều phối tổng giao cổng cho agent của ${c.id}`);tong.noi=`giao cổng ${c.id}`;theo=tong;yield*toi(tong,dp);yield*trao(tong,dp);yield*cung(ve(tong),cho(.3));
theo=dp;dp.go=1;dp.dang=1;for(const n of nv){ke(n.viec);dp.noi=`đang làm ${n.ma}`;yield*cho(2.4)}dp.go=0;dp.noi='';
const pb=(c.quyet_dinh.length?['giam-khao-cong','phan-bien-tranh-bien','trong-tai-tranh-bien']:['giam-khao-cong']).map(i=>NG[i]).filter(Boolean),lam=['soát từng sai sót','tìm phản đối','phân xử theo căn cứ'];pb.forEach(h=>lien.add(h.id));
ke(c.quyet_dinh.length?`Ba phản biện độc lập xét ${c.quyet_dinh.length} điểm phải quyết`:'Phản biện độc lập soát sai sót');dp.noi='đưa hồ sơ cho phản biện';
/* từng người tới, xem riêng rồi về: không ai nghe người trước nói */let veTruoc=cho(0);for(const[i,h]of pb.entries()){h.noi=`tới cổng ${c.id}`;theo=h;yield*cung(veTruoc,toi(h,dp,0));h.noi=lam[i];h.noiChuyen=1;yield*cho(1.6);h.noiChuyen=0;h.noi='';h.xong=true;veTruoc=ve(h)}
dp.noi='sửa theo phản biện';dp.go=1;yield*cung(veTruoc,cho(1.6));dp.go=0;dp.noi='';
const ck=NG['tham-dinh-dau-ra'];if(ck&&ck!==dp){lien.add(ck.id);ke('Chốt kiểm đầu ra lần cuối');theo=ck;ck.noi=`tới cổng ${c.id}`;yield*toi(ck,dp,0);ck.noi='kiểm liêm chính';yield*cho(1.2);ck.xong=true;yield*cung(ve(ck),cho(.3))}
/* cổng không gặp chủ nhiệm: bàn giao điều phối tổng; điều phối tổng đo lại, xử lý rồi mới trình */
ke(`Agent ${c.id} bàn giao, điều phối tổng đo lại và xử lý`);dp.hs.visible=true;dp.noi='bàn giao điều phối tổng';theo=dp;yield*toi(dp,tong);yield*trao(dp,tong,.8);dp.hs.visible=false;dp.xong=true;theo=tong;tong.noi='đo lại, xử lý vướng mắc';tong.go=1;yield*cung(ve(dp),cho(2));tong.go=0;tong.noi='';
let dung=false;
for(const x of vai){const n=NG['nguoi:'+x],cho_=v&&st!=='da_khoa'&&((v.cho_nguoi||[]).some(q=>String(q.vai).includes(x))||c.ky.includes(x));ke(c.id==='G2'?'Hồ sơ hoàn thiện để nộp Hội đồng Đạo đức, không cần ký':`Điều phối tổng trình ${vaiTen[x]} ${n?'xác thực':'quyết định'}`);
if(!n){tong.noi=cho_?`chờ ${vaiTen[x]}`:`trình ${vaiTen[x]}`;theo=tong;yield*cho(1.6);if(cho_)dung=true;else tong.noi='';continue}
lien.add(n.id);tong.hs.visible=true;tong.noi=`trình → ${vaiTen[x]}`;theo=tong;yield*toi(tong,n);yield*trao(tong,n,.8);tong.hs.visible=false;
if(cho_){n.noi=st==='cho_nguoi'?'chưa quyết':'chưa tới lượt quyết';n.treo=1;dung=true}else{n.noi=v?'đã xác nhận':'xem và xác thực';n.go=1;yield*cho(1.4);n.go=0;n.noi='';n.xong=true}}
if(v&&st!=='da_khoa'){ke(dung&&st==='cho_nguoi'&&c.id!=='G2'?`Đề tài đang dừng thật ở đây: chờ ${vai.map(x=>vaiTen[x]).join(' hoặc ').toLowerCase()} quyết`:`Trạng thái thật: ${ttTen(c.id,st).toLowerCase()}`);yield*cung(ve(tong),cho(3));return false}
ke('Điều phối tổng nhận kết quả, chuyển sang cổng kế tiếp');yield*ve(tong);return true}
function*chayChuoi(ds){for(const c of ds){DS.forEach(p=>{p.xong=false});const ok=yield*chayCong(c);if(!ok&&S())break}theo=null}

/* ── Việc THẬT đang chạy: cảnh đi theo từng sự kiện máy chủ gửi về, thay cho mô phỏng ── */
const hangSK=[];let songAi=null,songXong=false;
const nhanLam=(id,chu)=>{const p=NG[id];if(!p)return;p.viecThat=chu;if(!p.di)p.noi=chu;p.go=p.ngoi>.5?1:0;lien.add(id)};
function*chaySong(chinh){const A=NG[chinh],T0=NG[CT.dieu_phoi_tong];lien=new Set([chinh]);const P=NG['nguoi:PI'];if(P){T0.noi='nhận việc của chủ nhiệm';theo=T0;yield*toi(T0,P);yield*trao(P,T0,.8);yield*ve(T0)}if(A!==T0){T0.noi='giao việc';theo=T0;yield*toi(T0,A);yield*trao(T0,A);yield*ve(T0)}theo=A;nhanLam(chinh,A.viecThat||'đang đọc lời giao');
for(;;){const e=hangSK.shift();if(!e){if(songXong)break;yield;continue}const a=NG[e.ai]||A,b=NG[e.den];
if(e.loai==='giao'){if(!b||a===b){nhanLam(a.id,'nhờ trợ lý: '+(e.chu||'việc phụ'));continue}a.go=0;a.noi='giao việc → '+tenA(e.den);b.xong=false;theo=a;yield*toi(a,b);yield*trao(a,b);nhanLam(b.id,b.viecThat||e.chu||'nhận việc');yield*ve(a);if(a.viecThat)nhanLam(a.id,'đợi '+tenA(e.den));theo=b}
else if(e.loai==='xong'&&b&&a!==b){a.go=0;a.viecThat='';a.hs.visible=true;a.noi='trả kết quả → '+tenA(e.den);theo=a;yield*toi(a,b);yield*trao(a,b,.6);a.hs.visible=false;a.xong=true;yield*ve(a);nhanLam(b.id,'đọc kết quả');theo=b}}
DS.forEach(p=>{p.go=0;p.viecThat='';if(p!==A&&!p.di)p.noi=''});if(A===T0&&P){A.hs.visible=true;A.noi='báo cáo chủ nhiệm';theo=A;yield*toi(A,P);yield*trao(A,P,.8);A.hs.visible=false}yield*ve(A);A.noi='';A.xong=true;theo=null}
function batDauSong(chinh){datLai();DS.forEach(p=>p.viecThat='');hangSK.length=0;songAi=chinh;songXong=false;loiKe=tenA(chinh)+' đang làm việc bác sĩ giao';veKe();phim=chaySong(chinh);tamDung=false;theoDoi=true;veNut()}
function suKienSong(e){if(e.loai==='lam'){nhanLam(NG[e.ai]?e.ai:songAi,e.chu)}else if(e.loai!=='noi')hangSK.push(e)}
let phim=null,congChay=null,lien=new Set(),loiKe='',theo=null,nhanh=1,tamDung=false,theoDoi=true,that={};
const veKe=()=>{const k=$('ke');k.classList.toggle('that',!!songAi);k.textContent=(songAi?'Việc thật. ':'Mô phỏng. ')+(loiKe||'Bấm một cổng để xem việc được giao thế nào')};
function datLai(){phim=null;congChay=null;lien=new Set();theo=null;loiKe='';DS.forEach(p=>{p.treo=0;p.noiChuyen=0;p.di=0;veCho(p)});veKe()}
function batDau(id){if(songAi)return;datLai();const i=CT.cong.findIndex(c=>c.id===id);phim=chayChuoi(i<0?CT.cong:[CT.cong[i]]);tamDung=false;veNut()}

/* ── Nhãn ── */
const nh={};for(const p of DS){const e=document.createElement('button');e.className='n';e.tabIndex=-1;e.dataset.di=p.id;e.innerHTML=`<i style="background:${PB[p.ph][0]}"></i><span><b></b><small></small></span>`;e.querySelector('b').textContent=M[p.id].ten;nhanEl.append(e);nh[p.id]={e,b:e.querySelector('b'),s:e.querySelector('small'),k:'',w:0,h:0}}
const V=new T.Vector3();let W=1,H=1,ro=null;
function veNhan(){const ds=[],lq=chon&&!M[chon].c?lienQuan(chon):null;for(const p of DS){const n=nh[p.id],lm=that[p.id]||p.noi;V.set(p.g.position.x,p.ngoi>.5?2.35:2.75,p.g.position.z).project(may);const x=(V.x+1)/2*W,y=(1-V.y)/2*H,u=p.id===chon?0:p.id===ro?1:that[p.id]?2:p.noi?3:p.xong&&congChay?5:lq?.has(p.id)?4:lien.has(p.id)?6:M[p.id].loai==='tong'?7:!lq&&!congChay&&M[p.id].loai!=='dp'?9:99;
const k=lm+'|'+(p.xong?1:0)+(p.id===chon?1:0);if(n.k!==k){n.k=k;n.s.textContent=lm;n.e.classList.toggle('lam',!!lm);n.e.classList.toggle('treo',!!p.treo);n.e.classList.toggle('xong',p.xong&&!lm);n.e.classList.toggle('chon',p.id===chon);n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}if(u<99&&V.z<1&&x>-20&&x<W+20&&y>0&&y<H)ds.push([u,p,x,y,n]);else n.an||(n.e.style.visibility='hidden',n.an=1)}
ds.sort((a,b)=>a[0]-b[0]||b[3]-a[3]);const da=[];for(const[u,p,x,y,n]of ds){if(!n.w){n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}const cx=Math.max(n.w/2+4,Math.min(W-n.w/2-4,x)),o=[cx-n.w/2-2,y-n.h-9,cx+n.w/2+2,y-6];if(u>1&&da.some(q=>o[0]<q[2]&&o[2]>q[0]&&o[1]<q[3]&&o[3]>q[1])){n.an||(n.e.style.visibility='hidden',n.an=1);continue}da.push(o);if(n.an!==0){n.e.style.visibility='visible';n.an=0}n.e.style.transform=`translate(${Math.round(o[0]+2)}px,${Math.round(o[1])}px)`}}

/* ── Máy ảnh ── */
const GOC={canh:[.42,.86],thang:[0,1.02],tren:[0,.55]},GIUA=new T.Vector3(0,0,-.4);let bay=null;
/* khoảng cách vừa khít: lùi dần tới khi cả văn phòng nằm trong khung, chừa chỗ cho câu kể và hàng nút */
const thu=new T.PerspectiveCamera(),goc8=[];for(const x of[-RX-.5,RX+.5])for(const z of[Z0-.5,Z1+.5])for(const y of[-.7,z<0?CT_:2.8])goc8.push(new T.Vector3(x,y,z));
const xa=(goc=GOC.canh)=>{thu.fov=may.fov;thu.aspect=may.aspect;thu.updateProjectionMatrix();const v=new T.Vector3();for(let r=30;r<165;r+=1.5){const[c,t]=dat(goc,GIUA,r);thu.position.copy(c);thu.lookAt(t);thu.updateMatrixWorld();if(goc8.every(q=>{v.copy(q).project(thu);return Math.abs(v.x)<.98&&v.y<1-110/H&&v.y>-1+130/H}))return r}return 165};
const dat=(goc,dich,r)=>{const[a,p]=goc;return[new T.Vector3(dich.x+r*Math.sin(p)*Math.sin(a),dich.y+r*Math.cos(p),dich.z+r*Math.sin(p)*Math.cos(a)),dich.clone()]};
const bayToi=(goc,dich,r)=>{const[c,t]=dat(goc,dich,r);if(Y.matches){may.position.copy(c);dk.target.copy(t);return}bay={c0:may.position.clone(),t0:dk.target.clone(),c,t,u:0}};
const toanCanh=(g='canh')=>{theoDoi=false;bayToi(GOC[g],GIUA,xa(GOC[g]));veNut()};
const ngam=id=>{const p=NG[id],k=cua[id];if(!p&&!k)return;const d=p?new T.Vector3(p.g.position.x,1,p.g.position.z):new T.Vector3(k.x,1,k.z);bayToi([dk.getAzimuthalAngle(),dk.getPolarAngle()],d,Math.min(xa(),W<620?28:34))};
dk.addEventListener('start',()=>{bay=null;if(theoDoi){theoDoi=false;veNut()}});
const tia=new T.Raycaster(),tm=new T.Vector2();const vat=()=>[...DS.map(p=>p.chup),...Object.values(cua).map(k=>k.m)];
const trung=e=>{tm.set(e.offsetX/W*2-1,1-e.offsetY/H*2);tia.setFromCamera(tm,may);return tia.intersectObjects(vat())[0]?.object.userData.id||null};
let nhan0=null;cv.addEventListener('pointerdown',e=>nhan0=[e.clientX,e.clientY]);cv.addEventListener('pointerup',e=>{if(nhan0&&Math.hypot(e.clientX-nhan0[0],e.clientY-nhan0[1])<5){const r=trung(e);if(r)di(r)}nhan0=null});
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const r=trung(e);if(r!==ro){ro=r;cv.style.cursor=r?'pointer':''}});cv.addEventListener('pointerleave',()=>ro=null);
const doRong=new ResizeObserver(()=>{const lan1=W===1;W=san.clientWidth;H=san.clientHeight;maVe.setSize(W,H,false);may.aspect=W/H;may.updateProjectionMatrix();if(lan1){const[c,t]=dat(GOC.canh,GIUA,xa());may.position.copy(c);dk.target.copy(t)}for(const k in nh)nh[k].w=0});doRong.observe(san);

let truoc_=0,gio_=0;const dV=new T.Vector3();
function khung_(t){const d=Math.min(.05,(t-truoc_)/1000||0);truoc_=t;if(phim&&!tamDung){let s=d*nhanh;while(s>0){const b=Math.min(.05,s);s-=b;if(phim.next(b).done){phim=null;theo=null;veNut();break}}gio_+=d*nhanh}else gio_+=d;
for(const p of DS)if(p.di||p.go||p.noiChuyen||p.ngoi<1||p._d||that[p.id]){if(that[p.id])p.go=1;dang(p,gio_);p._d=p.di||p.go||p.noiChuyen||p.ngoi<1}
if(bay){bay.u=Math.min(1,bay.u+d/.8);const k=1-(1-bay.u)**3;may.position.lerpVectors(bay.c0,bay.c,k);dk.target.lerpVectors(bay.t0,bay.t,k);if(bay.u===1)bay=null}
else if(theoDoi&&theo&&!tamDung){dV.set(theo.g.position.x,1,theo.g.position.z).sub(dk.target).multiplyScalar(Math.min(1,d*2.2));dk.target.add(dV);may.position.add(dV);const r=may.position.distanceTo(dk.target),m=Math.min(xa(),W<620?28:36);dV.copy(may.position).sub(dk.target).multiplyScalar((m-r)/r*Math.min(1,d*1.5));may.position.add(dV)}
dk.update();const az=dk.getAzimuthalAngle();lTuong.phai.visible=az<.12;lTuong.trai.visible=manHinh.visible=bangViec.visible=az>-.12;
maVe.render(canh,may);veNhan();xinKhung()}
let choKhung=0;const xinKhung=()=>{if(!document.hidden&&!choKhung)choKhung=requestAnimationFrame(t=>{choKhung=0;khung_(t)})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(choKhung);choKhung=0}else{truoc_=performance.now();xinKhung()}});
/* cho phép thử tua nhanh mô phỏng; trả về vị trí và câu kể để kiểm không ai kẹt */
globalThis.banDo3D={tua(giay){let n=0;for(;n<giay&&phim;n+=.05)if(phim.next(.05).done){phim=null;theo=null;veNut()}return{giay:+n.toFixed(1),xong:!phim,ke:loiKe,ngoai:DS.filter(p=>{const{x,z}=p.g.position;return!(Math.abs(x)<=RX&&z>=Z0&&z<=Z1)}).map(p=>p.id),chuaVe:DS.filter(p=>p.o!=='nha').map(p=>p.id),gap:gapNhau.splice(0)}},ve:()=>({goi:maVe.info.render.calls,tam:maVe.info.render.triangles})};
