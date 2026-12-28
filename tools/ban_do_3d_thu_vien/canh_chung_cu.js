/* Cảnh 3D của bản đồ hệ chứng cứ. Nhúng vào ban_do_3d_chung_cu.mau.html; dùng chung CT, M, D, chon, TT, tt, veNut, di với khuôn trang.
   Ba dãy là ba chặng, tám phòng, mỗi phòng một agent. Điều phối tổng ở sảnh đi giao việc từng phòng, nhận kết quả rồi báo bác sĩ (áo trắng).
   Khi có việc thật thì cảnh đi theo sự kiện máy chủ gửi về.
   Bác sĩ 28/12/2026: biển mỗi phòng chép nội dung thật (chữ HTML căng theo mặt biển nên luôn nét), đồ vật trong phòng nói bằng số đo thật
   (đèn, chồng giấy, lọ thuốc), hồ sơ trong khay bấm để đọc, kéo sang bàn Điều phối tổng để giao. */
const T=THREE,X0=-24,X1=13.2,Z0=-18.6,Z1=19.4,san=$('san'),nhanEl=$('nhan'),CHU='"Noto Serif","Times New Roman",Times,serif';
const MAU={khan:'#c8412c',can_quyet:'#e0a030',cho_bac_si:'#f1dca6',con_viec:'#2f73c4',so_cu:'#8f98a6',khong_do:'#ffffff',dat:'#2f8a63'},TOI=['cho_bac_si','khong_do','can_quyet'];
const AO={nguoi:'#fbfaf5',dp:'#1f3d73',0:'#1f7fa3',1:'#a86a16',2:'#2c7d56'},SAN=['#cfe0ec','#efe2c2','#cfe5d6'],CHAM={nguoi:'#0a2148',dp:'#1f3d73',0:'#2a9cc4',1:'#e0a030',2:'#2f8a63'};
const canh=new T.Scene();canh.background=new T.Color('#dfe9ee');
let maVe;try{maVe=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})}catch{san.classList.add('hong');throw Error('Trình duyệt không mở được WebGL')}
maVe.setPixelRatio(Math.min(2,devicePixelRatio));maVe.shadowMap.enabled=true;maVe.shadowMap.type=T.PCFShadowMap;maVe.outputColorSpace=T.SRGBColorSpace;san.prepend(maVe.domElement);
const cv=maVe.domElement;cv.tabIndex=0;cv.setAttribute('role','application');cv.setAttribute('aria-label','Văn phòng 3D: phím trái, phải đi qua các phòng; Esc về toàn cảnh. Nội dung đầy đủ ở khung bên.');
const may=new T.PerspectiveCamera(16,1,1,600),dk=new T.OrbitControls(may,cv);Object.assign(dk,{enableDamping:true,dampingFactor:.12,minPolarAngle:.2,maxPolarAngle:1.15,minAzimuthAngle:-1,maxAzimuthAngle:1,minDistance:26,maxDistance:340,zoomToCursor:true});
canh.add(new T.HemisphereLight('#ffffff','#b9c6c4',2.2));const den=new T.DirectionalLight('#fff6e8',2);den.position.set(-20,40,24);den.castShadow=true;den.shadow.mapSize.set(2048,2048);Object.assign(den.shadow.camera,{left:-34,right:34,top:34,bottom:-34,near:1,far:110});den.shadow.bias=-.0006;den.shadow.normalBias=.04;canh.add(den);

/* ── Đồ đạc tĩnh gộp một lưới ── */
const tinh=[],to=(g,m)=>{g=g.index?g.toNonIndexed():g;const c=new T.Color(m),n=g.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++)a.set([c.r,c.g,c.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));g.deleteAttribute('uv');return g};
const hop=(x,y,z,w,h,d,m,ds=tinh,q=0)=>{const g=new T.BoxGeometry(w,h,d);g.rotateY(q);g.translate(x,y+h/2,z);ds.push(to(g,m))},tru=(x,y,z,a,b,h,m,ds=tinh)=>{const g=new T.CylinderGeometry(a,b,h,20);g.translate(x,y+h/2,z);ds.push(to(g,m))},qua=(x,y,z,r,m,ds=tinh,k=1)=>{const g=new T.IcosahedronGeometry(r,2);g.scale(1,k,1);g.translate(x,y,z);ds.push(to(g,m))},cap=(r,l,m,x,y,z,ds)=>{const g=new T.CapsuleGeometry(r,l,4,10);g.translate(x,y,z);ds.push(to(g,m))},gop=ds=>T.mergeGeometries(ds);
const O=.4,CX=Math.ceil((X1-X0)/O),CZ=Math.ceil((Z1-Z0)/O),chan=new Uint8Array(CX*CZ),ban_=(x,z,w,d)=>{for(let i=Math.floor((x-w/2-X0)/O);i<=Math.floor((x+w/2-X0)/O);i++)for(let k=Math.floor((z-d/2-Z0)/O);k<=Math.floor((z+d/2-Z0)/O);k++)if(i>=0&&k>=0&&i<CX&&k<CZ)chan[k*CX+i]=1};
const anh=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t._g=c.getContext('2d');return t},tam=(w,h,t,x,y,z,rx,trong)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:!!trong,depthWrite:!trong}));m.position.set(x,y,z);m.rotation.x=rx;canh.add(m);return m};
const gach=(w,h,a,b,o)=>{const t=anh(128,128),g=t._g;g.fillStyle=a;g.fillRect(0,0,128,128);g.strokeStyle=b;g.lineWidth=3;g.strokeRect(0,0,128,128);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(w/o,h/o);return t};
const san_=(x,z,w,h,a,b,o,y=.02)=>{const s=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshLambertMaterial({map:gach(w,h,a,b,o)}));s.rotation.x=-Math.PI/2;s.position.set(x,y,z);s.receiveShadow=true;canh.add(s);return s};
san_((X0+X1)/2,(Z0+Z1)/2,X1-X0,Z1-Z0,'#eef2f1','#dde5e4',1.6,0);hop((X0+X1)/2,-.7,(Z0+Z1)/2,X1-X0+.6,.68,Z1-Z0+.6,'#93a7ac');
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
p.tay.forEach(([a,k],i)=>{const s=(i?1:-1)*b,g=p.go||p.ranh?Math.sin(t*(p.go?9:6)+i*2+p.so)*(p.go?.07:.045):0;if(p.hs.visible){a.rotation.x=-.55;k.rotation.x=-1.05}else if(n||p.go){a.rotation.x=-.62+g;k.rotation.x=-.75-g}else if(p.noiChuyen){a.rotation.x=i?-.5+Math.sin(t*4)*.2:0;k.rotation.x=i?-1.1:-.1}else{a.rotation.x=s*.55;k.rotation.x=-.25}})}

