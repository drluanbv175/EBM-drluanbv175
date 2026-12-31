/* Cảnh văn phòng 3D của bản đồ hệ nghiên cứu. Nhúng vào ban_do_3d_nghien_cuu.mau.html sau phong.js (căn phòng, đồ đạc, người); dùng chung CT, D, M, S, sc, tt, ttTen, NGAN, VONG, VG, veVong.
   Bác sĩ 27/12/2026: «Điều phối tổng giải quyết tất cả vấn đề đưa thêm các bàn vào chỉ làm rối bản đồ 3D», rồi «Phản biện sao không còn». Nên
   giữa phòng chỉ có MỘT bàn, của điều phối tổng: người có thẩm quyền ngồi đầu bàn, ba phản biện ngồi đối diện. Quanh phòng là mười một cổng,
   mỗi cổng một agent. Chỉ điều phối tổng đi lại, mang MỘT tập hồ sơ: ra cổng theo làn này, về bàn theo làn kia, khoá xong thì sang cổng kế tiếp.
   Phản biện, thẩm định, trình, khoá đều làm tại bàn đó, KHÔNG dựng thêm bàn. Làn kẻ sàn, sơ đồ vòng và câu kể cùng đọc một biến VG;
   ai trao cho ai đọc từ VONG.TRAO, nhiệm vụ từng cổng đọc từ bảng phân công thật.
   Bác sĩ 30/12/2026: «Hoàn thiện một Agent và một bàn về vấn đề tạp chí», «Phải đảm bảo một vòng khép kín». Thêm đúng MỘT bàn, ở đoạn đường từ G10 về G0:
   xong G10 thì bài sang bàn này để nộp, trả lời phản biện, rồi bài học theo lối đi về đề tài sau. Agent ngồi tại bàn, vẫn chỉ điều phối tổng đi lại.
   Bác sĩ 28/12/2026: «thể hiện sự sắc nét và trung thực». Mở ra là trạng thái THẬT, đứng yên; người chỉ đi lại khi có việc thật hoặc khi bác sĩ bấm xem mô phỏng. */
const MAU_TT={da_khoa:'#2f8a63',dat_cho_khoa:'#7fae3e',cho_tham_dinh:'#2f73c4',cho_quyet:'#e0a030',cho_nguoi:'#e0a030',agent_con_viec:'#2f73c4',cho_cong_truoc:'#8f98a6',chua_toi_luot:'#c5ccd6',khong_do:'#ffffff',loi_phan_cong:'#c8412c'};
/* thảm nhạt hơn màu trạng thái cho dịu mắt; màn hình trên bàn thì tối khi cổng chưa có việc */
const THAM_TT={da_khoa:'#bfe0cd',dat_cho_khoa:'#d8e8bb',cho_tham_dinh:'#bdd6f2',cho_quyet:'#f6dfae',cho_nguoi:'#f6dfae',agent_con_viec:'#bdd6f2',cho_cong_truoc:'#d5dae1',chua_toi_luot:'#e3e6ea',khong_do:'#ffffff',loi_phan_cong:'#f3c4ba'};
const SANG_TT={da_khoa:'#1f6b4a',dat_cho_khoa:'#4f7a1d',cho_tham_dinh:'#1d5fb0',cho_quyet:'#9a6a10',cho_nguoi:'#9a6a10',agent_con_viec:'#1d5fb0',loi_phan_cong:'#8f2a1b'};
const LO={l:-11.45,r:11.45,t:-3.7,b:Z1-.85},TL=1.25,BAN={z:3.1,w:4.8*TL,d:1.5*TL},THAM={x:0,z:2.95,a:5.75,b:3.05},LAN=.46; /* lối qua mười một cổng; bàn giữa lớn hơn vì mọi việc qua đây; thảm; nửa khoảng hai làn */

let conVe=3;const veLai=()=>{conVe=Math.max(conVe,2)};
/* ── Bố trí: G1, G0 bên trái, G2–G8 phía sau, G9, G10 bên phải, cùng chiều kim đồng hồ; giữa phòng là bàn điều phối tổng ──
   ben: điều phối tổng đứng bên nào của bàn cổng · cua: đầu làn ở cổng · dung: chỗ đứng trao hồ sơ (x, z, hướng nhìn) · neo: chân bảng tên */
