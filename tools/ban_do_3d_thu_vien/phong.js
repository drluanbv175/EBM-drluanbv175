/* Căn phòng của bản đồ hệ nghiên cứu: chất liệu, ánh sáng, sàn, tường, đồ đạc, người. Ở đây CHỈ dựng hình; ai đi đâu, làm gì nằm ở canh.js.
   Bác sĩ 28/12/2026: «Kết hợp chỉnh sửa giao diện phông nền, giao diện, không gian bản đồ thể hiện sự sắc nét và trung thực». Theo ảnh mẫu bác sĩ gửi:
   sàn gỗ, tường be, cửa sổ nhìn ra thành phố, kệ sách, bảng dán giấy, màn hình tiến độ. Mọi chữ, số, màu trong phòng đọc từ số đo thật (canh.js đưa vào):
   màn hình tường, bảng dán giấy, màu thảm, màn hình trên bàn; đồng hồ và trời ngoài cửa sổ theo giờ máy này. Không có vật nào nói điều hệ chưa đo. */
const T=THREE,RX=17.4,Z0=-8.5,Z1=9.1,CAO=3.5,P2=Math.PI/2,san=$('san'),nhanEl=$('nhan'),CHU='"Noto Serif","Times New Roman",Times,serif';

/* ── Bộ vẽ ── */
const canh=new T.Scene();
let maVe;try{maVe=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch{san.classList.add('hong');throw Error('Trình duyệt không mở được WebGL')}
/* vẽ dày hơn điểm ảnh của màn hình rồi thu lại thì cạnh mới mịn; máy đuối thì giamNet() hạ dần */
let net=Math.min(3,Math.max(2,devicePixelRatio));
maVe.setPixelRatio(net);maVe.shadowMap.enabled=true;maVe.shadowMap.type=T.PCFShadowMap;maVe.shadowMap.autoUpdate=false/* bóng chỉ dựng lại khi có người động */;maVe.outputColorSpace=T.SRGBColorSpace;
maVe.toneMapping=7/* Neutral: giữ đúng màu trạng thái */;maVe.toneMappingExposure=1.04;san.prepend(maVe.domElement);
const cv=maVe.domElement;cv.id='ve';cv.tabIndex=0;cv.setAttribute('role','application');
cv.setAttribute('aria-label','Văn phòng 3D: phím trái, phải đi qua các cổng; Esc về toàn cảnh. Nội dung đầy đủ ở khung bên.');
const may=new T.PerspectiveCamera(14,1,1,500),dk=new T.OrbitControls(may,cv);
Object.assign(dk,{enableDamping:true,dampingFactor:.12,minPolarAngle:.12,maxPolarAngle:1.22,minAzimuthAngle:-1.1,maxAzimuthAngle:1.1,minDistance:24,maxDistance:330,zoomToCursor:true});

/* ── Chất liệu theo vật lý ──
   Gói three đóng sẵn có phần tô MeshStandardMaterial nhưng không xuất lớp ấy ra; khai lại đúng các ô nó đọc, khỏi đóng gói lại thư viện. */
class ChatLieu extends Object.getPrototypeOf(T.MeshLambertMaterial){
constructor(o){super();this.isMeshStandardMaterial=true;this.type='MeshStandardMaterial';this.defines={STANDARD:''};const m=new T.MeshLambertMaterial();
for(const k of['color','emissive','normalScale','envMapRotation'])this[k]=m[k];
Object.assign(this,{roughness:.7,metalness:0,map:null,lightMap:null,lightMapIntensity:1,aoMap:null,aoMapIntensity:1,emissiveIntensity:1,emissiveMap:null,bumpMap:null,bumpScale:1,normalMap:null,
normalMapType:0,displacementMap:null,displacementScale:1,displacementBias:0,roughnessMap:null,metalnessMap:null,alphaMap:null,envMap:null,envMapIntensity:1,wireframe:false,wireframeLinewidth:1,
wireframeLinecap:'round',wireframeLinejoin:'round',flatShading:false,fog:true});this.setValues(o)}}
const chat=(o,nham=.7,kim=0)=>new ChatLieu({roughness:nham,metalness:kim,...o});
const but=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d')};
const anhTu=g=>{const t=new T.CanvasTexture(g.canvas);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;t._g=g;return t},anhChu=(w,h)=>anhTu(but(w,h));
const doc_=(g,h,ds)=>{const n=g.createLinearGradient(0,0,0,h);ds.forEach(([a,m])=>n.addColorStop(a,m));return n};
/* số giả ngẫu nhiên cố định: lần nào mở cũng cùng một căn phòng */
let hat=11;const rn=()=>(hat=hat*16807%2147483647)/2147483647;

/* phông sau phòng: trời nhạt chuyển sắc, cùng tông với nền trang */
{const g=but(16,512);g.fillStyle=doc_(g,512,[[0,'#f3f8fe'],[.45,'#e4edf9'],[1,'#cfdff4']]);g.fillRect(0,0,16,512);canh.background=anhTu(g)}
/* ánh sáng: một căn phòng có dãy cửa sổ và đèn trần để đồ vật phản chiếu, nắng xiên từ phía trước bên trái */
{const g=but(1024,512);g.fillStyle=doc_(g,512,[[0,'#d6dade'],[.3,'#cdd0d0'],[.5,'#c3bdb2'],[.55,'#a98f6e'],[1,'#8f7554']]);g.fillRect(0,0,1024,512);
g.fillStyle='#ffffff';for(let i=0;i<7;i++)g.fillRect(24+i*146,46,96,30);for(let i=0;i<4;i++)g.fillRect(80+i*250,142,150,86);
const m=anhTu(g);m.mapping=303/* EquirectangularReflectionMapping */;canh.environment=m;canh.environmentIntensity=.82}
canh.add(new T.HemisphereLight('#ffffff','#c9ab84',.62));
const den=new T.DirectionalLight('#fff6ea',2.45);den.position.set(-17,36,21);den.castShadow=true;den.shadow.mapSize.set(4096,4096);den.shadow.radius=2.4;
Object.assign(den.shadow.camera,{left:-25,right:25,top:20,bottom:-20,near:1,far:90});den.shadow.bias=-.0005;den.shadow.normalBias=.035;canh.add(den);

/* ── Khối ── đồ đạc tĩnh cùng chất liệu gộp vào MỘT lưới cho nhẹ máy */
const gop=ds=>T.mergeGeometries(ds),LOAI={nham:chat({vertexColors:true},.78),bong:chat({vertexColors:true},.36),kim:chat({vertexColors:true},.32,.85),la:chat({vertexColors:true,side:T.DoubleSide},.62)};
const to=(g,m,l='nham')=>{g=g.index?g.toNonIndexed():g;const c=new T.Color(m),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);
g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');g.loai=l;return g};
/* hộp bo cạnh: cạnh bắt sáng như đồ thật, mặt vẫn phẳng */
const boHop=(w,h,d,r=Math.min(.045,Math.min(w,h,d)*.3))=>{const g=new T.BoxGeometry(1,1,1,3,3,3),p=g.attributes.position,n=g.attributes.normal,v=new T.Vector3(),k=[w/2-r,h/2-r,d/2-r];
for(let i=0;i<p.count;i++){const q=[p.getX(i),p.getY(i),p.getZ(i)];v.set(...q.map(a=>Math.abs(a)>.4?Math.sign(a):0)).normalize();n.setXYZ(i,v.x,v.y,v.z);
p.setXYZ(i,Math.sign(q[0])*k[0]+v.x*r,Math.sign(q[1])*k[1]+v.y*r,Math.sign(q[2])*k[2]+v.z*r)}return g};
const hop=(ds,x,y,z,w,h,d,m,l,q=0,r)=>{const g=boHop(w,h,d,r);if(q)g.rotateY(q);g.translate(x,y+h/2,z);ds.push(to(g,m,l))};
const tru=(ds,x,y,z,a,b,h,m,l,n=28)=>{const g=new T.CylinderGeometry(a,b,h,n);g.translate(x,y+h/2,z);ds.push(to(g,m,l))};
const qua=(ds,x,y,z,r,m,l,k=1,n=24)=>{const g=new T.SphereGeometry(r,n,Math.max(8,n*.7|0));g.scale(1,k,1);g.translate(x,y,z);ds.push(to(g,m,l))};
const nhong=(ds,r,l_,m,x,y,z,l)=>{const g=new T.CapsuleGeometry(r,l_,8,18);g.translate(x,y,z);ds.push(to(g,m,l))};
/* đặt một món vào phòng: thu phóng, quay, dời, rồi chờ gộp theo chất liệu */
const TINH={},bo_=(ds,x=0,z=0,q=0,k=1,kho=TINH)=>{for(const g of ds){if(k!==1)g.scale(k,k,k);if(q)g.rotateY(q);g.translate(x,0,z);(kho[g.loai]??=[]).push(g)}};
const lapTinh=(kho,cha=canh)=>{for(const l in kho){const m=new T.Mesh(gop(kho[l]),LOAI[l]);m.castShadow=m.receiveShadow=true;cha.add(m)}};
const tam=(w,h,vl,x,y,z,rx=0,ry=0,cha=canh)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),vl);m.position.set(x,y,z);m.rotation.x=rx;m.rotation.y=ry;cha.add(m);return m};