/* ── Bố trí phòng ── */
const DAY=i=>CT.khau[i].chang,VT=i=>{const c=DAY(i),d=CT.khau.findIndex(k=>k.chang===c);return[i-d,CT.khau.filter(k=>k.chang===c).length]},BUOC=i=>28.8/VT(i)[1],RONG=i=>BUOC(i)-.5,PX=i=>-16+BUOC(i)*(VT(i)[0]+.5),PZ=i=>-13.4+DAY(i)*13.6,BZ=2.5,cua={},vtBang=i=>[PX(i)+RONG(i)/2-1.5,PZ(i)+BZ];
const DONG=[],DEN={},kinh=[],phat=(m,x,y,z,id)=>{const k=new T.Mesh(m,new T.MeshBasicMaterial({color:'#c5ccd6'}));k.position.set(x,y,z);canh.add(k);(DEN[id]||(DEN[id]=[])).push(k);return k},cau=r=>new T.IcosahedronGeometry(r,2);
/* một chồng đồ vật có số lượng theo số đo thật, nhiều hơn chỗ chứa thì đầy chồng */
const chong=(id,n,g,m,dat_)=>{const v=new T.MeshLambertMaterial({color:m});cua[id].chong=Array.from({length:n},(_,i)=>{const k=new T.Mesh(g,v);dat_(k,i);k.castShadow=true;k.visible=false;canh.add(k);return k})};
const sach=(x,z,w,h)=>{hop(x,0,z,w,h,.55,'#7a5a3e');for(let r=0;r<Math.floor(h/.62);r++){hop(x,.12+r*.62,z+.05,w-.16,.5,.52,'#5d4330');let u=-w/2+.14,i=r*5;while(u<w/2-.2){const b=.1+(i*7%5)*.022,c=.32+(i*3%4)*.04;hop(x+u+b/2,.13+r*.62,z+.12,b,c,.46,['#c8553d','#2f73c4','#e0a030','#2f8a63','#f1ead8','#7b5ea7','#3f4c63'][i*5%7]);u+=b+.015;i++}}};
/* đồ nghề riêng của từng phòng: nhìn là biết phòng làm gì */
const DO={
quet(x,z){tru(x-2.9,0,z-1.5,.75,.85,.3,'#54667a');tru(x-2.9,.3,z-1.5,.1,.13,1.15,'#8a98a6');const g=new T.Group(),d=[],c=new T.SphereGeometry(.92,20,8,0,Math.PI*2,0,1.05);c.scale(1,.62,1);c.rotateX(-Math.PI/2);c.translate(0,0,.5);d.push(to(c,'#f4f7fa'));const q=new T.CylinderGeometry(.03,.03,.95,8);q.rotateX(Math.PI/2);q.translate(0,0,.35);d.push(to(q,'#3b4757'));qua(0,0,.85,.09,'#c8412c',d);const m=new T.Mesh(gop(d),new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide}));m.rotation.x=-.45;m.castShadow=true;g.add(m);g.position.set(x-2.9,1.75,z-1.5);canh.add(g);DONG.push(t=>g.rotation.y=Math.sin(t*.45)*1.3);
hop(x+3.6,0,z-1.3,1.2,.75,.95,'#d9dfe4');ban_(x-2.9,z-1.5,1.3,1.3);ban_(x+3.6,z-1.3,1,.8);chong('quet',18,new T.BoxGeometry(.72,.055,.52),'#fffdf5',(o,i)=>{o.position.set(x+3.6+Math.sin(i*5)*.04,.79+i*.062,z-1.3+Math.cos(i*3)*.03);o.rotation.y=Math.sin(i*2.3)*.14})},
thuoc(x,z){hop(x-3,0,z-2.1,2.4,2.1,.6,'#e8eef2');for(let r=0;r<3;r++){hop(x-3,.16+r*.66,z-1.85,2.2,.5,.2,'#b9cbd6');for(let i=0;i<7;i++){const u=x-3.95+i*.31;tru(u,.2+r*.66,z-1.68,.1,.1,.28,['#e0a030','#f7f7f3','#2f9c7a','#5d8fd0'][(i+r*2)%4]);tru(u,.48+r*.66,z-1.68,.075,.075,.09,'#fff')}}ban_(x-3,z-2.1,2.2,.6);
hop(x+3.5,0,z-.9,1.5,.8,1,'#f5f3ee');ban_(x+3.5,z-.9,1.3,.8);const l=new T.CylinderGeometry(.13,.13,.42,14);chong('thuoc',8,l,'#c8412c',(o,i)=>o.position.set(x+3.02+(i%4)*.32,1.01,z-1.1+(i/4|0)*.4));
tru(x-1.35,0,z-2.3,.06,.08,1.5,'#8a98a6');const b=phat(cau(.2),x-1.35,1.65,z-2.3,'thuoc');DONG.push(t=>b.scale.setScalar(b._bao?1+Math.abs(Math.sin(t*3))*.55:1))},
toan_van(x,z){sach(x-3.05,z-2.2,2.3,2.5);sach(x+3.5,z-2.2,1.6,2.5);ban_(x-3.05,z-2.2,2.2,.6);ban_(x+3.5,z-2.2,1.5,.6);
/* sách mở trên giá đọc */tru(x+3.5,0,z-.4,.08,.3,.95,'#77583b');for(const s of[-1,1]){const g=new T.BoxGeometry(.5,.05,.62);g.rotateZ(s*.16);g.rotateX(.45);g.translate(x+3.5+s*.25,1.08,z-.4);tinh.push(to(g,'#fffdf5'))}ban_(x+3.5,z-.4,.8,.6)},
tham_dinh(x,z){const X=x-4;tru(X,0,z-1.2,.75,.85,.18,'#77583b');tru(X,.18,z-1.2,.07,.1,2.1,'#c9a24a');qua(X,2.34,z-1.2,.13,'#c9a24a');ban_(X,z-1.2,2,1.1);const g=new T.Group(),d=[];hop(0,-.03,0,2.3,.07,.09,'#c9a24a',d);const dia=[-1,1].map(s=>{const e=new T.Group(),f=[];for(const u of[-.24,.24]){const q=new T.CylinderGeometry(.012,.012,.75,5);q.rotateZ(u*.62);q.translate(u*.5,-.37,0);f.push(to(q,'#8a7436'))}tru(0,-.8,0,.42,.3,.09,'#dcb95e',f);s<0?qua(0,-.6,0,.17,'#2f8a63',f):hop(0,-.71,0,.27,.27,.27,'#c8412c',f);const m=new T.Mesh(gop(f),mNg);m.castShadow=true;e.add(m);e.position.x=s*1.1;g.add(e);return e});g.add(new T.Mesh(gop(d),mNg));g.position.set(X,2.3,z-1.2);canh.add(g);DONG.push(t=>{const a=Math.sin(t*.8)*.09;g.rotation.z=a;dia.forEach(e=>e.rotation.z=-a)});
/* bốn cột là bốn bậc tin cậy GRADE, sáng tới bậc của khuyến cáo đang xét */for(let i=0;i<4;i++){const h=.5+i*.42,k=phat(new T.BoxGeometry(.5,h,.5),x+3.5+i*.64,h/2+.12,z-1.5,'tham_dinh');k.castShadow=true}hop(x+4.46,0,z-1.5,2.7,.12,.9,'#54667a');ban_(x+4.46,z-1.5,2.6,.7)},
rut_bai(x,z){for(let i=0;i<3;i++){hop(x-5+i*.95,0,z-2.1,.88,1.7,.8,'#8b9bab');for(let r=0;r<3;r++){hop(x-5+i*.95,.1+r*.54,z-1.68,.76,.46,.04,'#a9b7c4');hop(x-5+i*.95,.36+r*.54,z-1.64,.24,.05,.04,'#3b4757')}}ban_(x-4.05,z-2.1,2.8,.7);
/* kính lúp */const v=new T.Mesh(new T.RingGeometry(.57,.72,32),new T.MeshLambertMaterial({color:'#1f3d73',side:T.DoubleSide})),m=new T.Mesh(new T.CircleGeometry(.6,28),new T.MeshBasicMaterial({color:'#bfe0f2',transparent:true,opacity:.55,side:T.DoubleSide})),c=new T.Mesh(new T.CylinderGeometry(.08,.1,.95,10),new T.MeshLambertMaterial({color:'#77583b'})),g=new T.Group();c.position.y=-1.1;g.add(v,m,c);g.position.set(x+4.6,1.75,z-1.3);g.rotation.z=-.4;canh.add(g);DONG.push(t=>g.position.y=1.75+Math.sin(t*1.3)*.09);tru(x+4.35,0,z-1.3,.35,.4,.2,'#54667a');ban_(x+4.5,z-1.3,1,.6);
/* cổng soi trên băng chuyền */for(const s of[-1,1])hop(x+1+s*.02,0,z+BZ+s*.68,.3,1.55,.16,'#3b4757');hop(x+1,1.5,z+BZ,.4,.2,1.55,'#3b4757');for(const s of[-.35,.35])phat(cau(.13),x+1.24,1.62,z+BZ+s,'rut_bai')},
dung_bang(x,z){/* đèn quyết định: xanh áp dụng, vàng cân nhắc, xám chưa nên làm */tru(x-3.1,0,z-1.6,.42,.5,.14,'#3a3e47');tru(x-3.1,.1,z-1.6,.08,.08,.8,'#555b66');hop(x-3.1,.85,z-1.6,.78,2,.42,'#20242e');for(let i=0;i<3;i++)phat(cau(.25),x-3.1,2.5-i*.62,z-1.4,'dung_bang');ban_(x-3.1,z-1.6,.9,.6);
hop(x+3.5,0,z-1.3,1.5,.85,1.05,'#e4e6e3');hop(x+3.5,.85,z-1.4,1.3,.35,.8,'#3b4757');hop(x+3.5,.9,z-.72,.85,.04,.6,'#fffdf5');ban_(x+3.5,z-1.2,1.4,1);const g=new T.Mesh(new T.BoxGeometry(.8,.03,.55),new T.MeshLambertMaterial({color:'#fffdf5'}));canh.add(g);DONG.push(t=>{const u=(t*.22)%1;g.position.set(x+3.5,.98,z-1+Math.min(1,u*2)*.35);g.visible=u<.8})},
dong_bo(x,z){['Hệ thống','EndNote','Obsidian'].forEach((ten,i)=>{const X=x-3.6+i*1.18;for(let r=0;r<3;r++){tru(X,.1+r*.44,z-1.8,.44,.44,.38,'#c3cedb');}phat(new T.CylinderGeometry(.44,.44,.13,24),X,1.47,z-1.8,'dong_bo');const t=anh(256,64),g=t._g;g.font='600 44px '+CHU;g.textAlign='center';g.fillStyle='#0a2148';g.fillText(ten,128,46);tam(1.15,.29,t,X,.03,z-1.05,-Math.PI/2,true)});ban_(x-2.42,z-1.8,3.2,.8);
const p=[0,1].map(()=>phat(cau(.09),0,0,0,'_mach'));p.forEach(m=>m.material.color.set('#2f73c4'));DONG.push(t=>p.forEach((m,i)=>{const u=(t*.5+i*.5)%1;m.position.set(x-3.6+u*2.36,1.62+Math.abs(Math.sin(u*Math.PI*2))*.35,z-1.8)}));sach(x+3.6,z-2.1,1.4,1.9);ban_(x+3.6,z-2.1,1.3,.6)},
tra_kham(x,z){hop(x-3,.55,z-1.6,2.5,.2,1,'#f7fbfd');for(const a of[-1.1,1.1])for(const b of[-.35,.35])hop(x-3+a,0,z-1.6+b,.08,.55,.08,'#8a98a6');hop(x-3.9,.75,z-1.6,.6,.14,.75,'#bcd9ea');hop(x-2.6,.74,z-1.6,1.6,.04,1.02,'#9fd0c0');ban_(x-3,z-1.6,2.4,1);
/* người bệnh ngồi trước bàn */const X=x+3.25,Zz=z-.75;ghe(X,Zz);const n=new T.Group(),d=[];{const b=new T.CapsuleGeometry(.24,.42,6,14);b.scale(1.05,1,.72);b.translate(0,1,0);d.push(to(b,'#c97b63'))}qua(0,1.66,0,.2,'#efc4a0',d,1.12);qua(0,1.75,-.05,.215,'#8f8f8f',d,.92);for(const s of[-.13,.13]){hop(s,.6,.25,.17,.17,.6,'#3f4c63',d);hop(s,.08,.5,.16,.55,.17,'#3f4c63',d)}const m=new T.Mesh(gop(d),mNg);m.castShadow=true;n.add(m);n.position.set(X,.06,Zz);n.rotation.y=-.75;canh.add(n);ban_(X,Zz,.9,.9);DONG.push(t=>n.rotation.y=-.75+Math.sin(t*.7)*.09);
/* cây đo huyết áp */tru(x-1.4,0,z-2,.3,.34,.06,'#3a3e47');tru(x-1.4,.05,z-2,.04,.04,1.35,'#8a98a6');hop(x-1.4,1.3,z-2,.5,.6,.12,'#e8eef2');phat(new T.BoxGeometry(.38,.34,.02),x-1.4,1.65,z-1.92,'tra_kham')}};
/* biển: tấm nền 3D, chữ là HTML căng đúng bốn góc của mặt biển */
const NGHIENG=.5,CAO=3.9,PTK=44,BIEN={};
function dungBien(id,x,z,w){const y0=1.15,g=new T.BoxGeometry(w+.22,CAO+.22,.16);g.rotateX(-NGHIENG);const dy=Math.cos(NGHIENG)*CAO/2,dz=-Math.sin(NGHIENG)*CAO/2;g.translate(x,y0+dy,z+dz-.1);tinh.push(to(g,'#2b3950'));for(const s of[-1,1]){const c=new T.CylinderGeometry(.08,.08,2.6,10);c.translate(x+s*(w/2-.6),1.3,z-.35);tinh.push(to(c,'#8a98a6'))}
const m=new T.Mesh(new T.PlaneGeometry(w,CAO),new T.MeshBasicMaterial({color:'#fff'}));m.rotation.x=-NGHIENG;m.position.set(x,y0+dy,z+dz);m.userData.id=id;canh.add(m);const e=document.createElement('div');e.className='bien';e.style.width=w*PTK+'px';e.style.height=CAO*PTK+'px';$('bienn').append(e);
BIEN[id]={m,e,w:w*PTK,h:CAO*PTK,goc:[[-1,1],[1,1],[1,-1],[-1,-1]].map(([a,b])=>new T.Vector3(x+a*w/2,y0+dy+b*dy,z+dz+b*dz))}}
const bangTai=[];
CT.khau.forEach((k,i)=>{const x=PX(i),z=PZ(i),c=k.chang,R=RONG(i);san_(x,z,R,7.9,SAN[c],['#bcd3e3','#e2d2a8','#b9dbc4'][c],1.15);
hop(x,0,z-3.8,R,.5,.18,'#f7f7f3');ban_(x,z-3.8,R,.3);for(const s of[-1,1]){hop(x+s*(R/2-.05),0,z-2.2,.1,1.25,3,'#bfe0ee',kinh);hop(x+s*(R/2-.05),1.25,z-2.2,.13,.06,3,'#8a98a6');ban_(x+s*(R/2-.05),z-2.2,.1,2.9)}
cua[k.id]={x,z,i};DO[k.id]?.(x,z);dungBien(k.id,x,z-3.5,R-.9);ban(x+1.2,z-1.05);nguoi(k.agent,x+1.2,z-2,c,k.id);
/* khay hồ sơ của phòng */hop(x-R/2+1.55,0,z+.75,1.9,.62,1.1,'#54667a');hop(x-R/2+1.55,.62,z+.75,2,.06,1.2,'#dfe8f0');ban_(x-R/2+1.55,z+.75,1.8,1);
const L=R-1.9,t=anh(128,64),g=t._g;g.fillStyle='#5f6e7d';g.fillRect(0,0,128,64);g.strokeStyle='#92a2b0';g.lineWidth=7;g.beginPath();g.moveTo(44,10);g.lineTo(72,32);g.lineTo(44,54);g.stroke();t.wrapS=T.RepeatWrapping;t.repeat.x=Math.round(L/1.3);bangTai.push(t);hop(x,.42,z+BZ,L,.16,.95,'#46525f');const b=tam(L-.1,.74,t,x,.6,z+BZ,-Math.PI/2);b.receiveShadow=true;for(const s of[-1,1])hop(x+s*(L/2-.5),0,z+BZ,.16,.44,.7,'#8a98a6');ban_(x,z+BZ,L-.3,.6)});
DONG.push(t=>bangTai.forEach(b=>b.offset.x=-t*.35%1));
/* sảnh: điều phối tổng và bàn bác sĩ */
const TONG=CT.dieu_phoi,SX=-20.3,SZ=[-10,6.6];san_(SX,-.6,6.8,33,'#e9e4da','#dcd5c7',1.7);
[[TONG,SZ[0],'dp'],['bac-si',SZ[1],'nguoi']].forEach(([id,z,ph])=>{ban(SX,z,ph==='nguoi');nguoi(id,SX,z-.95,ph,'sanh');dungBien(id,SX,z-3.2,6.2)});
const vung=new T.Mesh(new T.RingGeometry(2.5,2.8,48),new T.MeshBasicMaterial({color:'#2f73c4',transparent:true,opacity:0}));vung.rotation.x=-Math.PI/2;vung.position.set(SX,.05,SZ[0]+.3);canh.add(vung);
cay(-23,-17.4);cay(-17.6,-1.2);cay(-23,-1.4);cay(-23,17.6);cay(-17.6,17.6);
{const m=new T.Mesh(gop(tinh),new T.MeshLambertMaterial({vertexColors:true}));m.castShadow=m.receiveShadow=true;canh.add(m);canh.add(new T.Mesh(gop(kinh),new T.MeshLambertMaterial({color:'#bfe0ee',transparent:true,opacity:.38,depthWrite:false})))}