const goc_=q=>((q+Math.PI*3)%(Math.PI*2))-Math.PI,dsBan=[],cua={},hangO=h=>-1.25+h*5.6,SO=CT.cong.length;
const thamTron=(x,z,a,b,m)=>{const g=new T.CircleGeometry(1,96);g.scale(a,b,1);const o=new T.Mesh(g,m);o.rotation.x=-P2;o.position.set(x,.014,z);o.receiveShadow=true;canh.add(o);return o};
CT.cong.forEach((c,i)=>{const trai=i<2,phai=i>=SO-2,sau=!trai&&!phai,x=sau?(i-5)*4.72:(trai?-1:1)*14.3,z=sau?Z0+2.02:hangO(trai?1-i:i-(SO-2)),q=sau?-x*.017:trai?.5:-.5,ben=sau?(x>0?-1:1):trai?1:-1,cq=Math.cos(q),sq=Math.sin(q);
const m=banCong(x,z,q,i),k=cua[c.id]={x,z,q,ben,vl:m.vl,neo:[x,z+(sau?1.42:1.55)],cua:sau?[Math.max(LO.l+.95,Math.min(LO.r-.95,x)),LO.t]:[(trai?LO.l:LO.r),z+.15]};dsBan.push([x,z]);
k.tham=thamTron(x-sq*.25,z-cq*.25,2.12,sau?1.62:1.85,chat({color:'#e3e6ea'},.95));k.dung=[x+ben*2.05,z+.2,Math.atan2(-ben*2.05,-.95)];k.ho=[x+cq*ben*.74+sq*.16,z-sq*ben*.74+cq*.16];
const nx=x-sq*.98,nz=z-cq*.98;nguoi(c.dieu_phoi,[nx,nz],'dp',q);
k.o=new T.Mesh(new T.PlaneGeometry(4.3,3.6),new T.MeshBasicMaterial({visible:false}));k.o.rotation.x=-P2;k.o.position.set(x,.03,z+.2);k.o.userData.id=c.id;canh.add(k.o)});
/* MỘT bàn giữa phòng: điều phối tổng ngồi chính giữa, ba phản biện ngồi đối diện, chủ nhiệm ngồi đầu bên trái. Cổng thuộc thẩm quyền người khác (G2, G8) thì người ấy ngồi đầu bên phải */
thamTron(THAM.x,THAM.z,THAM.a,THAM.b,chat({color:'#dcdfe4'},.95));thamTron(THAM.x,THAM.z,THAM.a-.22,THAM.b-.2,chat({color:'#eceef1'},.95)).position.y=.018;
{const mat=boHop(4.8,.09,1.5,.03),uv=mat.attributes.uv,p=mat.attributes.position;for(let i=0;i<uv.count;i++)uv.setXY(i,p.getX(i)/3.2+.5,p.getZ(i)/3.2+.5);const go=vanGo(1024,9,'#9c7148','70,42,20','214,170,120'),b=new T.Mesh(mat,chat({map:go},.42));b.scale.setScalar(TL);b.position.set(0,1.0*TL,BAN.z);b.castShadow=b.receiveShadow=true;canh.add(b);
const ds=[];for(const s of[-1,1]){hop(ds,s*1.75,0,0,.12,.96,.9,'#5d4330','bong');hop(ds,s*1.75,0,0,.5,.05,1.15,'#4c3626','bong')}hop(ds,0,.34,0,3.5,.1,.08,'#5d4330','bong');
/* máy tính của điều phối tổng, sổ và nước của từng người */
hop(ds,-.64,1.046,-.34,.66,.022,.44,'#b9bfc9','kim',-.18,.008);{const g=boHop(.66,.44,.018,.008);g.rotateX(.28);g.translate(0,1.28,-.06);g.rotateY(-.18);g.translate(-.62,0,-.02);ds.push(to(g,'#aab1bd','kim'))}
for(const[x,z,m]of[[-1.45,.42,'#2f6fb0'],[.02,.46,'#7d5bb8'],[1.45,.42,'#2f8a63']]){hop(ds,x-.1,1.046,z,.34,.03,.25,m,'bong',.12,.008);hop(ds,x-.1,1.07,z,.31,.012,.22,'#fffdf6','nham',.16,.004);tru(ds,x+.27,1.046,z+.02,.043,.036,.13,'#dcebf5','bong',18)}
hop(ds,-2.02,1.046,-.02,.3,.012,.4,'#fffdf6','nham',.1,.004);hop(ds,2.02,1.046,.02,.3,.012,.4,'#fffdf6','nham',-.12,.004);tru(ds,-2.02,1.046,-.42,.06,.05,.13,'#c4473c','bong');ds.forEach(g=>g.scale(TL,TL,TL));bo_(ds,0,BAN.z);dsBan.push([0,BAN.z]);ban_(0,BAN.z,BAN.w-.1,BAN.d-.1)}
/* bàn tạp chí: hệ có công cụ đo vòng tạp chí thì mới dựng, không thì phòng như cũ */
const TC=CT.tap_chi&&M[CT.tap_chi.id]?CT.tap_chi.id:null,BTC=[8.6,6.72];
if(TC){const[x,z]=BTC,m=banCong(x,z,0,12),k=cua[TC]={x,z,q:0,vl:m.vl,neo:[x,z+.98]};dsBan.push([x,z]);k.tham=thamTron(x,z-.22,1.95,1.3,chat({color:'#e3e6ea'},.95));nguoi(TC,[x,z-.98],'dp',0);
k.o=new T.Mesh(new T.PlaneGeometry(3.9,2.7),new T.MeshBasicMaterial({visible:false}));k.o.rotation.x=-P2;k.o.position.set(x,.03,z-.1);k.o.userData.id=TC;canh.add(k.o)}
const NGOI_X=3.12*TL,NGOI_Z=BAN.z-1.2*TL;ghe(0,NGOI_Z,0,TL);ghe(-NGOI_X,BAN.z,P2,TL);
const TONG=nguoi(CT.dieu_phoi_tong,[0,NGOI_Z],'tong',0,TL),PI=nguoi('nguoi:PI',[-NGOI_X,BAN.z],'nguoi',P2,TL),khac=CT.vai_nguoi.filter(v=>v.id!=='PI');
const KHACH=khac.length?nguoi('nguoi:'+khac[0].id,[NGOI_X,BAN.z],'nguoi',-P2,TL):PI;khac.forEach(v=>NG['nguoi:'+v.id]=KHACH);ban_(NGOI_X,BAN.z,.5,.5);PI.duoi=KHACH.duoi=true; /* nhãn đặt dưới chân để không đè nhãn điều phối tổng */
const PHB=VONG.PHAN_BIEN.map(([id],i)=>{const x=(i-1)*1.46*TL,z=BAN.z+1.24*TL;ghe(x,z,Math.PI,TL,.4);const p=nguoi(id,[x,z],'pb',Math.PI,TL);p.duoi=true;return p});
PHB[1].nhom='Ba phản biện độc lập'; /* lúc nghỉ ba người chung một nhãn; ai đang soát thì hiện tên người đó */
lapTinh(TINH);
/* chốt kiểm đầu ra do điều phối tổng làm · agent chuyên môn là sổ tay của cổng: gặp agent của cổng ấy */
for(const v of CT.vai_chung)NG[v.id]??=TONG;
for(const a of CT.agent)if(!NG[a.id])NG[a.id]=NG[CT.cong.find(c=>c.id===CT.cho[a.id])?.dieu_phoi||CT.dieu_phoi_tong];
/* chỗ hồ sơ nằm ở từng bước: 1 trước mặt chủ nhiệm · 3 trên bàn cổng · 5 trước mặt người xác thực · còn lại trước mặt điều phối tổng */
const namO=(b,c=VG.c)=>{const k=cua[c.id];return b===3?new T.Vector3(k.ho[0],1.05,k.ho[1]):new T.Vector3((b===1||b===5&&K.q===PI?-1.62:b===5?1.62:.5)*TL,1.055*TL,BAN.z+(b===1||b===5?.1:-.1)*TL)};
const truocPB=p=>new T.Vector3(p.nha[0],1.055*TL,BAN.z+.4*TL); /* hồ sơ đẩy sang trước mặt người đang soát */

/* ── Một vòng khép kín giữa bàn điều phối tổng và cổng, cùng chiều kim đồng hồ: ra làn bên trái, về làn bên phải ── */
function tuyen(c){const[x,z]=cua[c.id].cua,dx=x-THAM.x,dz=z-THAM.z,l=Math.hypot(dx,dz),u=dx/l,v=dz/l,r=1/Math.hypot(u/THAM.a,v/THAM.b)-.1,
d=(t,s)=>[THAM.x+u*t+v*LAN*s,THAM.z+v*t-u*LAN*s],vong=[];for(let i=0;i<=12;i++){const a=i/12*Math.PI,p=d(l+Math.sin(a)*LAN,Math.cos(a));vong.push(p)}
return{'2-3':[d(r,1),...vong.slice(0,7)],'3-4':[...vong.slice(6),d(r,-1)]}}

