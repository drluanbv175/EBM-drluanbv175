/* Phiếu bác sĩ điền ngay trên bản đồ (bác sĩ 28/12/2026: «Tất cả phải chi tiết và thực hiện tác vụ tại bản đồ»): quyết định của Hội đồng Đạo đức, chốt câu
   hỏi và đề cương lõi của đề tài mới. Các ô do máy chủ dựng từ đúng những câu công cụ gốc sẽ hỏi (phieu_ban_do.py). Hàm thuần: ô và chữ đã điền vào, HTML hay
   dữ liệu gửi đi ra. Trang không ghi gì: lời đồng ý cuối luôn gõ ở hộp của máy. */
const DIEN=(()=>{
const x=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
/* xac: một lời đồng ý cho cả gói · chot: phiếu chốt đề tài mới · g2: quyết định của Hội đồng */
const kieu=g=>!g.viec.length?'g2':g.o_hoi?.length?'chot':'xac';
/* lời phải gõ ở hộp cuối */
const LOI={g2:'KY THAT',chot:'DONG-Y',xac:'DONG-Y'};
/* bản nháp đi theo chính các câu hỏi và điều đề xuất đang ghi: một trong hai đổi thì lời trả lời cũ không còn nghĩa */
const dau=g=>JSON.stringify(g.o_hoi.map(o=>[o.hoi,o.ghi||'']));
/* bác sĩ phải thấy mình đang nói đúng hay sai điều gì, không phải mở phiếu dài ra dò */
const dangGhi=o=>o.ghi?`<p class="ghi"><span class="mo">Đề xuất đang ghi:</span> ${x(o.ghi)}</p>`:'';
const hien=(ds,d)=>ds.filter(o=>!o.khi||d[o.khi[0]]===o.khi[1]);
/* lựa chọn cũ không còn trong danh sách (hồ sơ vừa sang phiên bản khác) thì ô ấy coi như chưa trả lời */
const co=(o,d)=>{const v=d[o.khoa]?.trim();return!!v&&(o.kieu!=='chon'||o.chon.some(([g])=>g===v))};
const thieu=(ds,d)=>hien(ds,d).filter(o=>!o.tuy_chon&&!co(o,d));
const sai=(ds,d)=>hien(ds,d).filter(o=>d[o.khoa]==='sai');
/* chỉ gửi ô đang hiện và có chữ: ô phụ của lựa chọn cũ không theo sang */
const gui=(ds,d)=>Object.fromEntries(hien(ds,d).filter(o=>co(o,d)).map(o=>[o.khoa,d[o.khoa].trim()]));
/* đổi ô này thì ô khác hiện hay ẩn, hoặc cả phiếu đổi đường đi (câu trả lời là sai) */
const doiKhung=(ds,k)=>ds.some(o=>o.khoa===k&&o.kieu==='chon');
function mot(o,d,nay){const id='o-'+o.khoa,v=d[o.khoa]??'',k=x(o.khoa);
if(o.kieu==='chon')return`<fieldset class="cau${o.ngan?' ngang':''}" data-o="${k}"><legend>${x(o.nhan)}</legend>${dangGhi(o)}${o.chon.map(([g,t])=>`<label><input type="radio" name="${x(id)}" value="${x(g)}"${v===g?' checked':''}><span>${x(t)}</span></label>`).join('')}</fieldset>`;
const ngay=o.kieu==='ngay';
return`<div class="cau" data-o="${k}"><label class="o-nhap" for="${x(id)}">${x(o.nhan)}${o.tuy_chon?' <span class="mo">(không bắt buộc)</span>':''}<input id="${x(id)}" ${ngay?`type="date"${o.den_nay?` max="${x(nay)}"`:''}${o.tu_nay?` min="${x(nay)}"`:''}`:'type="text" maxlength="200" autocomplete="off" spellcheck="false"'} value="${x(v)}"></label>${dangGhi(o)}${o.goi_y&&!o.tuy_chon?`<p class="nho mo">${x(o.goi_y)}</p>`:''}${/^https:\/\//.test(o.trang||'')?`<p class="nho"><a href="${x(o.trang)}" target="_blank" rel="noopener noreferrer">Mở trang để tra</a>, tra xong thì ghi ngày.</p>`:''}</div>`}
/* câu cùng một mục (cổng, tên ô của đề xuất) đứng dưới một đề mục */
const html=(ds,d,nay)=>{let muc='';return hien(ds,d).map(o=>{const t=o.ngan&&o.ngan!==muc?`<h3>${x(o.ngan)}</h3>`:'';muc=o.ngan||'';return t+mot(o,d,nay)}).join('')};
/* Bác sĩ trả lời «sai»: không ghi được bản này, trả về cho điều phối tổng kèm đúng chỗ sai. Ở phiếu của Hội đồng, chỗ sai là văn bản khác hồ sơ đang có. */
const loiSoanLai=(ds,d,ghi)=>{const dung=hien(ds,d).filter(o=>d[o.khoa]==='dung'),kh=sai(ds,d).filter(o=>o.khac);
if(kh.length)return`Việc tôi muốn giao: văn bản của Hội đồng Đạo đức khác với hồ sơ đang có, nên tôi chưa ghi được quyết định.\n\nCHỖ KHÁC\n${kh.map(o=>`- ${o.nhan}: hồ sơ đang ghi «${o.chon[0][0]}», văn bản của Hội đồng thì khác`).join('\n')}\n\nLỜI CỦA CHỦ NHIỆM\n${ghi.trim()||'Chưa ghi thêm. Hỏi lại tôi đúng một câu: văn bản của Hội đồng ghi thế nào.'}\n\nĐối chiếu với văn bản, đưa hồ sơ về đúng bản Hội đồng duyệt bằng đường sửa đổi có kiểm soát, chấm lại G2 rồi trình lại trên bản đồ. Không đổi nội dung quyết định của Hội đồng.`;
return`Việc tôi muốn giao: soạn lại phiếu chốt câu hỏi nghiên cứu và đề cương lõi, vì có ${sai(ds,d).length} chỗ không đúng với thực tế.\n\nCHỖ SAI\n${sai(ds,d).map(o=>`- [${o.ngan}] ${o.nhan}`).join('\n')}\n\nLỜI CỦA CHỦ NHIỆM\n${ghi.trim()||'Chưa ghi thêm. Chỗ nào không suy ra được từ hồ sơ thì hỏi lại đúng một câu.'}\n`
+(dung.length?`\nCHỖ CHỦ NHIỆM ĐÃ XÁC NHẬN LÀ ĐÚNG, giữ nguyên\n${dung.map(o=>`- [${o.ngan}] ${o.nhan}`).join('\n')}\n`:'')+'\nSửa ở đề xuất G0, G1, chấm thử lại, in lại phiếu, thẩm định bảy bước rồi trình lại trên bản đồ.'};
return{kieu,LOI,dau,hien,thieu,sai,gui,doiKhung,html,loiSoanLai}})();
if(typeof module!=='undefined')module.exports=DIEN;