/* ── Hồ sơ trong khay: mỗi bìa là một việc hay một vấn đề có tên; bấm để đọc, kéo sang bàn Điều phối tổng để giao ── */
const HO=[],hoG=new T.BoxGeometry(1.25,.11,.82),giayG=new T.BoxGeometry(1.12,.03,.7),TOI_DA_HO=8,mauHo=h=>h.phan==='xac_thuc'?'#e0a030':h.tt?MAU[MB[h.tt]]==='#ffffff'?'#8f98a6':MAU[MB[h.tt]]:'#2f73c4';
function veHoSo(){HO.splice(0).forEach(m=>{canh.remove(m);m.material.dispose()});CT.khau.forEach((k,i)=>{hoMo(k.id).slice(0,TOI_DA_HO).forEach((h,n)=>{const m=new T.Mesh(hoG,new T.MeshLambertMaterial({color:mauHo(h)})),g=new T.Mesh(giayG,giayM);g.position.y=.07;m.add(g);m.castShadow=true;m.position.set(PX(i)-RONG(i)/2+1.55+Math.sin(n*4.1)*.05,.75+n*.145,PZ(i)+.75);m.rotation.y=Math.sin(n*2.7)*.13;m.userData={ho:h,phong:k.id,n};m._nha=m.position.clone();canh.add(m);HO.push(m)})})}
const giayM=new T.MeshLambertMaterial({color:'#fffdf5'});
/* đồ vật nói bằng số đo: đèn, chồng giấy, lọ thuốc, bậc tin cậy */
const to_=(id,f)=>DEN[id]?.forEach((m,i)=>m.material.color.set(f(i)||'#c5ccd6'));
function veDoVat(){const m=BC(),b=id=>bCua(id),mt=s=>({on:'#2f8a63',luu_y:'#f0ab2e',chan:'#d8402a'})[s],he=id=>MAU[tt(id)]==='#ffffff'?0:MAU[tt(id)],ds=id=>D.noi_dung?.[id];
const nq=m?b('quet').than.filter(x=>x[0]==='Bài chưa đọc').length&&(+b('quet').dap.match(/^\d+/)?.[0]||0):(ds('quet')||[]).reduce((a,h)=>a+(h.so||0),0),nt=m?+(b('thuoc').dap.match(/\d+/)?.[0]||0):(ds('thuoc')||[]).filter(h=>h.ho).length;
for(const[id,n]of[['quet',nq],['thuoc',nt]])cua[id].chong.forEach((k,i)=>k.visible=i<n);
const st=id=>m?mt(b(id).tt):he(id);DEN.thuoc[0]._bao=m?b('thuoc').tt!=='on':nt>0;to_('thuoc',()=>m?mt(b('thuoc').tt):nt?'#d8402a':he('thuoc'));to_('rut_bai',()=>st('rut_bai'));to_('tra_kham',()=>st('tra_kham'));
const bac=m?{high:4,mod:3,low:2,vlow:1}[m.muc_grade]||0:0;to_('tham_dinh',i=>i<bac?['#c8412c','#e0a030','#5f9bd6','#2f8a63'][bac-1]:0);const q=m?.quyet;to_('dung_bang',i=>i===({apply:0,consider:1,notyet:2})[q]?['#35c07f','#ffbf3f','#eef1f4'][i]:'#474d58');
const noi=m?b('dong_bo'):0,th=noi?noi.dap+' '+noi.than.join(' '):'';to_('dong_bo',i=>noi?noi.tt==='on'?'#2f8a63':th.includes(['toàn văn','EndNote','Obsidian'][i])?'#f0ab2e':i?0:'#2f8a63':he('dong_bo'))}
/* hồ sơ đi trên băng chuyền */
const the={g:new T.Group()};{const m=new T.Mesh(new T.BoxGeometry(.95,.1,.66),new T.MeshLambertMaterial({color:'#f7c948'})),n=new T.Mesh(new T.BoxGeometry(.7,.02,.44),new T.MeshLambertMaterial({color:'#fff'}));n.position.y=.06;m.castShadow=true;the.g.add(m,n);the.g.visible=false;canh.add(the.g)}

