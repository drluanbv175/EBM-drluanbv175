/* Vòng làm việc khép kín của văn phòng 3D (bác sĩ 27/12/2026: «Với sơ đồ 3D tôi chưa thấy được cách vận hành một cách liền mạch hay
   quy trình làm việc khép kín», rồi «Điều phối tổng giải quyết tất cả vấn đề đưa thêm các bàn vào chỉ làm rối bản đồ 3D»).
   Hàm thuần, không đụng cảnh 3D:
   - vòng nhỏ: sáu bước của MỘT cổng; bước nào chưa đạt thì hồ sơ quay về đúng nơi sinh ra lỗi;
   - vòng lớn: G0 tới G10, khoá cổng này thì cổng kế tiếp tự bắt đầu; hết G10 thì bài học vào sổ tay nghề cho đề tài sau;
   - bước THẬT của đề tài lấy từ số đo, bước của một việc đang chạy lấy từ sự kiện máy chủ gửi về. */
const VONG=(()=>{
const BUOC=[
{ten:'Giao việc',ai:'Chủ nhiệm đề tài',lam:'Nêu đề tài hoặc việc cần làm, một lần, cho điều phối tổng.',xong:'có lời giao và điều kiện xong.',lui:0},
{ten:'Điều phối',ai:'Điều phối tổng',lam:'Đo hồ sơ, chọn đúng cổng đang mở, giao phiếu đủ mục.',xong:'agent của cổng nhận phiếu.',lui:0},
{ten:'Cổng làm',ai:'Agent của cổng',lam:'Một agent làm trọn mọi nhiệm vụ theo sổ tay nghề rồi tự chấm.',xong:'đủ sản phẩm và bản kê nghề.',lui:0},
{ten:'Thẩm định',ai:'Ba phản biện, điều phối tổng',lam:'Ba phản biện độc lập lần lượt soát, cố bác, phân xử; rồi điều phối tổng kiểm đầu ra, đối chiếu các cổng, thẩm định bảy bước, so phương án.',xong:'không còn lỗi có căn cứ và có một gói kèm khuyến nghị.',lui:3},
{ten:'Xác thực',ai:'Người có thẩm quyền',lam:'Đọc một gói, xác thực một lần.',xong:'thông qua.',lui:2},
{ten:'Khoá',ai:'Điều phối tổng',lam:'Khoá bản đạt chuẩn; đầu ra thành đầu vào của cổng kế tiếp.',xong:'cổng kế tiếp tự bắt đầu.',lui:0}];
const SO_BUOC=BUOC.length,DA_XONG=SO_BUOC+1; /* DA_XONG: hồ sơ của cổng đã đi hết vòng */
const BAY_BUOC=['vấn đề','dữ liệu','bằng chứng','phản biện','phương án','rủi ro','nhất quán'];
/* Bác sĩ 27/12/2026: «Phản biện sao không còn». Ba phản biện ngồi ngay bàn điều phối tổng, phía đối diện: thấy rõ ai đang soát mà không thêm
   bàn. Hồ sơ do điều phối tổng đưa, không nhận từ cổng. Agent soát, kiểm khác thì ngồi nhờ ghế đang rảnh. */
const PHAN_BIEN=[['giam-khao-cong','soát từng sản phẩm'],['phan-bien-tranh-bien','cố bác kết luận'],['trong-tai-tranh-bien','kiểm căn cứ, phân xử']];
const SOAT=[...PHAN_BIEN.map(x=>x[0]),'phan-bien-doc-lap','thong-ke-vien-phan-bien','tham-dinh-dau-ra'];

/* Ai trao cho ai khi hồ sơ rời một bước. Bác sĩ 27/12/2026: các cổng không gặp chủ nhiệm, nên «cong» không bao giờ đứng cùng người có
   thẩm quyền ở bất kỳ dòng nào; cảnh 3D đọc đúng bảng này. */
const TRAO={'1-2':['chu_nhiem','tong'],'2-3':['tong','cong'],'3-4':['cong','tong'],'4-5':['tong','tham_quyen'],'5-6':['tham_quyen','tong'],'6-2':['tong','tong'],
'4-3':['tong','cong'],'5-2':['tham_quyen','tong']};
const NGUOI_THAT=['chu_nhiem','tham_quyen'];
/* bước kế tiếp: chưa đạt thì về nơi sinh ra lỗi, khoá xong thì về bước 2 của cổng sau */
const keTiep=(b,dat=true)=>dat?(b===SO_BUOC?2:b+1):BUOC[b-1].lui||b;

/* Bước thật của một cổng theo số đo. 1–6: hồ sơ đang nằm ở bước đó · DA_XONG · 0: chưa bắt đầu · null: chưa đo được, không đoán. */
const BUOC_THAT={da_khoa:DA_XONG,dat_cho_khoa:6,cho_nguoi:5,cho_tham_dinh:4,cho_quyet:4,agent_con_viec:3,loi_phan_cong:3,cho_cong_truoc:0,chua_toi_luot:0};
const buocThat=k=>BUOC_THAT[k?.trang_thai]??null;

/* Một câu về chỗ hồ sơ thật đang nằm. */
function loiThat(c,v,b,ai){const g=c.id,o=`Hồ sơ ${g} đang ở bước ${b}: `;
if(b===null)return`Chưa đo được ${g}, không hiểu là đã đạt.`;
if(b===0)return`${g} chưa bắt đầu, còn đợi cổng trước.`;
if(b===3)return o+`agent còn ${(v?.agent_con_viec||[]).length||'một số'} việc.`;
if(b===4)return o+(v?.trang_thai==='cho_quyet'?'điều phối tổng cần bác sĩ trả lời trước rồi mới trình một gói.':'agent đã xong, điều phối tổng còn phải thẩm định rồi mới trình một gói.');
if(b===5)return o+(g==='G2'?'nộp Hội đồng Đạo đức, chờ văn bản chấp thuận.':`chờ ${ai} xác thực.`);
if(b===6)return o+'đủ tiêu chí, còn khoá.';
return b===DA_XONG?`${g} đã đi hết vòng và đã khoá.`:''}

/* Bước sau một sự kiện của việc THẬT. `truoc` là bước trước đó, `tong` là mã điều phối tổng. */
function buocSuKien(e,truoc,tong){
if(e.loai==='giao')return SOAT.includes(e.den)?4:e.den===tong||e.den==='general-purpose'?truoc:3;
if(e.loai==='xong')return e.den===tong?4:truoc;
if(e.loai==='noi')return /máy tự giao tiếp vòng/.test(e.chu||'')?2:/máy trả về làm tiếp/.test(e.chu||'')?4:truoc;
if(e.loai==='lam'&&e.ai===tong)return /^Máy đo lại/.test(e.chu||'')?4:Math.max(truoc,2);
return truoc}
/* Hồ sơ quay lại bước trước: máy đo lại thấy còn việc, hoặc kết luận chưa thẩm định đủ. */
const laQuayLai=e=>e.loai==='noi'&&/máy (tự giao tiếp vòng|trả về làm tiếp)/.test(e.chu||'');

/* Ai xác thực ở bước 5: vai ký của cổng, không có thì vai đang được chờ, không có nữa thì chủ nhiệm. Cổng nhận chủ nhiệm hoặc vai khác thì
   chủ nhiệm đứng trước, vì chủ nhiệm xác thực một lần cho cả gói. `ten`: mã vai → tên. */
function nguoiQuyet(c,v,ten){
const loc=ds=>[...new Set(ds)].filter(x=>ten[x]).sort((a,b)=>(b==='PI')-(a==='PI')),ky=loc(c.ky||[]);if(ky.length)return ky;
const cho=loc((v?.cho_nguoi||[]).flatMap(x=>String(x.vai||'').split(/[\s,/|]+/)));return cho.length?cho:['PI']}

/* Sơ đồ vòng: bước 6 nối về bước 2; bước 1 chỉ đi một lần nên đứng ngoài vòng. Khung 360 × 190. */
const TRAM=[[30,91],[116,34],[256,34],[324,91],[256,148],[116,148]];
const NOI='M30 91C32 54 68 34 116 34H256C308 34 324 58 324 91S308 148 256 148H116C80 148 68 120 68 91S80 34 116 34';
const LUI={3:{4:'M339 74C346 34 308 8 275 24'},2:{5:'M240 140C190 130 132 122 119 54'}};
const MUI=[[186,34,0],[310,52,50],[310,130,130],[186,148,180],[68,91,-90],[61,49,-36]];
function soDo({cong,b,that,lan,lui,di,sau}){
const r=lui&&LUI[lui[1]]?.[lui[0]];
const nut=TRAM.map(([x,y],i)=>{const n=i+1,lop=(b===n?' dang':b>n?' roi':'')+(that===n?' that':'');
return`<button class="tram${lop}" style="left:${(x/3.6).toFixed(2)}%;top:${(y/1.9).toFixed(2)}%" data-di="${di[i]}" aria-label="Bước ${n}, ${BUOC[i].ten}, ${BUOC[i].ai}${that===n?', hồ sơ thật đang ở đây':''}"${b===n?' aria-current="step"':''}><i>${n}</i><span>${BUOC[i].ten}</span></button>`}).join('');
return`<svg viewBox="0 0 360 190" aria-hidden="true"><path class="ray" d="${NOI}"/>${MUI.map(([x,y,q])=>`<path class="mui" d="M-4-5L4 0L-4 5" transform="translate(${x} ${y})rotate(${q})"/>`).join('')}${r?`<path class="lui" d="${r}"/>`:''}</svg>${nut}<p class="giua"><strong>${cong?`${cong}${lan>1?`, lượt ${lan}`:''}`:'Một vòng'}</strong><br>${b===DA_XONG?`Đã khoá${sau?`, sang ${sau}`:''}`:lui?`Trả về bước ${lui[1]}`:b?`Bước ${b} trên ${SO_BUOC}`:!cong?'cho mỗi cổng':that===null?'Chưa đo được':'Chưa bắt đầu'}</p>`}

/* Lời của bước đang đứng: ai làm, làm gì, xong khi nào, chưa đạt thì quay về đâu. */
function loiBuoc(b,{ai,sau}={}){const x=BUOC[b-1];if(!x)return'';
return`${b}. ${x.ten}: ${ai||x.ai}. ${x.lam} Xong khi ${b===SO_BUOC?(sau?`${sau} tự bắt đầu ở bước 2, không cần giao lại.`:'bài học đã vào sổ tay nghề, sẵn sàng cho đề tài sau.'):x.xong}${x.lui?` Chưa đạt: về bước ${x.lui}, sửa tại nguồn.`:''}`}
return{BUOC,SO_BUOC,DA_XONG,BAY_BUOC,PHAN_BIEN,SOAT,TRAO,NGUOI_THAT,keTiep,buocThat,loiThat,buocSuKien,laQuayLai,nguoiQuyet,soDo,loiBuoc}})();
if(typeof module!=='undefined')module.exports=VONG;