/* ── Kẻ sàn: lối qua mười một cổng, vòng của cổng đang xem. Vẽ trên MỘT tấm trong suốt phủ lên sàn gỗ, chỉ vẽ lại khi bước đổi ── */
const PX=Math.min(110,Math.floor(Math.min(4096,maVe.capabilities.maxTextureSize)/(RX*2+1))),san_=anhChu(Math.round(RX*2*PX),Math.round((Z1-Z0)*PX)),gs=san_._g;
{const m=tam(RX*2,Z1-Z0,chat({map:san_,transparent:true,depthWrite:false},.85),0,.008,(Z0+Z1)/2,-P2);m.receiveShadow=true}
const xp=x=>(x+RX)*PX,zp=z=>(z-Z0)*PX;
const chuSan=(t,x,z,co,mau,{can='center',dam=600,rong=99}={})=>{gs.fillStyle=mau;gs.textAlign=can;for(;;co*=.94){gs.font=`${dam} ${co*PX}px ${CHU}`;if(co<.2||gs.measureText(t).width<=rong*PX)break}gs.fillText(t,xp(x),zp(z))};
const muiTen=(ds,mau,cach=1.5,co=.15)=>{gs.strokeStyle=mau;gs.lineWidth=.07*PX;gs.lineCap=gs.lineJoin='round';let du=cach*.55;for(let i=1;i<ds.length;i++){const[a,b]=[ds[i-1],ds[i]],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l<1e-6)continue;const u=(b[0]-a[0])/l,v=(b[1]-a[1])/l;for(;du<=l;du+=cach){const x=a[0]+u*du,z=a[1]+v*du;gs.beginPath();gs.moveTo(xp(x-u*co-v*co),zp(z-v*co+u*co));gs.lineTo(xp(x+u*co),zp(z+v*co));gs.lineTo(xp(x-u*co+v*co),zp(z-v*co-u*co));gs.stroke()}du-=l}};
const vet=(ds,rong,mau,mui,net)=>{gs.strokeStyle=mau;gs.lineWidth=rong*PX;gs.lineCap=net?'butt':'round';gs.lineJoin='round';gs.setLineDash(net?[.42*PX,.24*PX]:[]);gs.beginPath();ds.forEach((p,i)=>gs[i?'lineTo':'moveTo'](xp(p[0]),zp(p[1])));gs.stroke();gs.setLineDash([]);if(mui)muiTen(ds,mui)};
/* bo góc một đường gấp khúc */
const boGoc=(ds,r=.95)=>{const k=[ds[0]];for(let i=1;i<ds.length-1;i++){const[a,b,c]=[ds[i-1],ds[i],ds[i+1]],lu=Math.hypot(a[0]-b[0],a[1]-b[1]),lv=Math.hypot(c[0]-b[0],c[1]-b[1]),q=Math.min(r,lu/2,lv/2);if(q<.06){k.push(b);continue}const p=[b[0]+(a[0]-b[0])/lu*q,b[1]+(a[1]-b[1])/lu*q],s=[b[0]+(c[0]-b[0])/lv*q,b[1]+(c[1]-b[1])/lv*q];for(let j=0;j<=8;j++){const t=j/8,u=1-t;k.push([u*u*p[0]+2*u*t*b[0]+t*t*s[0],u*u*p[1]+2*u*t*b[1]+t*t*s[1]])}}k.push(ds[ds.length-1]);return k};
/* đoạn lối đi trước cửa từng cổng, theo chiều kim đồng hồ: G0, G1 đi lên bên trái; G2 rẽ góc; G3–G7 dọc phía sau; G8 rẽ góc; G9, G10 đi xuống bên phải */
const GIUA_Z=1.35,LEN=LO.t+.95,X4=[-9.4,-7.08,-2.36,2.36,7.08,9.4],doanLon=CT.cong.map((c,i)=>i===0?[[LO.l,LO.b-.9],[LO.l,GIUA_Z]]:i===1?[[LO.l,GIUA_Z],[LO.l,LEN]]:i===2?boGoc([[LO.l,LEN],[LO.l,LO.t],[X4[0],LO.t]],.95):
i<SO-3?[[X4[i-3],LO.t],[X4[i-2],LO.t]]:i===SO-3?boGoc([[X4[5],LO.t],[LO.r,LO.t],[LO.r,LEN]],.95):i===SO-2?[[LO.r,LEN],[LO.r,GIUA_Z]]:[[LO.r,GIUA_Z],[LO.r,LO.b-.9]]);
const LOI_VE=boGoc([[LO.r,LO.b-.9],[LO.r,LO.b],[LO.l,LO.b],[LO.l,LO.b-.9]],.95);
const khoTam=new Set(); /* cổng vừa khoá trong lượt mô phỏng: chỉ viền, không tô như khoá thật */
/* bóng mềm dưới chân đồ đạc: không có nó thì bàn ghế như lơ lửng */
const bongChan=()=>{for(const[x,z,w,d]of CHAN_DE){const a=(w/2+.55)*PX,b=(d/2+.5)*PX;gs.save();gs.translate(xp(x),zp(z));gs.scale(a,b);const n=gs.createRadialGradient(0,0,.25,0,0,1);n.addColorStop(0,'rgba(52,34,18,.30)');n.addColorStop(.6,'rgba(52,34,18,.13)');n.addColorStop(1,'rgba(52,34,18,0)');gs.fillStyle=n;gs.fillRect(-1,-1,2,2);gs.restore()}
for(const[x,y,w,h,ng]of[[0,0,RX*2,1.5,0],[0,0,1.3,Z1-Z0,1],[RX*2-1.3,0,1.3,Z1-Z0,2]]){const n=ng?gs.createLinearGradient(ng===1?0:RX*2*PX,0,ng===1?1.3*PX:(RX*2-1.3)*PX,0):gs.createLinearGradient(0,0,0,1.5*PX);n.addColorStop(0,'rgba(60,40,22,.26)');n.addColorStop(1,'rgba(60,40,22,0)');gs.fillStyle=n;gs.fillRect(x*PX,y*PX,w*PX,h*PX)}};
function veSan(){gs.clearRect(0,0,san_.image.width,san_.image.height);bongChan();
/* phần đã khoá tô xanh lá, nên nhìn là biết đề tài đi tới đâu */
const khoa_=c=>tt(c.id)==='da_khoa',N1='rgba(250,250,247,.78)',M1='#8a7a63';vet([...doanLon.flat(),...LOI_VE.slice(1)],.52,N1);CT.cong.forEach((c,i)=>{if(khoa_(c))vet(doanLon[i],.52,'#5fae86')});
if(TC){const[x,z]=BTC;for(const d of[[[x+2.35,LO.b-.2],[x+2.35,z-.1],[x+1.5,z-.1]],[[x-1.5,z-.1],[x-2.35,z-.1],[x-2.35,LO.b-.2]]]){const v=boGoc(d,.5);vet(v,.3,N1);muiTen(v,M1,1.1,.1)}}
muiTen(LOI_VE,M1,2.4,.12);doanLon.forEach((d,i)=>muiTen(d,khoa_(CT.cong[i])?'#ffffff':M1,2.36,.12));
gs.fillStyle='rgba(250,250,247,.96)';gs.beginPath();gs.roundRect(xp(-6.6),zp(LO.b-.34),13.2*PX,.68*PX,.34*PX);gs.fill();chuSan(TC?'Hết G10: bàn tạp chí nộp bài, rồi bài học sang đề tài sau':'Hết G10: bài học vào sổ tay nghề, đề tài sau bắt đầu lại từ bước 1',0,LO.b+.155,.43,'#4a3b28',{rong:12.4});
/* vòng của cổng đang xem: bàn điều phối tổng nằm ngay trong vòng */
if(VG.c){const R=tuyen(VG.c);for(const i in R)vet(R[i],.44,VG.qua.includes(i)?'#5c93d6':'rgba(196,216,242,.92)',VG.lo?null:VG.qua.includes(i)?'#ffffff':'#4f79b3');if(VG.lo)vet(VG.lo,.44,VG.lui?'#c8412c':'#1f5fb8','#ffffff',!!VG.lui)}
for(const c of CT.cong){const k=cua[c.id],s=tt(c.id);k.tham.material.color.set(s?THAM_TT[s]:'#d9e2ee');k.vl.color.set('#161c28');k.vl.emissive.set(s&&SANG_TT[s]||'#0b0f17')}
if(TC){const k=cua[TC],s=ttTC();k.tham.material.color.set(s?THAM_TT[s]:'#d9e2ee');k.vl.color.set('#161c28');k.vl.emissive.set(s&&SANG_TT[s]||'#0b0f17')}
san_.needsUpdate=true}