/* biển: đang xét một vấn đề thì là câu hỏi và câu trả lời của bước; xem cả hệ thì là hồ sơ đang nằm ở phòng */
const MB={on:'con_viec',luu_y:'can_quyet',chan:'khan',chua_biet:'khong_do'};
function veBien(){veSoi();for(const id in BIEN){const d=chuBien(id),e=BIEN[id].e;e.innerHTML=`<div class="bh" style="--m:var(--${d.mau})"${d.toi?' data-toi':''}>${d.so?`<i>${d.so}</i>`:''}<span>${X(d.hoi)}</span></div><div class="bt"><p class="bd">${X(d.dap)}</p>${d.dong.map(s=>`<p class="bn">${X(s)}</p>`).join('')}${d.cuoi?`<p class="bc">${X(d.cuoi)}</p>`:''}</div>`}veHoSo();veDoVat()}
/* căng một khung HTML vào bốn điểm trên màn hình */
const cang=(e,w,h,[a,b,c,d])=>{const x1=b[0]-c[0],x2=d[0]-c[0],sx=a[0]-b[0]+c[0]-d[0],y1=b[1]-c[1],y2=d[1]-c[1],sy=a[1]-b[1]+c[1]-d[1],m=x1*y2-x2*y1,g=(sx*y2-x2*sy)/m,k=(x1*sy-sx*y1)/m;e.style.transform=`matrix3d(${[(b[0]-a[0]+g*b[0])/w,(b[1]-a[1]+g*b[1])/w,0,g/w,(d[0]-a[0]+k*d[0])/h,(d[1]-a[1]+k*d[1])/h,0,k/h,0,0,1,0,a[0],a[1],0,1].map(x=>+x.toFixed(9)).join(',')})`};
let khoaMay='';function canBien(){const k=may.matrixWorld.elements.map(x=>x.toFixed(3)).join()+may.projectionMatrix.elements[8].toFixed(4)+W+H;if(k===khoaMay)return;khoaMay=k;for(const id in BIEN){const b=BIEN[id],p=b.goc.map(q=>{V.copy(q).project(may);return[(V.x+1)/2*W,(1-V.y)/2*H,V.z]}),r=p[1][0]-p[0][0],an=p.some(q=>q[2]>1)||p[1][0]<0||p[0][0]>W||p[2][1]<0||p[0][1]>H||r<40;b.e.style.visibility=an?'hidden':'visible';if(an)continue;const g=r>b.w*.82?'gan':'';if(b.lod!==g){b.lod=g;b.e.classList.toggle('gan',!!g)}cang(b.e,b.w,b.h,p)}}