/* ── Chỗ bị chắn, để người đi không xuyên bàn ghế ── */
const O=.4,CX=Math.ceil(RX*2/O),CZ=Math.ceil((Z1-Z0)/O),chan=new Uint8Array(CX*CZ),CHAN_DE=[];
const ban_=(x,z,w,d,bong=true)=>{for(let i=Math.floor((x-w/2+RX)/O);i<=Math.floor((x+w/2+RX)/O);i++)for(let k=Math.floor((z-d/2-Z0)/O);k<=Math.floor((z+d/2-Z0)/O);k++)if(i>=0&&k>=0&&i<CX&&k<CZ)chan[k*CX+i]=1;if(bong)CHAN_DE.push([x,z,w,d])};

/* ── Sàn gỗ ghép thanh: mỗi thanh một sắc, có thớ, mạch ghép mảnh ── */
const vanGo=(co,hang,nen,dam,sang)=>{const g=but(co,co),h=co/hang;g.fillStyle=nen;g.fillRect(0,0,co,co);
for(let r=0;r<hang;r++){const y=r*h;let x=-rn()*co*.3;while(x<co){const w=co*(.24+rn()*.2),s=rn();g.fillStyle=s<.5?`rgba(${dam},${.03+s*.26})`:`rgba(${sang},${(s-.5)*.36})`;g.fillRect(x,y,w,h);
for(let i=0;i<16;i++){const q=y+rn()*h,d=rn()*h*.12-h*.06;g.strokeStyle=`rgba(${dam},${.05+rn()*.11})`;g.lineWidth=co/2048*(.7+rn()*1.8);g.beginPath();g.moveTo(x+3,q);g.bezierCurveTo(x+w*.33,q+d,x+w*.66,q-d,x+w-3,q+d*.4);g.stroke()}
g.fillStyle=`rgba(${dam},.5)`;g.fillRect(x+w-co/1400,y,co/900,h);x+=w}g.fillStyle=`rgba(${dam},.42)`;g.fillRect(0,y,co,co/1100);g.fillStyle=`rgba(${sang},.35)`;g.fillRect(0,y+co/1000,co,co/1500)}
const t=anhTu(g);t.wrapS=t.wrapT=T.RepeatWrapping;return t};
{const t=vanGo(2048,20,'#e4c8a0','132,94,56','255,243,222');t.repeat.set(RX*2/8.4,(Z1-Z0)/8.4);const s=tam(RX*2,Z1-Z0,chat({map:t},.52),0,0,(Z0+Z1)/2,-P2);s.receiveShadow=true}
{const ds=[];hop(ds,0,-.62,(Z0+Z1)/2,RX*2+.9,.6,Z1-Z0+.9,'#b9c4d2','nham',0,.05);hop(ds,0,-.03,Z1+.2,RX*2+.86,.06,.4,'#cfd8e3','bong');bo_(ds)}