/* ── Màn hình tường, bảng dán giấy, tờ quy trình: chép đúng số đo đang có; chưa đo thì nói chưa đo ── */
const catDong=(g,t,w)=>{const ds=[];let d='';for(const x of String(t).split(' ')){const m=d?d+' '+x:x;if(d&&g.measureText(m).width>w){ds.push(d);d=x}else d=m}if(d)ds.push(d);return ds};
let dauBang='';
function veBangTuong(){const s=S(),ds=CT.cong.map(c=>[c.id,NGAN[c.id]||c.ten,tt(c.id),sc(c.id)]),dau=JSON.stringify([dt,s?.do_luc,s?.khau_dang_mo,ds.map(x=>x[2]),dt>=0&&D.de_tai[dt].doi]);if(dau===dauBang)return;dauBang=dau;
const khoa_=ds.filter(x=>x[2]==='da_khoa').length;
{const g=MAN._g,W_=1536;g.fillStyle=doc_(g,592,[[0,'#10264d'],[1,'#0a1833']]);g.fillRect(0,0,W_,592);g.textAlign='left';g.fillStyle='#9fc0ea';g.font=`600 44px ${CHU}`;g.fillText(dt>=0?'Tiến độ đề tài':'Hệ nghiên cứu y khoa',56,78);
g.fillStyle='#ffffff';g.font=`700 176px ${CHU}`;const so=dt<0?`${SO}`:s?`${khoa_}/${SO}`:'?';g.fillText(so,50,258);const x=74+g.measureText(so).width;g.font=`600 58px ${CHU}`;g.fillText(dt<0?'cổng, mỗi cổng một agent':s?'cổng đã khoá':'chưa đo được',x,196);
if(s){g.fillStyle='#c4d8f3';g.font=`400 42px ${CHU}`;g.fillText('Đo lúc '+gioGon(s.do_luc)+(D.de_tai[dt].doi?', hồ sơ vừa đổi, đang đo lại':''),x,252)}
const w=(W_-112-(SO-1)*10)/SO;ds.forEach(([id,,t],i)=>{const a=56+i*(w+10);g.fillStyle=t?t==='khong_do'?'#2a3d62':t==='chua_toi_luot'?'#33476e':MAU_TT[t]:'#3f6aa8';g.beginPath();g.roundRect(a,310,w,74,12);g.fill();g.fillStyle=['cho_nguoi','cho_quyet'].includes(t)?'#231700':'#ffffff';g.textAlign='center';g.font=`700 40px ${CHU}`;g.fillText(id,a+w/2,361)});
g.textAlign='left';const mo=ds.find(x=>x[0]===s?.khau_dang_mo);g.fillStyle='#ffffff';g.font=`600 56px ${CHU}`;const dg=dt<0?'Chọn một đề tài để xem tiến độ thật':mo?`Đang mở: ${mo[0]} ${mo[1]}`:s?(khoa_===SO?'Đề tài đã khoá đủ các cổng':'Không có cổng nào đang mở'):'Máy sẽ tự đo, thường mất vài phút';g.fillText(dg,56,470);
if(mo){g.fillStyle=['cho_nguoi','cho_quyet'].includes(mo[2])?'#ffd27a':'#a9c9f2';g.font=`600 48px ${CHU}`;g.fillText(ttTen(mo[0],mo[2])+(mo[3]?.so_tieu_chi?`, đạt ${mo[3].so_dat} trên ${mo[3].so_tieu_chi} tiêu chí`:''),56,540)}MAN.needsUpdate=true}
{const g=BANG_._g;g.fillStyle='#fbfaf7';g.fillRect(0,0,1792,704);const COT=[['Chưa tới',x=>['chua_toi_luot','cho_cong_truoc','khong_do',null].includes(x),'#8f98a6'],['Đang làm',x=>x&&!['chua_toi_luot','cho_cong_truoc','khong_do','da_khoa'].includes(x),'#2f73c4'],['Đã khoá',x=>x==='da_khoa','#2f8a63']];
COT.forEach(([ten,thuoc,m],i)=>{const x=40+i*584,dsc=ds.filter(y=>thuoc(y[2]));if(i){g.fillStyle='#d9d4ca';g.fillRect(x-22,40,3,624)}g.fillStyle=m;g.beginPath();g.arc(x+22,64,13,0,7);g.fill();g.textAlign='left';g.fillStyle='#26344d';g.font=`700 46px ${CHU}`;g.fillText(`${ten} (${dsc.length})`,x+48,80);
const n=dsc.length>6?3:2,w=(540-(n-1)*18)/n,h=dsc.length>9?128:150;dsc.forEach(([id,t2,t],j)=>{const a=x+(j%n)*(w+18),b=116+(j/n|0)*(h+16),r=((j*7+i*3)%5-2)*.008;g.save();g.translate(a+w/2,b+h/2);g.rotate(r);g.fillStyle='rgba(60,50,30,.16)';g.fillRect(-w/2+5,-h/2+7,w,h);g.fillStyle=t?t==='khong_do'?'#ffffff':THAM_TT[t]:'#dfe8f3';g.fillRect(-w/2,-h/2,w,h);
g.fillStyle='#1c2a44';g.textAlign='left';g.font=`700 46px ${CHU}`;g.fillText(id,-w/2+14,-h/2+50);g.font=`400 ${n>2?30:34}px ${CHU}`;catDong(g,t2,w-24).slice(0,2).forEach((d,q)=>g.fillText(d,-w/2+14,-h/2+88+q*36));g.restore()})});BANG_.needsUpdate=true}}
{const g=TO._g;g.fillStyle='#0d2350';g.fillRect(0,0,640,832);g.fillStyle='#ffffff';g.textAlign='left';g.font=`700 62px ${CHU}`;g.fillText('Một cổng',48,98);g.fillText('đi sáu bước',48,168);['#e0a030','#3f8fd0','#2f9c7a','#7d5bb8','#c8553d','#2f8a63'].forEach((m,i)=>{const y=212+i*98;g.fillStyle=m;g.beginPath();g.roundRect(48,y,544,80,14);g.fill();g.fillStyle=i?'#fff':'#231700';g.font=`700 44px ${CHU}`;g.fillText(`${i+1}. ${VONG.BUOC[i].ten}`,72,y+56)});TO.needsUpdate=true}
const veBien=()=>{veSan();veBangTuong();veTenCong();veVong();maVe.shadowMap.needsUpdate=true};