/* sợi chỉ của mạch: nối tám biển theo thứ tự suy nghĩ, đoạn đã đi thì đậm */
const SOI=[],soiM=[new T.MeshBasicMaterial({color:'#0a2148',transparent:true,opacity:.2,depthTest:false}),new T.MeshBasicMaterial({color:'#0a2148',depthTest:false})];let toiBuoc=-1;
/* một mũi tên: thân và đầu nằm dọc trục z của nhóm, nhóm quay về phía đích */
const muiTen=(A,B,r=.11)=>{const l=A.distanceTo(B),m=new T.Group(),mui=Math.min(r*6.5,l*.7),ong=(a,b,h,z)=>{const g=new T.CylinderGeometry(a,b,h,12);g.rotateX(Math.PI/2);const x=new T.Mesh(g,soiM[0]);x.position.z=z;x.renderOrder=5;m.add(x)};if(l>mui)ong(r,r,l-mui,(l-mui)/2);ong(0,r*3.2,mui,l-mui/2);m.position.copy(A);canh.add(m);m.lookAt(B);return m},V3=(x,y,z)=>new T.Vector3(x,y,z);
CT.khau.slice(1).forEach((k,n)=>{const a=cua[CT.khau[n].id],b=cua[k.id];SOI.push(a.z===b.z?muiTen(V3(a.x+RONG(n)/2-.5,3.2,a.z-4),V3(b.x-RONG(n+1)/2+.6,3.2,b.z-4),.16):new T.Group())});
/* đường khép kín trên sàn: từ phòng cuối vòng qua sảnh về phòng đầu */
const VE=[],veChu=anh(1400,110);{const n=CT.khau.length-1,z=PZ(n)+4.75,x=-16.45,z1=PZ(0)+BZ;VE.push(muiTen(V3(PX(n),.1,PZ(n)+BZ+.7),V3(PX(n),.1,z),.09),muiTen(V3(PX(n),.1,z),V3(x,.1,z),.09),muiTen(V3(x,.1,z),V3(x,.1,z1),.09),muiTen(V3(x,.1,z1),V3(PX(0)-3.9,.1,z1),.09));VE.forEach(m=>m.children.forEach(c=>c.material=new T.MeshBasicMaterial({color:'#0a2148'})));const g=veChu._g;g.font='600 60px '+CHU;g.fillStyle='#0a2148';g.fillText('Có điều mới thì quay lại bước 1',20,74);VE.push(tam(12.5,.98,veChu,-3,.06,PZ(n)+3.95,-Math.PI/2,true))}
function veSoi(){VE.forEach(m=>m.visible=!!BC());SOI.forEach((m,n)=>{m.visible=!!BC();m.children.forEach(x=>x.material=soiM[+(n<toiBuoc)])})}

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
function*theDi(i,j){const[x,z]=i<0?[-14.5,PZ(0)+BZ]:vtBang(i),[u,v]=vtBang(j),b=the.g;b.visible=true;const doan=i>=0&&DAY(i)!==DAY(j);if(doan||i<0)b.position.set(doan?-14.5:x,.68,v);else b.position.set(x,.68,z);for(;;){const d=PX(j)-b.position.x,t=yield;if(Math.abs(d)<.08)break;b.position.x+=Math.sign(d)*Math.min(Math.abs(d),t*4.5)}}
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
function veNhan(){const ds=[],an=n=>{if(n.an!==1){n.e.style.visibility='hidden';n.an=1}};for(const p of DS){const n=nh[p.id],lm=that[p.id]||p.noi;const duoi=!lm&&p.o==='nha';V.set(p.g.position.x,duoi?0:p.ngoi>.5?2.3:2.75,p.g.position.z+(duoi?1.6:0)).project(may);const x=(V.x+1)/2*W,y=(1-V.y)/2*H,u=p.id===chon?0:p.id===ro?1:that[p.id]?2:p.noi?3:p.treo?3:lien.has(p.id)?5:khauChay?99:7,k=lm+'|'+duoi+p.xong+(p.id===chon)+p.treo;
if(n.k!==k){n.k=k;n.s.textContent=lm;n.e.classList.toggle('lam',!!lm);n.e.classList.toggle('duoi',duoi);n.e.classList.toggle('treo',!!p.treo);n.e.classList.toggle('xong',p.xong&&!lm);n.e.classList.toggle('chon',p.id===chon);n.w=0}if(u<99&&V.z<1&&x>-20&&x<W+20&&y>0&&y<H)ds.push([u,x,duoi?y+n.h+9:y,n]);else an(n)}
ds.sort((a,b)=>a[0]-b[0]||b[2]-a[2]);const da=[];for(const[u,x,y,n]of ds){if(!n.w){n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}const cx=Math.max(n.w/2+4,Math.min(W-n.w/2-4,x)),o=[cx-n.w/2-2,y-n.h-9,cx+n.w/2+2,y-6];if(u>1&&da.some(q=>o[0]<q[2]&&o[2]>q[0]&&o[1]<q[3]&&o[3]>q[1])){an(n);continue}da.push(o);if(n.an!==0){n.e.style.visibility='visible';n.an=0}n.e.style.transform=`translate(${Math.round(o[0]+2)}px,${Math.round(o[1])}px)`}}