/* ── Tường ── bên nào quay lưng về phía người xem thì tự ẩn, không che phòng */
const TUONG={sau:new T.Group(),trai:new T.Group(),phai:new T.Group()};for(const k in TUONG)canh.add(TUONG[k]);
const sonTuong=(()=>{const g=but(8,256);g.fillStyle=doc_(g,256,[[0,'#efe7dc'],[.55,'#e9dfd2'],[.88,'#dfd3c3'],[1,'#cbbca8']]);g.fillRect(0,0,8,256);return chat({map:anhTu(g)},.9)})();
/* mỗi bức: mặt trong sơn be, chân tường và phào trắng, đỉnh dày nhìn thấy từ trên */
const dungTuong=(cha,rong,x,z,q)=>{const g=new T.Group(),ds=[],kho={};const m=tam(rong,CAO,sonTuong,0,CAO/2,.01,0,0,g);m.receiveShadow=true;
hop(ds,0,0,-.16,rong+.6,CAO+.05,.3,'#d9cfc1');hop(ds,0,0,.05,rong,.24,.07,'#f7f5f0','bong');hop(ds,0,.24,.035,rong,.03,.04,'#e8e3da','bong');hop(ds,0,CAO-.02,-.1,rong+.6,.12,.46,'#f7f5f0','bong');hop(ds,0,CAO-.16,.05,rong,.08,.07,'#f2eee6','bong');
bo_(ds,0,0,0,1,kho);lapTinh(kho,g);g.position.set(x,0,z);g.rotation.y=q;cha.add(g);return g};
const tSau=dungTuong(TUONG.sau,RX*2,0,Z0,0),tTrai=dungTuong(TUONG.trai,Z1-Z0,-RX,(Z0+Z1)/2,P2),tPhai=dungTuong(TUONG.phai,Z1-Z0,RX,(Z0+Z1)/2,-P2);

