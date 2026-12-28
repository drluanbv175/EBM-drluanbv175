/* Đọc hồ sơ ngay trên bản đồ (bác sĩ 28/12/2026: «Các tác vụ được thực hiện một cách đầy đủ trên bàn đồ 3D»).
   Hàm thuần: chữ Markdown của hồ sơ vào, HTML ra. Chữ trong hồ sơ luôn được thoát trước rồi mới dựng khuôn, nên không chèn được thẻ lạ;
   chỉ trả lại <br>, <sup>, <sub> vì hồ sơ dùng để xuống dòng trong ô bảng, ghi số mũ và chỉ số. */
const DOC=(()=>{
const thoat=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
/* chỗ hồ sơ nhắc tới tài liệu khác, do máy chủ kê sẵn những cái mở được: chữ đã viết → đường dẫn. Ngoài bảng này thì chỉ là chữ. */
let LIEN={},ANH={};
/* hình chỉ nhận dữ liệu máy chủ gửi kèm, không bao giờ tải từ một địa chỉ: trang phải mở được ngoại tuyến */
const moLien=(d,chu,giu)=>typeof LIEN[d]==='string'?`${giu(`<button class="nut" data-${/\.(md|txt)$/i.test(LIEN[d])?'doc':'mo'}="${thoat(LIEN[d])}">`)}${chu}</button>`:chu;
const moWeb=d=>`<a href="${d}" target="_blank" rel="noopener noreferrer">`;
/* địa chỉ web giữ cặp ngoặc thuộc về nó, như ở nhiều mã DOI; viết trần giữa câu thì dấu câu đứng sau không thuộc địa chỉ */
const WEB=/\[([^\]]+)\]\((https?:\/\/(?:[^\s()]|\([^\s()]*\))+)\)/g,TRAN=/(^|[\s(«“>])(https?:\/\/(?:[^\s<>»”()]|\([^\s()]*\))+)/g;
const trong=s=>{const ma=[],giu=x=>`\u0001${ma.push(x)-1}\u0001`;
s=thoat(s).replace(/`([^`]+)`/g,(_,c)=>moLien(c,giu(`<code>${c}</code>`),giu))
.replace(/&lt;(\/?(?:sup|sub)|br\s*\/?)&gt;/gi,(_,t)=>`<${t.toLowerCase().replace(/\s*\/?$/,m=>t[0]==='/'?m:'')}>`)
.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g,(_,c,d)=>/^data:image\//.test(ANH[d])?giu(`<img src="${ANH[d]}" alt="${c}">`):moLien(d,c||'hình',giu))
.replace(WEB,(_,c,d)=>/https?:/.test(c)?giu(`${moWeb(d)}${c}</a>`):`${giu(moWeb(d))}${c}</a>`).replace(/\[([^\]]+)\]\(([^)]*)\)/g,(_,c,d)=>moLien(d,c,giu))
.replace(TRAN,(_,t,u)=>{const d=u.replace(/(?:&quot;|[.,;:!?…])+$/,'');return t+giu(`${moWeb(d)}${d}</a>`)+u.slice(d.length)})
.replace(/~~(?=\S)(.+?)~~/g,'<del>$1</del>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/(^|[^\w*])\*([^*\s][^*]*?)\*(?![\w*])/g,'$1<i>$2</i>')
.replace(/(^|[\s(«>])_([^_\s](?:[^_]*[^_\s])?)_(?=$|[\s).,;:»<])/g,'$1<i>$2</i>').replace(/\\([*_|#[\]()`>-])/g,'$1');
return s.replace(/\u0001(\d+)\u0001/g,(_,i)=>ma[i])};
const oBang=d=>d.trim().replace(/^\||\|$/g,'').split(/(?<!\\)\|/).map(x=>x.trim());
const MUC=/^(\s*)([-*+]|\d+[.)])\s+(.*)$/,KE=/^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;
/* danh sách lồng nhau theo độ thụt đầu dòng; dòng thụt vào mà không có dấu đầu mục thì nối vào mục đang mở */
function danhSach(ds){let i=0;const doc=thut=>{const so=/^\d/.test(ds[i].dau),the=so?'ol':'ul',dau=so&&parseInt(ds[i].dau)!==1?` start="${parseInt(ds[i].dau)}"`:'';let h=`<${the}${dau}>`;
while(i<ds.length&&ds[i].thut>=thut&&(ds[i].thut>thut||/^\d/.test(ds[i].dau)===so)){if(ds[i].thut>thut){h=h.replace(/<\/li>$/,'')+doc(ds[i].thut)+'</li>';continue}const o=ds[i].chu.match(/^\[([ xX])\]\s+/);h+=`<li${o?' class="o-kiem"':''}>${o?(o[1]===' '?'☐ ':'☑ '):''}${trong(o?ds[i].chu.slice(o[0].length):ds[i].chu)}</li>`;i++}
return h+`</${the}>`};let h='';while(i<ds.length)h+=doc(ds[i].thut);return h}
function dung(md){const D=String(md??'').replace(/\r\n?/g,'\n').replace(/^\uFEFF/,'').replace(/^---\n[\s\S]*?\n---\n/,'').replace(/<!--[\s\S]*?-->/g,'').split('\n');let h='',doan=[],i=0;
const xa=()=>{if(doan.length)h+=`<p>${trong(doan.join(' ')).replace(/\s*\u0003\s*$/,'').replace(/\s*\u0003\s*/g,'<br>')}</p>`;doan=[]};
while(i<D.length){const d=D[i];let m;
if(m=d.match(/^\s*(```+|~~~+)/)){xa();const b=[];for(i++;i<D.length&&!D[i].trim().startsWith(m[1]);i++)b.push(D[i]);i++;h+=`<pre>${thoat(b.join('\n'))}</pre>`;continue}
if(!d.trim()){xa();i++;continue}
if(m=d.match(/^(#{1,6})\s+(.*?)\s*#*$/)){xa();const c=Math.min(m[1].length+1,5);h+=`<h${c}>${trong(m[2])}</h${c}>`;i++;continue}
if(/^\s*([-*_])(\s*\1){2,}\s*$/.test(d)){xa();h+='<hr>';i++;continue}
if(d.includes('|')&&KE.test(D[i+1]||'')&&D[i+1].includes('-')){xa();const dau=oBang(d);let r='';for(i+=2;i<D.length&&D[i].includes('|')&&D[i].trim();i++){const o=oBang(D[i]);r+=`<tr>${dau.map((_,k)=>`<td>${trong(o[k]??'')}</td>`).join('')}</tr>`}
h+=`<div class="bang"><table><thead><tr>${dau.map(x=>`<th>${trong(x)}</th>`).join('')}</tr></thead><tbody>${r}</tbody></table></div>`;continue}
if(/^\s*>/.test(d)){xa();const b=[];for(;i<D.length&&/^\s*>/.test(D[i]);i++)b.push(D[i].replace(/^\s*>\s?/,''));h+=`<blockquote>${dung(b.join('\n'))}</blockquote>`;continue}
if(MUC.test(d)){xa();const ds=[];for(;i<D.length;i++){const k=D[i].match(MUC);if(k)ds.push({thut:k[1].replace(/\t/g,'    ').length,dau:k[2],chu:k[3].trimEnd()});else if(/^\s+\S/.test(D[i]))ds[ds.length-1].chu+=' '+D[i].trim();else if(!D[i].trim()&&MUC.test(D[i+1]||''))continue;else break}h+=danhSach(ds);continue}
doan.push(d.trim()+(/\S {2,}$/.test(d)&&(D[i+1]||'').trim()?'\u0003':''));i++}
xa();return h}
const html=(md,lien,anh)=>{LIEN=lien||{};ANH=anh||{};try{return dung(md)}finally{LIEN={};ANH={}}};
/* Gói chờ xác thực, trải rộng để đọc một mạch: kết luận trước, rồi từng mục sẽ xác thực, sau cùng là các bước thẩm định. Chữ của gói giữ
   nguyên từng dòng; chỉ gom dòng cùng loại dưới một đề mục, tách công thức và chữ cũ, chữ mới cho dễ đọc. tep: tài liệu → nút mở; goiTen: mã agent → tên gọi. */
const LOAI=[['Vấn đề'],['Đã kiểm'],['Chất lượng căn cứ'],['Kết luận sẽ sai nếu'],['Phương án','Các phương án đã so'],['Rủi ro'],['Nhất quán'],['Kiểm độc lập bởi','Phản biện độc lập'],['Ý kiến độc lập','Ý kiến của phản biện và cách xử lý']];
const nhan=t=>{const m=t.match(/^([^:]{2,24}): ([\s\S]*)$/);return m?`<b>${thoat(m[1])}:</b> ${trong(m[2])}`:trong(t)};
const dongGoi=ds=>ds.flatMap(x=>x.split('\n')).filter(x=>x.trim()).map(x=>{const lui=Math.min(4,Math.floor(x.search(/\S/)/2)),t=x.trim(),m=t.match(/^(cũ|mới)\s*:\s*([\s\S]*)$/);
return/^= /.test(t)?`<pre>${thoat(t.slice(2))}</pre>`:`<p style="margin-left:${lui}em">${m?`<b>${m[1]==='cũ'?'Cũ':'Mới'}:</b> ${trong(m[2])}`:trong(t.replace(/^[-·] /,''))}</p>`}).join('');
const chinh=g=>g.tham_dinh.filter(x=>/^(Kết luận|Khuyến nghị): /.test(x));
function goi(g,tep,goiTen=x=>x){const con=g.tham_dinh.filter(x=>!/^(Kết luận|Khuyến nghị): /.test(x)),nhom=[];
for(const x of con){const l=LOAI.find(([d])=>x.startsWith(d)),cuoi=nhom[nhom.length-1],ten=l?(l[1]||l[0]):'';if(l&&cuoi?.ten!==ten)nhom.push({ten,ds:[]});else if(!cuoi)nhom.push({ten:'Thẩm định',ds:[]});const chu=l?x.slice(l[0].length).replace(/^:?\s+/,''):x;nhom[nhom.length-1].ds.push(l?.[0]==='Kiểm độc lập bởi'?chu.replace(/^[\w-]+/,goiTen):chu)}
return(chinh(g).length?`<h2>Kết luận của điều phối tổng</h2>${chinh(g).map(x=>`<p>${nhan(x)}</p>`).join('')}${g.thong_qua?`<p>${trong(g.thong_qua)}</p>`:''}`:'')
+(g.luu_y.length?`<h2>Điều cần biết trước khi xác thực</h2><ul>${g.luu_y.map(x=>`<li>${trong(x)}</li>`).join('')}</ul>`:'')
+(g.ho_so?.length?`<h2>Bộ hồ sơ để nộp</h2><ul>${g.ho_so.map(x=>`<li>${tep(x)}</li>`).join('')}</ul>`:'')
+(g.viec.length?`<h2>${g.o_hoi?.length?'Điều bác sĩ sẽ chốt':`${g.viec.length} mục sẽ được xác thực`}</h2>${g.viec.map((v,i)=>`<h3>${i+1}. ${thoat(v.ten)}</h3>${dongGoi(v.noi_dung)}${v.doc.length?`<p>Đọc thêm:</p><ul>${v.doc.map(x=>`<li>${tep(x)}</li>`).join('')}</ul>`:''}`).join('')}`:'')
+(nhom.length?`<h2>Các bước thẩm định</h2>${nhom.map(n=>`<h3>${n.ten}</h3>${n.ds.length>1?`<ul>${n.ds.map(x=>`<li>${trong(x)}</li>`).join('')}</ul>`:`<p>${trong(n.ds[0])}</p>`}`).join('')}`:'')}
return{html,thoat,goi,chinh,nhan}})();
if(typeof module!=='undefined')module.exports=DOC;