/* ── Máy ảnh ── */
let lui=0,luiNay=0;const GOC={canh:[0,.8],tren:[0,.24]},GIUA=new T.Vector3((X0+X1)/2,0,.4);let bay=null;
const thu=new T.PerspectiveCamera(),goc8=[];for(const x of[X0,X1])for(const z of[Z0,Z1])for(const y of[0,z<0?4.4:.6])goc8.push(new T.Vector3(x,y,z));
const dat=([a,p],d,r)=>[new T.Vector3(d.x+r*Math.sin(p)*Math.sin(a),d.y+r*Math.cos(p),d.z+r*Math.sin(p)*Math.cos(a)),d.clone()];
/* lùi dần tới khi cả văn phòng nằm trong khung, chừa chỗ cho câu kể và hàng nút */
const xa=(goc=GOC.canh)=>{const ngang=.985*(1-2*lui/W);thu.fov=may.fov;thu.aspect=may.aspect;thu.updateProjectionMatrix();const v=new T.Vector3();for(let r=50;r<335;r+=2.5){const[c,t]=dat(goc,GIUA,r);thu.position.copy(c);thu.lookAt(t);thu.updateMatrixWorld();if(goc8.every(q=>{v.copy(q).project(thu);return Math.abs(v.x)<ngang&&v.y<1-(W<620?80:96)/H&&v.y>-1+(W<620?130:112)/H}))return r}return 335};
const bayToi=(goc,d,r)=>{const[c,t]=dat(goc,d,r);if(Y.matches){may.position.copy(c);dk.target.copy(t);return}bay={c0:may.position.clone(),t0:dk.target.clone(),c,t,u:0}};
const toanCanh=(g='canh')=>{theoDoi=false;bayToi(GOC[g],GIUA,xa(GOC[g]));veNut()};
const ngam=id=>{const p=NG[id],k=cua[id];if(p||k)bayToi([dk.getAzimuthalAngle(),dk.getPolarAngle()],p?new T.Vector3(p.g.position.x,1,p.g.position.z):new T.Vector3(k.x,1.7,k.z-1.2),Math.min(xa(),(W-lui*2<620?66:50)*(RONG(k.i)>10?1.3:1)))};
dk.addEventListener('start',()=>{bay=null;if(theoDoi){theoDoi=false;veNut()}});
/* mở phiếu giao việc ở mép phải thì cảnh nhường chỗ, phòng đang xét vẫn nằm giữa phần còn thấy */
const nhuong=d=>{lui=d/2};
const tia=new T.Raycaster(),tm=new T.Vector2(),ngamTia=e=>{const r=cv.getBoundingClientRect();tm.set((e.clientX-r.left)/W*2-1,1-(e.clientY-r.top)/H*2);tia.setFromCamera(tm,may)},trung=e=>{ngamTia(e);const h=tia.intersectObjects(HO,false)[0]?.object;if(h)return h;return tia.intersectObjects([...DS.map(p=>p.chup),...Object.values(BIEN).map(k=>k.m)],false)[0]?.object.userData.id||null};
const meo=$('meo'),diem=new T.Vector3();let an0=null,keo=null;
let theMeo=null;const noiMeo=(e,h)=>{theMeo=null;meo.className='';meo.hidden=!h;if(!h)return;meo.textContent=h;const r=san.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;meo.style.left=Math.min(x+14,W-300)+'px';meo.style.top=Math.max(8,y-14)+'px'};
/* rê chuột lên một phòng: đọc trọn tấm biển ở cỡ chữ thường, đứng cạnh biển chứ không che nó */
const docBien=id=>{const b=BIEN[id];if(!b||b.lod){if(theMeo)noiMeo(null,'');return}if(theMeo===id)return;theMeo=id;const d=chuBien(id),r=san.getBoundingClientRect(),q=b.e.getBoundingClientRect();meo.className='the-bien';meo.innerHTML=`<p class="tb-h">${d.so?d.so+'. ':''}${X(d.hoi)}</p><p class="tb-d">${X(d.dap)}</p>${d.dong.map(s=>`<p>${X(nganTen(s,230))}</p>`).join('')}${d.cuoi?`<p class="tb-c">${X(d.cuoi)}</p>`:''}`;meo.hidden=false;const w=meo.offsetWidth,h=meo.offsetHeight,p=q.right-r.left+8,t=q.left-r.left-w-8,rong=W-lui*2;meo.style.left=(p+w<rong?p:t>8?t:Math.max(8,rong-w-8))+'px';meo.style.top=Math.max(8,Math.min(H-h-8,q.top-r.top))+'px'};
const trenBan=m=>Math.hypot(m.position.x-SX,m.position.z-SZ[0])<4.4;
cv.addEventListener('pointerdown',e=>{an0=[e.clientX,e.clientY];const r=trung(e);if(r?.isMesh){keo={m:r,di:false};dk.enabled=false;cv.setPointerCapture(e.pointerId)}});
const buong=()=>{if(!keo)return;const m=keo.m;m.position.copy(m._nha);keo=null;dk.enabled=true;vung.material.opacity=0;meo.hidden=true};
cv.addEventListener('pointerup',e=>{if(keo){const{m,di:d}=keo,{phong,ho}=m.userData,giao=d&&trenBan(m);buong();if(!d||giao)moPhieu(phong,[ho.khoa],giao);an0=null;return}if(an0&&Math.hypot(e.clientX-an0[0],e.clientY-an0[1])<5){const r=trung(e);if(r)di(r)}an0=null});cv.addEventListener('pointercancel',buong);
cv.addEventListener('pointermove',e=>{if(keo){if(!keo.di&&Math.hypot(e.clientX-an0[0],e.clientY-an0[1])<6)return;keo.di=true;ngamTia(e);{const q=tia.ray,s=(1.9-q.origin.y)/q.direction.y;if(s>0)keo.m.position.copy(diem.copy(q.direction).multiplyScalar(s).add(q.origin))};const t=trenBan(keo.m);vung.material.opacity=t?1:.55;vung.material.color.set(t?'#2f8a63':'#2f73c4');noiMeo(e,t?'Thả ra để giao Điều phối tổng':'Kéo tới bàn Điều phối tổng');return}if(e.buttons)return;const r=trung(e),h=r?.isMesh?r.userData.ho:null;if(h)noiMeo(e,nganTen(h.ten,110)+'. Bấm để đọc, kéo tới bàn Điều phối tổng để giao.');else if(r&&e.pointerType==='mouse')docBien(r);else noiMeo(e,'');const id=h?null:r;if(id!==ro||h){ro=id;cv.style.cursor=h?'grab':id?'pointer':''}});cv.addEventListener('pointerleave',()=>{ro=null;meo.hidden=true});
/* đo khung ngay khi mở, không đợi trình duyệt báo: thẻ đang ẩn thì báo rất muộn và cảnh trắng trơn */
const doKhung=()=>{/* khung còn ẩn thì chờ: tính máy ảnh trên khung cao 0 sẽ lùi ra xa tít */if(san.clientWidth<60||san.clientHeight<60)return;const dau=W===1;W=san.clientWidth;H=san.clientHeight;maVe.setSize(W,H,false);may.aspect=W/H;may.updateProjectionMatrix();if(dau||!phim&&!chon){bay=null;const[c,t]=dat(GOC.canh,GIUA,xa());may.position.copy(c);dk.target.copy(t)}for(const k in nh)nh[k].w=0;khoaMay='';/* đổi cỡ là khung vẽ bị xoá trắng: vẽ lại ngay, không đợi nhịp sau */dk.update();maVe.render(canh,may);canBien();veNhan()};new ResizeObserver(doKhung).observe(san);
let truoc_=0,gio_=0;const dV=new T.Vector3(),buocPhim=t=>{if(phim.next(t).done){if(BC()&&theoDoi)toanCanh();phim=null;theo=null;khauChay=null;veNut();return false}return true};
function khung_(t){const d=Math.min(.05,(t-truoc_)/1000||0);truoc_=t;gio_+=d*nhanh;if(phim&&!tamDung)for(let s=d*nhanh;s>0;s-=.05)if(!buocPhim(Math.min(.05,s)))break;
if(!Y.matches)for(const f of DONG)f(gio_);
for(const p of DS){p.ranh=!Y.matches&&p.ngoi===1&&!p.go&&Math.sin(gio_*.33+p.so*1.9)>-.35;const dong=p.di||p.go||p.ranh||p.noiChuyen||p.hs.visible||that[p.id]||p.ngoi<1;if(that[p.id])p.go=1;if(dong||p._d)dang(p,gio_);p._d=dong}
if(bay){bay.u=Math.min(1,bay.u+d/.8);const k=1-(1-bay.u)**3;may.position.lerpVectors(bay.c0,bay.c,k);dk.target.lerpVectors(bay.t0,bay.t,k);if(bay.u===1)bay=null}
else if(theoDoi&&theo&&!tamDung){dV.set(theo.g.position.x,1,theo.g.position.z-.8).sub(dk.target).multiplyScalar(Math.min(1,d*2.2));dk.target.add(dV);may.position.add(dV);const r=may.position.distanceTo(dk.target),m=Math.min(xaNho(),W<620?74:78);dV.copy(may.position).sub(dk.target).multiplyScalar((m-r)/r*Math.min(1,d*1.5));may.position.add(dV)}
if(Math.abs(lui-luiNay)>.5){luiNay+=(lui-luiNay)*(Y.matches?1:Math.min(1,d*7));may.setViewOffset(W,H,luiNay,0,W,H)}
dk.update();maVe.render(canh,may);canBien();veNhan();xinKhung()}
let _xa=0,_xk='';const xaNho=()=>{const k=W+'x'+H+'x'+lui;if(k!==_xk){_xk=k;_xa=xa()}return _xa};
let choKhung=0;const xinKhung=()=>{if(!document.hidden&&!choKhung)choKhung=requestAnimationFrame(t=>{choKhung=0;khung_(t)})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(choKhung);choKhung=0}else{truoc_=performance.now();xinKhung()}});
/* cho phép thử tua nhanh mô phỏng: ai ra ngoài sàn, ai chưa về chỗ */
globalThis.banDo3D={chay:batDau,tua(giay){let n=0;for(;n<giay&&phim;n+=.05)buocPhim(.05);return{giay:+n.toFixed(1),xong:!phim,ke:loiKe,ngoai:DS.filter(p=>{const{x,z}=p.g.position;return!(x>=X0&&x<=X1&&z>=Z0&&z<=Z1)}).map(p=>p.id),chuaVe:DS.filter(p=>p.o!=='nha').map(p=>p.id)}},ve:()=>({goi:maVe.info.render.calls,tam:maVe.info.render.triangles})};