/* trời và thành phố ngoài cửa sổ: sáng, chiều, tối theo giờ máy này */
const troi=anhChu(512,640),veTroi=(h=new Date().getHours())=>{const g=troi._g,toi=h>=19||h<5,chieu=h===17||h===18||h===5,luu=hat;
g.fillStyle=doc_(g,640,toi?[[0,'#0f1f3d'],[.7,'#2b426b'],[1,'#53648a']]:chieu?[[0,'#7fa3cf'],[.55,'#f0c29a'],[1,'#f6dcc0']]:[[0,'#8fc0ec'],[.6,'#d3e8f7'],[1,'#eff6fb']]);g.fillRect(0,0,512,640);hat=99;
if(!toi)for(let i=0;i<7;i++){const x=rn()*512,y=40+rn()*220;g.fillStyle=`rgba(255,255,255,${.25+rn()*.3})`;for(let k=0;k<6;k++){g.beginPath();g.ellipse(x+k*22-60,y+rn()*14,34,13+rn()*8,0,0,7);g.fill()}}
for(const[lop,mau,cao]of[[0,toi?'#263a5e':chieu?'#c9a998':'#b4cbe0',300],[1,toi?'#1a2a48':chieu?'#a98a83':'#8fadc8',220]])for(let x=-10;x<512;){const w=36+rn()*46,k=cao*(.55+rn()*.6),y=640-k-lop*10;g.fillStyle=mau;g.fillRect(x,y,w,k+20);
for(let a=y+10;a<630;a+=15)for(let b=x+6;b<x+w-7;b+=11)if(rn()<(toi?.4:.7)){g.fillStyle=toi?`rgba(255,221,150,${.45+rn()*.5})`:'rgba(255,255,255,.3)';g.fillRect(b,a,5,7)}x+=w+3}hat=luu;troi.needsUpdate=true};veTroi();
const vlTroi=new T.MeshBasicMaterial({map:troi}),cuaSo_=(cha,x,rong=2.7)=>{const g=new T.Group(),ds=[],kho={},h=1.92,y=1.24;tam(rong,h,vlTroi,0,y+h/2,.03,0,0,g);
for(const s of[-1,1])hop(ds,s*(rong/2+.05),y-.08,.06,.13,h+.16,.12,'#fbfaf7','bong');hop(ds,0,y+h,.06,rong+.24,.13,.12,'#fbfaf7','bong');hop(ds,0,y+h*.5,.05,rong,.06,.07,'#fbfaf7','bong');hop(ds,0,y,.05,.07,h,.07,'#fbfaf7','bong');
hop(ds,0,y-.14,.15,rong+.46,.1,.36,'#fbfaf7','bong');bo_(ds,0,0,0,1,kho);lapTinh(kho,g);g.position.x=x;cha.add(g)};