/* ── Tập hồ sơ mang cờ tên cổng: ở đâu thì việc đang ở đó ── */
const HS=(()=>{const g=new T.Group(),k=(q,m,y,x=0,cha=g)=>{const o=new T.Mesh(q,m);o.position.set(x,y,0);o.castShadow=true;cha.add(o);return o},can=new T.Group(),anh=anhChu(480,192);
k(boHop(.64,.05,.47,.015),chat({color:'#f0a81f'},.5),.03);k(boHop(.58,.05,.41,.01),chat({color:'#fffdf5'},.8),.075);k(boHop(.64,.022,.47,.01),chat({color:'#f6b936'},.5),.112);g.add(can);k(new T.CylinderGeometry(.02,.02,1.5,12),chat({color:'#b9c0c9'},.3,.9),.82,0,can);
const co=k(new T.PlaneGeometry(1.3,.52),new T.MeshBasicMaterial({map:anh,side:T.DoubleSide}),1.3,.66,can);g.scale.setScalar(TL);canh.add(g);return{g,can,co,anh,giu:null}})();
const veCo=(t,khoa_)=>{const g=HS.anh._g;g.fillStyle=khoa_?'#2f8a63':'#b8480f';g.fillRect(0,0,480,192);g.fillStyle='#fff';g.textAlign='center';g.font=`700 ${t.length>4?84:138}px ${CHU}`;g.fillText(t,240,t.length>4?126:146);HS.anh.needsUpdate=true};
const vongSang=new T.Mesh(new T.RingGeometry(.5,.6,64),new T.MeshBasicMaterial({color:'#e0a030',transparent:true,depthWrite:false}));vongSang.rotation.x=-P2;canh.add(vongSang);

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
const moPhong=()=>!!phim&&!laThat,veKe=()=>{const k=$('ke');k.classList.toggle('that',laThat);k.classList.toggle('mp',moPhong());san.classList.toggle('mo-phong',moPhong());k.textContent=(laThat?'Việc thật. ':moPhong()?'Mô phỏng. ':'')+(loiKe||'Bấm một cổng để xem đường đi của hồ sơ')},ke=t=>{loiKe=t;veKe()},keB=t=>ke(`${VG.c.id}, bước ${VG.b}: ${t}`);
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
/* ── Mô phỏng ── chỉ chạy khi bác sĩ bấm; hai đường trả về đều được thấy; hết thì cảnh trở lại trạng thái thật */
const HONG_MAU=[4,0,0,5,0,0,4,0,0,5,0];
function*dien(ds,chuoi){const i0=CT.cong.indexOf(ds[0]);if(i0){const c=CT.cong[i0-1];datCong(c);VG.b=VONG.DA_XONG;veCo(c.id+' ✓',true);HS.g.position.copy(namO(6));veBien()}else HS.g.position.copy(namO(1,ds[0]));
for(const c of ds){const i=CT.cong.indexOf(c);DS.forEach(p=>p.xong=false);if(i)yield*noiTiep(CT.cong[i-1],c);yield*motVong(c,{tu:i?2:1,hong:chuoi?HONG_MAU[i]:4,nhip:chuoi?.6:1})}
const c=ds[ds.length-1],n=CT.cong[CT.cong.indexOf(c)+1];if(n){yield*noiTiep(c,n);datBuoc(2);ke(`Vòng khép lại: ${n.id} đã ở bước 2, không ai phải giao lại`);noi_(TONG,`bắt đầu ${n.id}`);yield*cho(2.4)}else yield*hetVong();
DS.forEach(p=>{p.xong=false;noi_(p,'')});datYen()}
/* ── Trạng thái THẬT, cũng là cảnh mặc định ── hồ sơ nằm đúng bước đo được của cổng đang mở, không đo được thì không đặt đâu cả; ai đang phải làm gì
   thì ghi trên đầu người đó: vàng là đang đợi người ấy, trắng có dòng phụ là còn việc mà chưa chạy. Không ai đi lại, không ai gõ máy. */
const ghiThat=(p,chu,kieu)=>{noi_(p,chu,0);p.kieu=kieu};
function nhanThat(){const s=S(),v=K.v,t=v?.trang_thai;if(!s)return;if(D.de_tai[dt].doi)return ghiThat(TONG,'hồ sơ vừa đổi, máy đang đo lại','con');
const g=goiDangMoi(),q=(hoi()||[]).length,bs=[g&&viecGoi(g),q&&`trả lời ${q} câu`,VH[maDT()]&&'trả lời điều phối tổng'].filter(Boolean);
if(bs.length)ghiThat(PI,'chờ '+bs.join(', '),'treo');
if(t==='agent_con_viec'||t==='loi_phan_cong')ghiThat(K.dp,`còn ${v.agent_con_viec.length||''} việc, chưa chạy`.replace('  ',' '),'con');
else if(t==='cho_tham_dinh')ghiThat(TONG,'còn thẩm định, chưa chạy','con');else if(t==='dat_cho_khoa'&&!g)ghiThat(TONG,'còn khoá, chưa chạy','con');
else if(t==='cho_nguoi'&&K.q===KHACH&&KHACH!==PI)ghiThat(KHACH,K.c.id==='G2'?'chưa có quyết định':'chờ người này trả lời',K.c.id==='G2'?'con':'treo')}
/* bác sĩ bấm xem một cổng khác: chỉ vẽ vòng đi và bước thật của cổng ấy; tập hồ sơ vẫn nằm đúng chỗ đang có thật */
const xemVong=c=>{const v=sc(c.id),o=thatO(c),ai=VONG.nguoiQuyet(c,v,vaiTen).map(x=>vaiTen[x]).join(' hoặc ');Object.assign(VG,{c,b:o||0,lan:1,lui:null,lo:null,qua:[],that:o,ai});
loiKe=dt<0?`${c.id}: một agent làm trọn ${c.nhiem_vu.length} nhiệm vụ rồi đưa về bàn điều phối tổng`:VONG.loiThat(c,v,o,ai.toLowerCase())};
function datYen(){phim=null;laThat=false;tamDung=false;buongTay();khoTam.clear();DS.forEach(p=>{p.viecThat='';veCho(p)});
const s=S(),mo=CT.cong.find(c=>c.id===s?.khau_dang_mo),het=s&&!mo&&CT.cong.every(c=>tt(c.id)==='da_khoa'),x=M[chon]?.c;datCong(mo||CT.cong[het?SO-1:0]);const b=s?VG.that:null,co=b>0&&b<=VONG.SO_BUOC;
HS.g.visible=co;HS.g.position.copy(namO(co?b:2));if(co)datBuoc(b);else VG.b=b||0;
loiKe=dt<0?'':D.de_tai[dt].doi&&s?'Hồ sơ vừa đổi, máy đang đo lại; vài phút nữa cảnh hiện đúng bước mới':s?VONG.loiThat(VG.c,K.v,b,K.tenQ.toLowerCase()):'Đề tài này chưa được đo nên chưa biết hồ sơ đang ở bước nào';
nhanThat();if(x&&x!==VG.c)xemVong(x);else if(dt<0&&!x)VG.c=null;veBien();veKe()}
function datLai(){phim=null;laThat=false;buongTay();khoTam.clear();loiKe='';DS.forEach(p=>{p.viecThat='';veCho(p)});HS.g.visible=true;veLai()}
function batDau(id){if(songAi)return;datLai();nhatKy.length=gapNhau.length=0;const c=CT.cong.find(c=>c.id===id);phim=dien(c?[c]:CT.cong,!c);tamDung=false;veKe();veNut();veLai()}

