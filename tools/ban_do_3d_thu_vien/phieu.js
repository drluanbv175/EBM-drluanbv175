/* Phiếu giao việc của văn phòng 3D. Hàm thuần: dữ liệu vào, chữ ra (bác sĩ 27/12/2026: «Vấn đề giao việc tại văn phòng phải
   thể hiện đầy đủ giúp cho vấn đề được giải quyết một cách triệt đề và tự động»). Không cắt bớt mục nào. */
const PHIEU=(()=>{
const muc=(t,ds)=>ds.length?`\n${t}\n${ds.map(x=>'- '+x).join('\n')}\n`:'';
const gioiHan=muc('GIỚI HẠN',['Không ký cổng, không bật cờ xác nhận, không khoá thay người. Cổng đang khoá chỉ mở lại qua CAPA.','Không bịa số liệu, nguồn hay phê duyệt; không đưa thông tin định danh.','Muốn họp hội đồng nhiều agent hoặc gọi Claude API thì hỏi tôi trước.']);
const thamDinh='Trước khi kết luận hay khuyến nghị: thẩm định độc lập đủ bảy bước (vấn đề, dữ liệu, chất lượng bằng chứng, phản biện, phương án thay thế, rủi ro, nhất quán), so các phương án theo cùng tiêu chí rồi mới đề xuất.';
/* Câu chỉ chủ nhiệm trả lời được: agent biết để không trả lời thay, và làm hết phần không phụ thuộc câu đó. */
const cauCho=ds=>muc('CHỦ NHIỆM CHƯA TRẢ LỜI, không trả lời thay, chưa trình gói của cổng nêu trong ngoặc; làm hết phần không phụ thuộc rồi nhắc lại câu này khi báo cáo',(ds||[]).map(c=>`${c.cau_hoi} (${[c.moc,'mã '+c.ma].filter(Boolean).join(', ')})`));
const viecCon=(ds,so)=>ds.map(v=>`${v.id}: ${v.label||v.viec||''}${v.viec&&v.viec!==v.label?`. Phải làm: ${v.viec}`:''}${so&&v.agent?` (sổ tay ${v.agent})`:''}`);
const nguoi=(ds,vai)=>ds.map(v=>`${v.id}: ${v.label||v.viec||''} (${vai(v.vai)} quyết)`);
/* c: cấu trúc cổng · v: số đo của cổng · m: mã đề tài · mo: khâu đang mở · tong: mã điều phối tổng · vai: đổi mã vai ra tên */
function cong({c,v,m,mo,tong,vai}){
const cham=`python3 tools/hoi_dong_cong.py trach-nhiem --study ${m} --gate ${c.id}`,dau=`Vai: ${c.dieu_phoi}, agent duy nhất của cổng ${c.id} (${c.ten}).\nĐề tài: ${m}.\nBáo cho: ${tong}; điều phối tổng chịu trách nhiệm trước chủ nhiệm.\n`;
if(v?.trang_thai==='da_khoa')return dau+'\nCổng này đang khoá. Chỉ rà và báo cáo, không sửa.\n'+gioiHan;
if(v&&['cho_cong_truoc','chua_toi_luot'].includes(v.trang_thai))return dau+`\nCổng này chưa tới lượt${mo?`, khâu đang mở là ${mo}`:''}. Chỉ rà trước hồ sơ và liệt kê thứ cần chuẩn bị, chưa sửa hồ sơ của cổng.\n`+gioiHan;
const nv=c.nhiem_vu.filter(n=>v?.ap_dung?.[n.ma]!==false);
return dau+muc('XONG KHI',[`Lệnh «${cham}» (chạy trong medical-ebm-automation) không còn việc nào của agent.`,`«python3 tools/nhat_quan_xuyen_cong.py --study ${m}» không còn chỗ lệch ở cổng này.`,c.id==='G2'?'Hồ sơ đủ để nộp Hội đồng Đạo đức; không trình ký.':'Phần còn lại chỉ là quyết định của người có thẩm quyền, đã có đủ căn cứ và khuyến nghị.'])
+(v?muc(`TIÊU CHÍ CÒN PHẢI ĐẠT (${v.agent_con_viec.length}, theo lần đo gần nhất)`,viecCon(v.agent_con_viec,1)):'\nCổng chưa được đo: chấm sống trước rồi lấy danh sách việc từ đó.\n')
+muc('NHIỆM VỤ, SỔ TAY, SẢN PHẨM',nv.map(n=>`${n.ma} ${n.viec}${n.dieu_kien&&v?.ap_dung?.[n.ma]==null?` (chỉ khi ${n.dieu_kien})`:''}. Sổ tay: ${n.agent}. Sản phẩm: ${n.dau_ra?.length?n.dau_ra.join(', '):'theo sổ tay'}. Tự soát bằng nghề: ${n.cham.join(', ')||'theo sổ tay'}.`))
+muc('CHƯA CÓ PHẢN BIỆN CÒN HIỆU LỰC, phải nêu trong báo cáo',v?.chat_luong_chua_bao_dam||[])
+muc('NGUYÊN TẮC RIÊNG CỦA CỔNG, trả lời từng điều',c.nguyen_tac.map(n=>n.ten+(n.do_duoc?'':' (máy chưa đo được, phải đọc trực tiếp)')))
+muc('ĐIỂM PHẢI QUYẾT, chỉ chuẩn bị phương án và khuyến nghị',c.quyet_dinh.map(q=>`${q.cau_hoi} (thẩm quyền: ${vai(q.tham_quyen)})`))
+muc('CHUẨN BỊ CHO NGƯỜI QUYẾT',nguoi(v?.cho_nguoi||[],vai))
+muc('CÁCH LÀM',['Chấm sống trước, vì hồ sơ có thể đã đổi từ lần đo.',...(['G0','G1'].includes(c.id)?['Đề tài chưa chốt lần nào: soạn một đề xuất chung cho G0 và G1 bằng tools/de_xuat_g0_g1.py (mau, kiem, phieu) để chủ nhiệm chốt một lần trên phiếu.']:[]),'Tự làm trọn từng nhiệm vụ theo mục 3b trong tệp của bạn; không mở agent con cho từng nhiệm vụ.','Lỗi ở đâu sửa tại nguồn ở đó, tìm nguyên nhân gốc, rồi sinh lại phần phụ thuộc trong cổng.','Chấm lại sau mỗi lần sửa. Còn việc của agent thì làm tiếp, không dừng ở mức đề xuất.','Chỗ thiếu dữ kiện chỉ người mới có thì ghi rõ cần gì, của ai, rồi làm hết phần còn lại.'])
+gioiHan+muc('BÀN GIAO',['Bản kê nghề: mỗi nhiệm vụ một dòng gồm sổ tay đã đọc, lệnh đã chạy kèm kết quả, tiêu chí đạt và chưa đạt.','Tiêu chí nào đổi trạng thái, sản phẩm nào đổi, còn gì chờ ai.','Việc tiếp theo thuộc cổng nào.'])}
/* Việc chủ nhiệm muốn giao ở một cổng hay một nghề: điều phối tổng nhận, giao lại, xử lý vướng mắc, tự đo rồi mới báo chủ nhiệm. */
function quaTong({tong,m,o,den,phieu,viec,chiRa,hoi}){
return `Vai: ${tong}, điều phối tổng.\n${m?`Đề tài: ${m}.\n`:''}Báo cho: chủ nhiệm đề tài. Chủ nhiệm giao việc ở ${o}; bạn nhận, xử lý và chịu trách nhiệm. Các cổng không gặp chủ nhiệm.\n`
+(viec?`\n${viec}\n`:'')+cauCho(hoi)
+muc('CÁCH ĐIỀU PHỐI',[...(phieu?[`Giao phiếu bên dưới cho ${den}, giữ đủ mục. ${chiRa?'Phiếu này chỉ rà, không sửa.':'Nhận lại thì tự đo, không tin lời báo; còn thiếu thì trả về làm tiếp.'}`]:['Chọn đúng cổng giữ việc này rồi giao cho dieu-phoi-gN của cổng đó, kèm điều kiện xong.']),'Cổng báo vướng thì bạn xử lý trước: tra hồ sơ, chứng cứ, công cụ, cổng khác; tìm nguyên nhân gốc và sửa tại cổng sinh ra lỗi.','Chỉ hỏi chủ nhiệm điều thuộc thẩm quyền hoặc dữ kiện chỉ chủ nhiệm có; gom một lần, kèm căn cứ, lựa chọn, khuyến nghị.',thamDinh,'Báo cáo chủ nhiệm: đã giải quyết gì, bằng chứng đo, phương án đã so và khuyến nghị, điều chưa bảo đảm, việc tiếp theo.'])
+(phieu?`\nPHIẾU GIAO CHO ${den}\n\n${phieu}`:gioiHan)}
function dieuPhoiTong({ct,s,m,mo,vai,ten,hoi}){
const c=ct.cong.find(x=>x.id===mo),v=s?.cong[mo];
return `Vai: ${ct.dieu_phoi_tong}, điều phối tổng.\nĐề tài: ${m}.\nBáo cho: chủ nhiệm đề tài. Mọi việc qua bạn thông qua và bạn chịu trách nhiệm trước chủ nhiệm.\n`
+muc('XONG KHI',['Không cổng nào được làm tiếp mà còn việc của agent.','Các cổng không lệch nhau ở phần đã làm.','Chủ nhiệm chỉ còn một gói để xác thực, kèm điều chưa bảo đảm.','Gói và kết luận của bạn đã qua phiếu thẩm định bảy bước còn hiệu lực (tools/tham_dinh_ket_luan.py).'])
+muc('TÌNH TRẠNG LẦN ĐO GẦN NHẤT',s?ct.cong.map(x=>{const k=s.cong[x.id];return`${x.id} ${x.ten}: ${ten(x.id,k.trang_thai)}${k.agent_con_viec.length&&k.trang_thai==='agent_con_viec'?`, ${k.agent_con_viec.length} việc của agent`:''}`}):['chưa đo'])
+(c&&v?muc(`VIỆC CÒN Ở KHÂU ĐANG MỞ ${mo}`,viecCon(v.agent_con_viec,0))+muc(`CHỜ NGƯỜI Ở ${mo}`,nguoi(v.cho_nguoi,vai)):'')+cauCho(hoi)
+muc('CÁCH LÀM',[`Đo lại chuỗi: python3 tools/buoc_dang_mo.py --study ${m}, rồi python3 tools/hoi_dong_cong.py trach-nhiem --study ${m} --gate ALL (trong medical-ebm-automation).`,'Giao đúng khâu được làm tiếp cho dieu-phoi-gN của cổng đó, mỗi lần một cổng, kèm danh sách tiêu chí và điều kiện xong.','Nhận lại thì tự đo, không tin lời báo: trách nhiệm cổng, nhất quán giữa các cổng, bản kê nghề đủ dòng. Thiếu thì trả về làm tiếp.','Các cổng không gặp chủ nhiệm. Cổng báo vướng thì bạn xử lý trước; chỉ hỏi chủ nhiệm điều thuộc thẩm quyền hoặc dữ kiện chỉ chủ nhiệm có, gom một lần, kèm khuyến nghị.','Cổng xong thì sang khâu kế được phép làm. Tiếp tục tới khi chỉ còn việc của người.','Vướng thì tìm nguyên nhân gốc và sửa tại cổng sinh ra lỗi, không vá ở cổng sau.',thamDinh])
+gioiHan+muc('BÀN GIAO',['Đã giải quyết gì, bằng chứng đo, còn gì chờ ai.','Các phương án đã so, khuyến nghị và lý do chọn.','Điều chưa bảo đảm và rủi ro, nói thẳng.','Nếu gói đã sẵn sàng: nhắc chủ nhiệm bấm «Xác thực» ngay trên bản đồ 3D, không gửi danh sách lệnh ký rời.'])}
/* Bác sĩ vừa trả lời trên bản đồ: lời đã vào sổ quyết định, điều phối tổng làm tiếp phần phụ thuộc. ds: [{ma, cau_hoi, goi, lenh_ghi, loi}]. */
function sauTraLoi({tong,m,ds}){
return `Vai: ${tong}, điều phối tổng.\n${m?`Đề tài: ${m}.\n`:''}Báo cho: chủ nhiệm đề tài. Chủ nhiệm vừa trả lời câu bạn hỏi; bạn làm tiếp và chịu trách nhiệm.\n`
+muc('CHỦ NHIỆM ĐÃ TRẢ LỜI, đã ghi nguyên văn vào sổ quyết định, không ghi lại',ds.map(x=>`${x.cau_hoi} (mã ${x.ma}, gói ${x.goi}). Trả lời: «${x.loi}». Việc của máy khi chủ nhiệm đồng ý: ${x.lenh_ghi}`))
+muc('XONG KHI',['Phần việc theo đúng câu trả lời đã làm xong và đo lại đạt. Câu trả lời là không hoặc hoãn thì không làm phần ấy, chỉ nêu hệ quả.','Khâu được làm tiếp không còn việc của agent; các cổng không lệch nhau ở phần đã sửa.','Còn gói nào cần xác thực thì đã thẩm định bảy bước.'])
+muc('CÁCH LÀM',['Đọc gói căn cứ của từng câu trước khi sửa; làm đúng câu chữ và phạm vi mà chủ nhiệm đã chọn, không làm rộng hơn.','Cổng đang khoá thì mở lại qua CAPA theo quy trình, sửa tại cổng sinh ra nội dung, rồi sinh lại phần phụ thuộc.','Giao đúng cổng giữ việc, mỗi lần một cổng, kèm điều kiện xong. Nhận lại thì tự đo.','Câu trả lời chưa đủ rõ để làm thì hỏi lại đúng chỗ chưa rõ, không suy đoán.',thamDinh])
+gioiHan+muc('BÀN GIAO',['Đã làm gì theo từng câu trả lời, bằng chứng đo.','Phần nào chưa làm và vì sao.','Việc kế tiếp của chủ nhiệm, nếu có.'])}
/* Đề tài mới: chủ nhiệm chỉ đưa tên và điều đã biết; hệ soạn trọn câu hỏi và đề cương lõi rồi trình một phiếu để chốt. */
function deTaiMoi({tong,ten,biet}){
return `Vai: ${tong}, điều phối tổng.\nĐỀ TÀI MỚI: ${ten.trim()}\nBáo cho: chủ nhiệm đề tài. Bạn chịu trách nhiệm trước chủ nhiệm.\n`
+(biet?.trim()?`\nCHỦ NHIỆM ĐÃ BIẾT\n${biet.trim()}\n`:'')
+muc('XONG KHI',['Đề tài có thư mục riêng trong medical-ebm-automation/exports, tệp study_meta.json ghi đúng tên đề tài ở trên.','Câu hỏi nghiên cứu (G0) và đề cương lõi (G1) đã soạn đủ, máy chấm thử đạt, in thành MỘT phiếu đề xuất.','Phiếu đã thẩm định bảy bước; chủ nhiệm chỉ còn đọc và chốt một lần.'])
+muc('CÁCH LÀM',['Tìm đề tài trùng hoặc gần trùng trong exports trước. Có thì dừng, nêu rõ và hỏi chủ nhiệm.','Đặt mã đề tài ngắn theo tên: chữ thường không dấu, nối bằng gạch ngang.','Trong medical-ebm-automation chạy python3 tools/chay_xuyen_suot.py chay --study <mã> --topic "<tên đề tài>", rồi làm theo việc kế tiếp mà lệnh in ra.','Điều chủ nhiệm chưa nói thì đề xuất phương án tốt nhất kèm căn cứ, ghi rõ là đề xuất. Không bịa số liệu, nguồn, quy mô hay mốc thời gian của bệnh viện.',thamDinh])
+gioiHan+muc('BÀN GIAO',['Mã đề tài, câu hỏi nghiên cứu, thiết kế đề xuất và lý do chọn.','Phiếu để chủ nhiệm chốt, kèm điều còn thiếu mà chỉ chủ nhiệm có.','Điều chưa bảo đảm.'])}
/* Gọi tên một việc đã giao từ lời giao của nó, để danh sách việc đọc là hiểu. */
function tenViec({loi,cong}){const s=String(loi||''),lay=re=>(s.match(re)||[])[1]?.trim();const t=lay(/^ĐỀ TÀI MỚI: (.+)$/m);if(t)return'Mở đề tài mới: '+t;
if(/^CHỦ NHIỆM ĐÃ TRẢ LỜI/m.test(s))return'Làm tiếp theo câu trả lời của bác sĩ';const v=lay(/^Việc tôi muốn giao: (.+)$/m)||lay(/^Trả lời câu hỏi của tôi: (.+)$/m);if(v)return v;
if(/^Vai: /.test(s))return cong?'Làm việc của cổng '+cong:'Làm tiếp cả đề tài';return s.split('\n')[0].slice(0,120)}
/* việc lặp liền nhau thì gộp một dòng kèm số lần, để `so` dòng cuối nói được nhiều hơn */
const gopLap=(ds,so)=>ds.reduce((r,c)=>{const t=r[r.length-1];if(t?.[0]===c)t[1]++;else r.push([c,1]);return r},[]).slice(-so).map(([c,n])=>n>1?`${c} (${n} lần)`:c);
return{cong,quaTong,dieuPhoiTong,sauTraLoi,deTaiMoi,tenViec,viecCon,gioiHan,muc,gopLap}})();
if(typeof module!=='undefined')module.exports=PHIEU;