/* ── Đồ đạc ── */
const SACH=['#c8553d','#2f6fb0','#e0a030','#2f8a63','#efe6d2','#7b5ea7','#33415c','#b8860b','#5c8a8a'];
const keSach=(rong=2.6,cao=2.7)=>{const ds=[];hop(ds,0,0,-.02,rong,cao,.12,'#f3efe8');for(const s of[-1,1])hop(ds,s*(rong/2-.03),0,.2,.07,cao,.5,'#faf8f3','bong');const n=Math.round(cao/.54);
for(let r=0;r<=n;r++)hop(ds,0,r*(cao-.06)/n,.2,rong-.04,.06,.48,'#faf8f3','bong');for(let r=0;r<n;r++){let u=-rong/2+.12;while(u<rong/2-.2){if(rn()<.07){u+=.2;continue}const b=.05+rn()*.06,c=.3+rn()*.12;hop(ds,u+b/2,r*(cao-.06)/n+.06,.2,b,c,.32,SACH[rn()*SACH.length|0],rn()<.4?'bong':'nham',0,.008);u+=b+.006}}return ds};
/* cây: chậu sứ, lá cong mọc quanh thân */
const cay=(k=1)=>{const ds=[];tru(ds,0,0,0,.33,.24,.56,'#f4f1ea','bong');tru(ds,0,.5,0,.29,.29,.04,'#5b4433');for(let i=0;i<46;i++){const g=new T.PlaneGeometry(.3+rn()*.12,.72+rn()*.3,2,5),p=g.attributes.position,d=.72;
for(let j=0;j<p.count;j++){const v=p.getY(j)/d+.5,w=Math.sin(Math.min(1,Math.max(0,v*.92+.05))*Math.PI);p.setXYZ(j,p.getX(j)*Math.max(.06,w),v*d,Math.abs(p.getX(j))*.5-v*v*.3)}
g.rotateX(-.25-rn()*.95);g.rotateY(rn()*6.283);g.translate(0,.62+rn()*1.0,0);g.computeVertexNormals();ds.push(to(g,['#3f7f45','#4f9a55','#5fae62','#336f3d'][i&3],'la'))}
for(let i=0;i<5;i++)tru(ds,Math.sin(i*1.26)*.07,.5,Math.cos(i*1.26)*.07,.015,.022,1.0,'#5d7a44');ds.forEach(g=>k!==1&&g.scale(k,k,k));return ds};
const datCay=(x,z,k=1)=>{bo_(cay(k),x,z,rn()*6);ban_(x,z,.8*k,.8*k)};
const ghe=(x,z,q,k=1,lung=.98)=>{const ds=[],D='#2b2f38';hop(ds,0,.5,0,.72,.11,.68,D,'nham',0,.045);hop(ds,0,.66,-.35,.66,lung-.04,.08,D,'nham',0,.035);for(const s of[-1,1]){hop(ds,s*.38,.78,-.02,.07,.045,.42,'#20232a','bong');hop(ds,s*.38,.55,-.02,.045,.25,.05,'#3a3e47','kim')}
tru(ds,0,.14,0,.04,.05,.38,'#8d95a1','kim');for(let i=0;i<5;i++){const g=boHop(.36,.045,.07);g.translate(.18,.12,0);g.rotateY(i*1.2566+.3);ds.push(to(g,'#5a616d','kim'));qua(ds,Math.cos(i*1.2566+.3)*.34,.05,-Math.sin(i*1.2566+.3)*.34,.05,'#1d2027','bong',1,12)}bo_(ds,x,z,q,k);ban_(x,z,.4*k,.4*k)};
/* bàn của một cổng: hai màn hình, bàn phím, đèn, cốc; màn hình sáng theo trạng thái cổng nên trả về để tô */
const banCong=(x,z,q,i)=>{const ds=[];hop(ds,0,.96,0,2.15,.075,1.02,'#fbfaf6','bong',0,.02);hop(ds,0,.935,0,2.11,.03,.98,'#c9a271','nham');hop(ds,-.8,0,.02,.44,.94,.84,'#eceae4','bong');for(const y of[.08,.37,.66])hop(ds,-.8,y,.45,.4,.26,.02,'#f7f5f0','bong');for(const y of[.2,.49,.78])hop(ds,-.8,y,.465,.14,.02,.02,'#9aa3af','kim');
for(const s of[-.42,.42])hop(ds,1,0,s,.06,.94,.06,'#aeb5bf','kim');hop(ds,1,.02,0,.06,.05,.9,'#aeb5bf','kim');hop(ds,.1,1.035,-.3,.62,.025,.2,'#e7e9ec','bong');qua(ds,.56,1.05,-.3,.045,'#e7e9ec','bong',.5,14);
const vl=chat({color:'#1b2230',emissive:'#000000'},.25),MH=[];for(const[u,r]of[[-.44,.17],[.44,-.17]]){hop(ds,u,1.2,.12,.84,.5,.035,'#14171d','bong',r,.015);hop(ds,u,1.06,.1,.05,.2,.04,'#a3aab4','kim');tru(ds,u,1.035,.1,.15,.16,.02,'#a3aab4','kim');
const m=new T.Mesh(new T.PlaneGeometry(.79,.45),vl);const a=q+r+Math.PI,c=Math.cos(q),s=Math.sin(q),lx=u-Math.sin(r)*.0195,lz=.12-Math.cos(r)*.0195;m.position.set(x+lx*c+lz*s,1.45,z-lx*s+lz*c);m.rotation.y=a;canh.add(m);MH.push(m)}
if(i%3===0){tru(ds,-.92,1.035,.24,.1,.11,.025,'#23272f','kim');tru(ds,-.92,1.05,.24,.014,.014,.42,'#23272f','kim',10);const g=new T.CylinderGeometry(.05,.13,.16,20);g.rotateZ(-.6);g.translate(-.86,1.5,.2);ds.push(to(g,'#23272f','bong'))}
if(i%3===1){tru(ds,.93,1.035,.3,.055,.048,.12,['#c4473c','#2f73c4','#2f8a63'][i%4%3],'bong');}else hop(ds,.86,1.035,.26,.26,.05+i%4*.02,.34,'#fffdf6','nham',.12);
bo_(ds,x,z,q);ban_(x,z,1.9,.75);ghe(x-Math.sin(q)*.98,z-Math.cos(q)*.98,q);return{vl,MH}};