/* ── Việc THẬT đang chạy: cùng sân khấu, nhưng bước và người lấy từ sự kiện máy chủ gửi về ── */
const hangSK=[],luot={};let songAi=null,songXong='',choSK=false;
const nhanLam=(p,chu)=>{if(!p)return;p.viecThat=chu;if(!p.di)noi_(p,chu);p.go=p.ngoi>.5?1:0};
/* agent nhận việc ngồi ở đâu: soát và kiểm thì ở hàng ghế phản biện (ghế của mình, đang bận thì ghế rảnh), còn lại là nghề của cổng đang làm */
const ghePB=id=>{const cu=PHB.find(p=>p.dung===id);if(cu)return cu;const p=PHB.find(p=>p.id===id&&!p.dung)||PHB.find(p=>!p.dung)||PHB[0];p.dung=id;p.ten=tenA(id);return p};
const ngoiO=id=>{if(id===TONG.id)return TONG;if(VONG.SOAT.includes(id))return ghePB(id);const c=CT.cong.find(c=>c.dieu_phoi===id);if(c)return NG[id];if(id===TC)return NG[TC];if(!NG[id])return null;K.dp.ten=tenA(id);return K.dp};
const lamThat=(id,chu)=>nhanLam(ngoiO(id)||TONG,chu);
function*sangBuoc(b,lui=false){if(b===VG.b)return;yield*chuyen(VG.b,b,lui);if(lui)VG.lan++;datBuoc(b)}
function*chaySong(cong){datCong(CT.cong.find(c=>c.id===(cong||S()?.khau_dang_mo))||CT.cong[S()&&CT.cong.every(c=>tt(c.id)==='da_khoa')?SO-1:0]);HS.g.position.copy(namO(1));datBuoc(1);PI.go=1;yield*cho(.8);PI.go=0;yield*sangBuoc(2);nhanLam(TONG,TONG.viecThat||'đang đọc lời giao');
for(;;){const e=hangSK.shift();choSK=!e;if(!e){if(songXong)break;yield;continue}const b=VONG.buocSuKien(e,VG.b,TONG.id);
if(VONG.laQuayLai(e)){yield*sangBuoc(b,true);nhanLam(TONG,e.chu)}
/* bàn tạp chí làm tại chỗ, ai giao cũng vậy: không kéo hồ sơ của cổng theo, và ai giao thì xong cũng phải tắt đèn */
else if(TC&&(e.loai==='giao'?e.den:e.loai==='xong'?e.ai:null)===TC){const n=NG[TC];if(e.loai==='giao')nhanLam(n,e.chu||'làm việc tạp chí');else{n.viecThat='';n.go=0;noi_(n,'');n.xong=true}}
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

/* ── Nhãn ── chữ là HTML nên nét ở mọi cỡ: tên người trên đầu, tên cổng dưới chân bàn */
for(const p of DS){const e=document.createElement('button');e.className=p.duoi?'n duoi':'n';e.tabIndex=-1;e.innerHTML=`<i style="background:${PB[p.ph][0]}"></i><span><b></b><small></small></span>`;nhanEl.append(e);p.n={e,i:e.querySelector('i'),b:e.querySelector('b'),s:e.querySelector('small'),k:'',w:0,h:0}}
for(const c of CT.cong){const e=document.createElement('button'),k=cua[c.id];e.className='bc';e.tabIndex=-1;e.dataset.di=c.id;e.title=`${c.id}. ${c.ten}`;e.innerHTML=`<i>${c.id}</i><span><b>${NGAN[c.id]||X(c.ten)}</b><small></small></span>`;nhanEl.append(e);k.bc={e,i:e.querySelector('i'),s:e.querySelector('small'),k:'',w:0,h:0}}
if(TC){const e=document.createElement('button');e.className='bc';e.tabIndex=-1;e.dataset.di=TC;e.title='Bàn tạp chí';e.innerHTML='<i>TC</i><span><b>Tạp chí</b><small></small></span>';nhanEl.append(e);cua[TC].bc={e,i:e.querySelector('i'),s:e.querySelector('small'),k:'',w:0,h:0}}
function veTenTC(){if(!TC)return;const o=cua[TC].bc,s=ttTC(),v=S()?.tap_chi,k=[s,v?.khau,chon===TC].join('|');if(o.k===k)return;o.k=k;o.w=0;o.i.style.background=s?s==='khong_do'?'#ffffff':MAU_TT[s]:'#33588f';o.i.style.color=['cho_nguoi','chua_toi_luot','khong_do'].includes(s)?'#0a2148':'#ffffff';
o.s.textContent=!s?'':v?.khau?`Khâu ${v.khau}/8: ${v.ten_khau}`:v?.ten_khau||'Chưa đo được';o.e.classList.toggle('chon',chon===TC)}
function veTenCong(){veTenTC();for(const c of CT.cong){const o=cua[c.id].bc,s=tt(c.id),k=[s,VG.c===c,S()?.khau_dang_mo===c.id].join('|');if(o.k===k)continue;o.k=k;o.w=0;o.i.style.background=s?s==='khong_do'?'#ffffff':MAU_TT[s]:'#33588f';o.i.style.color=['cho_nguoi','cho_quyet','chua_toi_luot','dat_cho_khoa','khong_do'].includes(s)?'#0a2148':'#ffffff';
o.s.textContent=s?ttTen(c.id,s):'';o.e.classList.toggle('chon',VG.c===c);o.e.classList.toggle('mo',S()?.khau_dang_mo===c.id)}veLai()}
const V=new T.Vector3(),chieu=(x,y,z)=>{V.set(x,y,z).project(may);return[(V.x+1)/2*W,(1-V.y)/2*H,V.z]};let W=1,H=1,DINH=48,DAY=62,ro=null,coBC='';/* DINH, DAY: phần câu kể và hàng nút chiếm ở trên và ở dưới khung */
const hienNhan=(n,x,y)=>{if(n.an!==0){n.e.style.visibility='visible';n.an=0}n.e.style.transform=`translate(${Math.round(x)}px,${Math.round(y)}px)`},anNhan=n=>{if(!n.an){n.e.style.visibility='hidden';n.an=1}},doCo=n=>{if(!n.w){n.w=n.e.offsetWidth;n.h=n.e.offsetHeight}};
function veNhan(){const da=[];
/* tên cổng: đủ chỗ thì một dòng tên, một dòng trạng thái; hẹp hơn thì mã trên tên dưới (màu ô mã vẫn là trạng thái); hẹp nữa thì chỉ còn mã */
{const a=cua.G4?.neo,b=cua.G5?.neo,kc=a&&b?Math.abs(chieu(b[0],0,b[1])[0]-chieu(a[0],0,a[1])[0]):999,co=kc>158?'':kc>96?'gon':'ma';if(co!==coBC){coBC=co;nhanEl.dataset.co=co;for(const i in cua)cua[i].bc.w=0}}
/* bàn nằm sát mép khung thì tên cổng bị đẩy vào trong: đẩy tới mức đè lên tên cổng bên cạnh thì thôi không hiện */
const vuong=o=>da.some(q=>o[0]<q[2]&&o[2]>q[0]&&o[1]<q[3]&&o[3]>q[1]),mep=[];
for(const i in cua){const k=cua[i],o=k.bc,[x,y,z]=chieu(k.neo[0],0,k.neo[1]);if(z>1||x<-60||x>W+60||y<-20||y>H+20){anNhan(o);continue}doCo(o);const l0=x-o.w/2,l=Math.max(4,Math.min(W-o.w-4,l0)),t=y-o.h/2-(coBC==='gon'?7:0),q=[l-2,t-2,l+o.w+2,t+o.h+2];if(l!==l0){mep.push([o,q]);continue}da.push(q);hienNhan(o,l,t)}
for(const[o,q]of mep)if(vuong(q))anNhan(o);else{da.push(q);hienNhan(o,q[0]+2,q[1]+2)}
const ds=[],lq=chon&&!M[chon].c?lienQuan(chon):null;for(const p of DS){const n=p.n,lm=that[p.id]||p.noi,[x,y,z]=chieu(p.g.position.x,p.duoi?0:(p.ngoi>.5?2.42:2.78)*p.k,p.g.position.z+(p.duoi?.62*p.k:0)),u=!p.g.visible?99:p.id===chon?0:p.id===ro?1:lm?2:lq?.has(p.id)?4:p===TONG||(p===PI||p.nhom)&&W>=620?6:99; /* agent cổng chỉ có nhãn khi có việc: tên cổng dưới chân bàn đã nói đủ */
const kieu=lm?that[p.id]?'lam':p.kieu||'lam':'',k=[p.id,p.ten,lm,p.b,p.xong,p.id===chon,kieu].join('|');if(n.k!==k){n.k=k;n.e.dataset.di=p.id;n.b.textContent=p.ten||!lm&&p.nhom||M[p.id].ten;n.s.textContent=lm;n.i.textContent=lm&&p.b||'';for(const[l,co]of[['lam',kieu==='lam'],['treo',kieu==='treo'],['con',kieu==='con'],['xong',p.xong&&!lm],['chon',p.id===chon]])n.e.classList.toggle(l,!!co);n.w=0}
if(u<99&&z<1&&x>-20&&x<W+20&&y>0&&y<H)ds.push([u,x,y,n,p.duoi]);else anNhan(n)}
/* nhãn đang nói việc thì không ẩn: bị đè thì dời sang chỗ trống gần nhất, về phía không che người (nhãn dưới chân thì xuống, nhãn trên đầu thì lên, hoặc sang bên);
   phía ấy hết chỗ, vì phải chừa hàng nút và câu kể, thì mới dời ngược lại */
const neTranh=(o,duoi)=>{const w=o[2]-o[0],h=o[3]-o[1];let tot=o,xa_=1/0;for(const q of da)for(const[l,t]of[[o[0],q[3]],[o[0],q[1]-h],[q[0]-w,o[1]],[q[2],o[1]]]){const k=[l,t,l+w,t+h],c=Math.abs(l-o[0])+Math.abs(t-o[1])+((duoi?t<o[1]:t>o[1])?1e3:0);if(c<xa_&&l>=2&&l+w<=W-2&&t>=DINH-10&&t+h<=H-DAY+12&&!vuong(k)){xa_=c;tot=k}}return tot};
ds.sort((a,b)=>a[0]-b[0]||b[2]-a[2]);for(const[u,x,y,n,duoi]of ds){doCo(n);const cx=Math.max(n.w/2+4,Math.min(W-n.w/2-4,x)),tr=duoi?y+7:y-n.h-9;let o=[cx-n.w/2-2,tr,cx+n.w/2+2,tr+n.h+3];if(vuong(o)){if(u>2){anNhan(n);continue}o=neTranh(o,duoi)}da.push(o);hienNhan(n,o[0]+2,o[1])}}

/* ── Máy ảnh ── */
const GOC={canh:[.05,.8],tren:[0,.14]},GIUA=new T.Vector3(0,.4,.3);let bay=null,oNha='canh';/* oNha: góc toàn cảnh đang đứng; rỗng khi bác sĩ đã xoay hay phóng tới một chỗ */
/* khoảng cách vừa khít: lùi dần tới khi cả văn phòng nằm trong khung, chừa chỗ cho câu kể và hàng nút */
const thu=new T.PerspectiveCamera(),goc8=[];for(const x of[-RX-.4,RX+.4])for(const z of[Z0-.4,Z1+.5])for(const y of[-.6,z<0?CAO+.15:.4])goc8.push(new T.Vector3(x,y,z));
const dat=(goc,dich,r)=>{const[a,p]=goc;return[new T.Vector3(dich.x+r*Math.sin(p)*Math.sin(a),dich.y+r*Math.cos(p),dich.z+r*Math.sin(p)*Math.cos(a)),dich.clone()]};
const xa=(goc=GOC.canh)=>{thu.fov=may.fov;thu.aspect=may.aspect;thu.updateProjectionMatrix();const v=new T.Vector3();for(let r=60;r<400;r+=1){const[c,t]=dat(goc,GIUA,r);thu.position.copy(c);thu.lookAt(t);thu.updateMatrixWorld();if(goc8.every(q=>{v.copy(q).project(thu);return Math.abs(v.x)<.99&&v.y<1-2*DINH/H&&v.y>-1+2*DAY/H}))return r}return 400};
/* vùng trống giữa câu kể và hàng nút: phòng nằm gọn và đúng giữa vùng ấy. Câu kể dài ngắn theo từng bước, nên chỉ đo lại khi đổi cỡ khung, đổi hàng nút hay về toàn
   cảnh, để cảnh không nhảy theo chữ */
const doVung=()=>{const a=$('ke').offsetHeight,b=$('dieu').offsetHeight;DINH=a?a+18:48;DAY=b?b+20:62;for(const m of[may,thu])m.setViewOffset(W,H,0,(DAY-DINH)/2,W,H)},
vungDoi=()=>{const cu=DAY;doVung();if(Math.abs(DAY-cu)>6&&oNha&&!theoDoi)toanCanh(oNha);veLai()};
const bayToi=(goc,dich,r)=>{const[c,t]=dat(goc,dich,r);veLai();if(Y.matches){may.position.copy(c);dk.target.copy(t);return}bay={c0:may.position.clone(),t0:dk.target.clone(),c,t,u:0}};
const gocNhin=g=>g==='tren'?GOC.tren:[GOC.canh[0],Math.max(.34,Math.min(GOC.canh[1],GOC.canh[1]-(1.75-may.aspect)*.5))];
const toanCanh=(g='canh')=>{const q=gocNhin(g);theoDoi=false;oNha=g;doVung();bayToi(q,GIUA,xa(q));veNut()},gan_=()=>Math.min(xa(),W<620?60:56);
const ngam=id=>{const p=NG[id],k=cua[id];if(!p&&!k)return;oNha='';bayToi([dk.getAzimuthalAngle(),dk.getPolarAngle()],new T.Vector3(p?p.g.position.x:k.x,1,p?p.g.position.z:k.z),gan_())};
dk.addEventListener('start',()=>{bay=null;oNha='';veLai();if(theoDoi){theoDoi=false;veNut()}});
const tia=new T.Raycaster(),tm=new T.Vector2(),vat=()=>[...DS.filter(p=>p.g.visible).map(p=>p.chup),...Object.values(cua).map(k=>k.o)];
const trung=e=>{tm.set(e.offsetX/W*2-1,1-e.offsetY/H*2);tia.setFromCamera(tm,may);const u=tia.intersectObjects(vat())[0]?.object.userData;return u?.p?.id||u?.id||null};
let nhan0=null;cv.addEventListener('pointerdown',e=>nhan0=[e.clientX,e.clientY]);cv.addEventListener('pointerup',e=>{if(nhan0&&Math.hypot(e.clientX-nhan0[0],e.clientY-nhan0[1])<5){const r=trung(e);if(r)di(r)}nhan0=null});
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const r=trung(e);if(r!==ro){ro=r;cv.style.cursor=r?'pointer':'';veLai()}});cv.addEventListener('pointerleave',()=>{if(ro){ro=null;veLai()}});
/* gọi thẳng một lần lúc mở: đợi trình duyệt báo cỡ thì có khi vài giây đầu khung trống */
const doCoKhung=()=>{const w=san.clientWidth,h=san.clientHeight,lan1=W===1;if(!w||!h||w===W&&h===H)return;W=w;H=h;netTot=Math.min(3,Math.max(2,devicePixelRatio));net=lan1?netTot:Math.min(net,netTot);datNet(net,true);doVung();if(lan1){const q=gocNhin('canh'),[c,t]=dat(q,GIUA,xa(q));may.position.copy(c);dk.target.copy(t)}else if(!theoDoi)toanCanh(oNha||'canh');for(const p of DS)p.n.w=0;for(const i in cua)cua[i].bc.w=0;veLai()};