/* ── Người ── thân tròn theo số đo từng vòng, tay chân có khớp; mặt, tóc, áo khác nhau để phân biệt */
const NG={},DS=[],mNg=chat({vertexColors:true},.74),PB={tong:['#e0a030','#23365f'],dp:['#3f8fd0','#2b7a9b'],pb:['#7d5bb8','#6a4c9c'],nguoi:['#0a2148','#f7f6f1']},AO_CONG=['#2b7a9b','#3b7d6a','#4a6fa5','#8a5a44','#5b6f8f'],DA=['#efc7a4','#e2b28c','#f4d2b2','#d9a57d'],TOC=['#241a16','#17161a','#3d2a1f','#5a5550'];
/* vòng: [cao, nửa rộng, nửa dày] từ dưới lên */
const than=(ds,vong,m,l)=>{const g=new T.CylinderGeometry(1,1,1,28,vong.length-1,true),p=g.attributes.position,n=vong.length-1;for(let i=0;i<p.count;i++){const v=vong[Math.round((p.getY(i)+.5)*n)],a=Math.atan2(p.getX(i),p.getZ(i));p.setXYZ(i,Math.sin(a)*v[1],v[0],Math.cos(a)*v[2])}g.computeVertexNormals();ds.push(to(g,m,l))};
const dauNguoi=(ds,da,toc,kieu)=>{const y=1.95,g=new T.SphereGeometry(.186,30,22),p=g.attributes.position;for(let i=0;i<p.count;i++){const a=p.getY(i)/.186,h=a<0?1-.22*Math.pow(-a,1.4):1;p.setXYZ(i,p.getX(i)*h,p.getY(i)*1.2,p.getZ(i)*(a<0?1-.08*-a:1)*1.04)}g.computeVertexNormals();g.translate(0,y,0);ds.push(to(g,da));
for(const s of[-1,1]){qua(ds,s*.182,y-.01,-.01,.038,da,'nham',1.45,14);qua(ds,s*.068,y+.02,.164,.031,'#fbfaf7','bong',.78,16);qua(ds,s*.066,y+.019,.185,.0175,'#2a1f1a','bong',1,12);const m=boHop(.07,.012,.018,.005);m.rotateZ(s*-.12);m.translate(s*.07,y+.078,.172);ds.push(to(m,toc))}
{const m=new T.SphereGeometry(.026,14,10);m.scale(.85,1.35,1);m.translate(0,y-.028,.192);ds.push(to(m,da))}hop(ds,0,y-.106,.17,.074,.014,.018,'#b0655a','nham',0,.006);
/* tóc ôm đầu; kiểu 1 búi, kiểu 2 dài ngang vai, kiểu 3 rẽ bên */
const t=new T.SphereGeometry(.202,30,16,0,Math.PI*2,0,1.72),q=t.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,q.getZ(i)*1.05);t.scale(1,1.2,1);t.rotateX(kieu===3?-.86:-1);t.translate(0,y+.018,-.014);ds.push(to(t,toc,'bong'));
if(kieu===1)qua(ds,0,y+.13,-.2,.088,toc,'bong');if(kieu===2){const h=new T.CapsuleGeometry(.165,.16,8,20);h.scale(1,1,.62);h.translate(0,y-.1,-.09);ds.push(to(h,toc,'bong'))}if(kieu===3){const h=boHop(.17,.05,.08,.024);h.rotateZ(.32);h.translate(.055,y+.17,.115);ds.push(to(h,toc,'bong'))}
if(kieu===0||kieu===3&&toc!==TOC[1])for(const s of[-1,1]){for(const k of[-1,1])hop(ds,s*.068,y+.022+k*.034-.004,.192,.088,.008,.008,'#2a2d34','kim',0,.002);for(const k of[-1,1])hop(ds,s*.068+k*.043,y-.014,.192,.007,.072,.008,'#2a2d34','kim',0,.002);hop(ds,s*.16,y+.02,.09,.007,.008,.19,'#2a2d34','kim',0,.002)}};
function nguoi(id,nha,ph,q=0,k=1){const so=DS.length,bacSi=ph==='nguoi',ao=ph==='dp'?AO_CONG[so%AO_CONG.length]:PB[ph][1],da=DA[so*5%4],toc=bacSi?TOC[3]:TOC[so*7%3],quan=ph==='tong'?'#23365f':'#2b303b',g=new T.Group();
const L=(ds,c,bong=true)=>{const m=new T.Mesh(gop(ds),mNg);m.castShadow=bong;m.receiveShadow=true;c.add(m);return m},th=[];
than(th,bacSi?[[.6,.235,.17],[.8,.235,.17],[.98,.222,.165],[1.14,.222,.162],[1.32,.246,.17],[1.46,.262,.158],[1.55,.215,.128],[1.62,.092,.085]]:[[.93,.2,.15],[1.02,.206,.153],[1.16,.212,.155],[1.32,.24,.165],[1.46,.256,.155],[1.55,.21,.126],[1.62,.09,.083]],ao);
if(!bacSi)hop(th,0,.94,0,.39,.05,.3,'#1d2027','bong',0,.02);{const c=new T.CylinderGeometry(.066,.074,.2,20);c.translate(0,1.69,0);th.push(to(c,da))}dauNguoi(th,da,toc,ph==='pb'?[3,2,0][so%3]:so%4);
/* cổ áo, thẻ tên; bác sĩ áo trắng, điều phối tổng áo vest cà vạt */
for(const s of[-1,1]){const c=boHop(.13,.032,.05,.012);c.rotateZ(s*-.8);c.rotateY(s*.35);c.translate(s*.06,1.6,.115);th.push(to(c,ph==='tong'||bacSi?'#ffffff':'#f0f2f5'))}
if(ph==='tong'||bacSi){hop(th,0,1.3,.158,.09,.3,.02,bacSi?'#cfe0f2':'#ffffff','nham',0,.008);hop(th,0,1.28,.172,.042,.3,.016,bacSi?'#2f73c4':'#b8480f','bong',0,.008)}if(bacSi){hop(th,.14,1.32,.158,.1,.1,.014,'#eceae3','nham',0,.006);hop(th,.12,1.38,.17,.016,.09,.012,'#2f73c4','bong',0,.004)}
if(ph!=='tong'){hop(th,-.12,1.27,.166,.085,.115,.012,'#ffffff','bong',0,.005);hop(th,-.12,1.35,.17,.085,.03,.01,PB[ph][0],'bong',0,.004)}
L(th,g);const tay=[],chan_=[];for(const s of[-1,1]){const v=new T.Group(),m=[],n=[],kh=new T.Group();v.position.set(s*.29,1.5,0);qua(m,0,-.01,0,.082,ao);nhong(m,.07,.25,ao,0,-.19,0);L(m,v,false);kh.position.y=-.38;nhong(n,.057,.2,ao,0,-.13,0);tru(n,0,-.275,0,.056,.056,.03,'#ffffff');
{const h=new T.SphereGeometry(.055,16,12);h.scale(.8,1.35,.62);h.translate(0,-.345,.005);n.push(to(h,da))}L(n,kh,false);v.add(kh);g.add(v);tay.push([v,kh]);
const c=new T.Group(),d=[],g2=new T.Group(),e=[];c.position.set(s*.112,.96,0);nhong(d,.094,.3,quan,0,-.2,0);L(d,c);g2.position.y=-.45;nhong(e,.076,.28,quan,0,-.19,0);{const h=boHop(.135,.09,.3,.036);h.translate(0,-.47,.065);e.push(to(h,'#1c1b1e','bong'))}L(e,g2);c.add(g2);g.add(c);chan_.push([c,g2])}
const p={id,g,tay,chan:chan_,nha,k,q0:q,buoc:0,ph,so,ten:''},chup=new T.Mesh(new T.CylinderGeometry(.55,.55,2.3),new T.MeshBasicMaterial({visible:false}));chup.position.y=1.15;chup.userData.p=p;p.chup=chup;g.add(chup);
g.scale.setScalar(1.14*k);canh.add(g);NG[id]=p;DS.push(p);veCho(p);return p}
/* o: đang ở đâu ('nha', 'cong') · noi, b: lời và số bước trên nhãn · kieu: 'treo' đang đợi người này, 'con' còn việc chưa chạy, '' đang làm · cam: đang bưng hồ sơ · go: đang làm tại bàn */
const veCho=p=>{p.g.position.set(p.nha[0],0,p.nha[1]);p.g.rotation.y=p.q0;Object.assign(p,{ngoi:1,go:0,cam:0,di:0,noiChuyen:0,noi:'',b:0,ten:'',dung:'',kieu:'',xong:false,o:'nha'});dang(p,0)};
function dang(p,t){const n=p.ngoi,b=p.di?Math.sin(p.buoc):0;p.g.position.y=-.3*n*p.k+(p.di?Math.abs(Math.cos(p.buoc))*.04:0);p.chan.forEach(([a,k],i)=>{const s=(i?-1:1)*b;a.rotation.x=n?-1.5*n:s*.62;k.rotation.x=n?1.5*n:Math.max(0,-s)*.8});
p.tay.forEach(([a,k],i)=>{const s=(i?1:-1)*b,g=p.go?Math.sin(t*9+i*2+p.so)*.07:0;if(p.cam){a.rotation.x=-.6;k.rotation.x=-1}else if(n){a.rotation.x=-.62+g;k.rotation.x=-.75-g}else if(p.noiChuyen){a.rotation.x=i?-.7+Math.sin(t*4)*.2:0;k.rotation.x=i?-1:-.1}else{a.rotation.x=s*.55;k.rotation.x=-.25}})}

/* ── Đồ trang trí: sát tường và góc phòng, không nằm trên lối đi ── */
cuaSo_(tSau,-14.1);cuaSo_(tSau,6.15);cuaSo_(tSau,10.1);cuaSo_(tSau,14.1);for(const z of[-4.6,3.2])cuaSo_(tTrai,z);for(const z of[-3.2,4.6])cuaSo_(tPhai,z);
{const ds=keSach(2.7,2.7);bo_(ds,-RX+.12,6.35,P2);ban_(-RX+.35,6.35,.6,2.6)}
{const ds=[];/* tủ máy chủ */for(const u of[-.62,.62]){hop(ds,u,0,.32,1.12,2.5,.66,'#1b1f27','bong');for(let r=0;r<9;r++){hop(ds,u,.2+r*.25,.655,1,.19,.02,'#2b313c','nham',0,.006);qua(ds,u+.4,.295+r*.25,.67,.016,r%4?'#4fd08a':'#5db0f0','bong',1,8)}}bo_(ds,RX-.1,-6.2+12.4,-P2);ban_(RX-.45,6.2,.8,2.5)}
for(const[x,z,k]of[[-RX+.85,Z0+.95,1.25],[RX-.85,Z0+.95,1.25],[-RX+.8,8.15,1.1],[RX-.8,8.2,1.1],[-2.36,Z0+.72,.86],[2.36,Z0+.72,.86]])datCay(x,z,k);
/* kệ thấp dưới màn hình tường */
{const ds=[];for(const x of[-11.8,-7.08])for(const s of[-1]){hop(ds,x,0,Z0+.34,.9,.95,.5,'#f3f0ea','bong');hop(ds,x,.95,Z0+.34,.96,.05,.56,'#c9a271','nham');for(const y of[.1,.52])hop(ds,x,y,Z0+.6,.8,.36,.02,'#e6e2da','bong');hop(ds,x+s*.18,1,Z0+.34,.34,.05,.26,'#2f6fb0','bong',.2);hop(ds,x+s*.16,1.05,Z0+.34,.3,.04,.24,'#efe6d2','nham',-.1)}bo_(ds);ban_(-11.8,Z0+.34,.8,.4);ban_(-7.08,Z0+.34,.8,.4)}
/* đồng hồ treo tường chạy giờ thật */
const DONG_HO=(()=>{const g=new T.Group(),ds=[],kho={},dia=new T.CylinderGeometry(.46,.46,.07,48);dia.rotateX(P2);ds.push(to(dia,'#2a2f39','bong'));const mat=new T.CylinderGeometry(.41,.41,.075,48);mat.rotateX(P2);ds.push(to(mat,'#fffefa','nham'));
for(let i=0;i<12;i++){const v=boHop(.025,i%3?.05:.09,.012,.004);v.translate(0,.35,.042);v.rotateZ(-i*Math.PI/6);ds.push(to(v,'#1c2433'))}bo_(ds,0,0,0,1,kho);lapTinh(kho,g);const kim=(d,r)=>{const v=boHop(r,d,.014,.005);v.translate(0,d/2-.04,.05);const m=new T.Mesh(to(v,'#1c2433'),mNg);g.add(m);return m};
const o={g,h:kim(.24,.036),p:kim(.33,.024)};g.position.set(-3.62,2.62,.06);tSau.add(g);return o})();
const chinhGio=()=>{const n=new Date(),p=n.getMinutes()+n.getSeconds()/60;DONG_HO.h.rotation.z=-(n.getHours()%12+p/60)*Math.PI/6;DONG_HO.p.rotation.z=-p*Math.PI/30};chinhGio();

/* ── Bảng trên tường: canh.js ghi số đo thật vào ── */
const khungBang=(cha,x,y,w,h,vien,day=.07)=>{const ds=[],kho={};hop(ds,0,y-h/2-.06,.05,w+.12,h+.12,day,vien,'bong');bo_(ds,x,0,0,1,kho);lapTinh(kho,cha)};
const MAN=anhChu(1536,592),BANG_=anhChu(1792,704),TO=anhChu(640,832);
khungBang(tSau,0,2.3,5.2,2,'#12151b');tam(5.2,2,new T.MeshBasicMaterial({map:MAN}),0,2.3,.1,0,0,tSau);
khungBang(tSau,-7.55,2.28,5.4,2.12,'#8a6440');tam(5.4,2.12,chat({map:BANG_},.45),-7.55,2.28,.1,0,0,tSau);{const ds=[],kho={};hop(ds,-7.55,1.1,.16,5,.05,.18,'#b9c0c9','kim');bo_(ds,0,0,0,1,kho);lapTinh(kho,tSau)}
khungBang(tTrai,-.7,2.2,1.6,2.08,'#0f2447');tam(1.6,2.08,chat({map:TO},.6),-.7,2.2,.1,0,0,tTrai);