/* ── Nhịp vẽ ── chỉ vẽ khi có gì đổi, nên thẻ ghim mở cả ngày không làm nóng máy. Máy đuối lúc cảnh đang động thì vẽ thưa điểm hơn; đứng yên thì vẽ lại ở mức nét nhất */
let netTot=net,netDang=0,truoc_=0,gio_=0,nghi=0,dem=0,cham=16;const dV=new T.Vector3();
const datNet=(v,ep)=>{if(v===netDang&&!ep)return;netDang=v;maVe.setPixelRatio(v);maVe.setSize(W,H,false)};doCoKhung();new ResizeObserver(doCoKhung).observe(san);
/* một nhịp; hồ sơ bám tay người đang bưng */
function tien(s){if(phim&&phim.next(s).done){phim=null;veNut();veKe()}if(HS.giu)HS.g.position.copy(tayO(HS.giu))}
function khung_(t){const tr=t-truoc_,d=Math.min(.05,tr/1000||0);truoc_=t;const n=laThat?(hangSK.length>4?3:1):nhanh,chay=!!phim&&!tamDung;gio_+=d;if(chay)for(let s=d*n;s>1e-6;s-=.05)tien(Math.min(.05,s));
let dong=chay;for(const p of DS)if(p.di||p.go||p.noiChuyen||p.cam||p.ngoi<1||p._d||that[p.id]){if(that[p.id])p.go=1;dang(p,gio_);p._d=p.di||p.go||p.noiChuyen||p.cam||p.ngoi<1;dong=true}
const az=dk.getAzimuthalAngle(),nhip=dong?.5+.5*Math.sin(gio_*3.4):.35;HS.can.rotation.y=az;HS.co.position.x=HS.g.position.x>LO.r&&!HS.giu?-.66:.66;vongSang.visible=HS.g.visible&&!HS.giu;vongSang.position.copy(HS.g.position);vongSang.position.y+=.01;vongSang.scale.setScalar(1+nhip*.16);vongSang.material.opacity=1-nhip*.65;
if(bay){bay.u=Math.min(1,bay.u+d/.8);const k=1-(1-bay.u)**3;may.position.lerpVectors(bay.c0,bay.c,k);dk.target.lerpVectors(bay.t0,bay.t,k);if(bay.u===1)bay=null;veLai()}
else if(theoDoi&&chay){dV.set(HS.g.position.x,1,HS.g.position.z).sub(dk.target).multiplyScalar(Math.min(1,d*2.2));dk.target.add(dV);may.position.add(dV);const r=may.position.distanceTo(dk.target);dV.copy(may.position).sub(dk.target).multiplyScalar((gan_()-r)/r*Math.min(1,d*1.5));may.position.add(dV)}
if(dk.update())veLai();for(const[k,s]of[['trai',-1],['phai',1]]){const h=may.position.x*s<RX;if(TUONG[k].visible!==h){TUONG[k].visible=h;maVe.shadowMap.needsUpdate=true;veLai()}}
if(dong){maVe.shadowMap.needsUpdate=true;veLai()}
if(conVe>0||++nghi>90){nghi=0;conVe=Math.max(0,conVe-1);const yen=!conVe;datNet(yen?netTot:net);maVe.render(canh,may);veNhan();if(yen)dem=0;else if(++dem>45){cham=cham*.92+Math.min(tr,120)*.08;if(cham>25&&net>1){net=Math.max(1,net-.5);dem=0;cham=16}}}
xinKhung()}
let choKhung=0;const xinKhung=()=>{if(!document.hidden&&!choKhung)choKhung=requestAnimationFrame(t=>{choKhung=0;khung_(t)})};
document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(choKhung);choKhung=0}else{truoc_=performance.now();theoGio();veLai();xinKhung()}});
/* đồng hồ và trời ngoài cửa sổ theo giờ thật */
let gioTroi=new Date().getHours();const theoGio=()=>{chinhGio();const h=new Date().getHours();if(h!==gioTroi){gioTroi=h;veTroi(h)}veLai()};
/* cho phép thử tua nhanh rồi đọc: hồ sơ qua những bước nào, ai trao cho ai, có ai kẹt hay đi ra ngoài phòng không */
globalThis.banDo3D={tua(giay){let n=0;const ngoai=new Set();for(;n<giay&&phim;n+=.05){tien(.05);for(const p of DS){const{x,z}=p.g.position;if(!(Math.abs(x)<=RX&&z>=Z0&&z<=Z1))ngoai.add(p.id)}}return{giay:+n.toFixed(1),xong:!phim,ke:loiKe,ngoai:[...ngoai],chuaVe:DS.filter(p=>p.o!=='nha').map(p=>p.id),gap:gapNhau.splice(0),buoc:nhatKy.splice(0),hoSo:HS.g.position.toArray().map(v=>+v.toFixed(2)),hien:HS.g.visible,vg:[VG.c?.id,VG.b,VG.that]}},
ve:()=>({goi:maVe.info.render.calls,tam:maVe.info.render.triangles,net:[netDang,net,netTot],khung:maVe.info.render.frame,cham:+cham.toFixed(1)}),nguoi:()=>DS.map(p=>[p.id,p.di,p.g.visible,p.noi,p.ten,p.nha,p.kieu||'',p.go]),ban:()=>dsBan,nhan:()=>[...DS.map(p=>[p.id,p.n]),...Object.keys(cua).map(i=>[i,cua[i].bc])].filter(([,n])=>n.an===0).map(([i,n])=>[i,...n.e.style.transform.match(/-?\d+/g).map(Number),n.w,n.h]),gio:()=>[DONG_HO.h.rotation.z,DONG_HO.p.rotation.z,gioTroi],moPhong,dien:batDau,yen:datYen,song:batDauSong,suKien:suKienSong,hetSong:k=>{songXong=k;songAi=null}};
