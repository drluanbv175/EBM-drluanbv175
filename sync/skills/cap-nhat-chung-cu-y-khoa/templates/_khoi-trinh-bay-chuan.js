/* ▼ EBM-TRINH-BAY-CHUAN v1.4 ▼ — bản JavaScript của sync/skills/cap-nhat-chung-cu-y-khoa/tools/trinh_bay_chuan.py (nguồn chuẩn
   DUY NHẤT của cấu trúc trình bày; bác sĩ 06/12/2026: mọi văn bản đồng bộ chuẩn quốc tế, đồng bộ giữa hệ thống · EndNote · Obsidian).
   KHÔNG sửa tay khối này trong template: sửa nguồn _khoi-trinh-bay-chuan.js rồi chạy tools/dong_bo_khoi_trinh_bay.py; test
   tools/test_trinh_bay_chuan_20261206.py đối chiếu Python ↔ JavaScript trên cùng bộ mẫu. */
const TBC=(()=>{
  const W='[\\p{L}\\p{N}_]';
  const VIET_TAT=new RegExp('(?:(?<!'+W+')(?:vd|v\\.v|tr|cs|al|ts|bs|ths|pgs|gs|dr|mr|ms|no|fig|vol|tb|st|sl|n)|(?<![\\p{L}\\p{N}_–-])[A-ZĐ])\\.$','iu');
  const MO_CAU='«("“⚠';
  const DT='(?:bản nối tiếp|bản hợp nhất|lượt nối tiếp|bản|cập nhật|sửa|rà lại|rà soát|bổ sung|đối chiếu|đính chính)';
  const RE_CAP_NHAT=new RegExp('^(?:\\(\\d+\\)\\s*)?'+DT+'(?!'+W+')[^.:;]{0,80}?(?<!\\d)(?:(\\d{1,2})/(\\d{1,2})/(\\d{4})|ngày (\\d{1,2}) tháng (\\d{1,2}) năm (\\d{4})|(20\\d\\d)(0[1-9]|1[0-2])([0-3]\\d))(?!\\d)','iu');
  const RE_KIEM_CHUNG=/^cần bác sĩ kiểm chứng(?: trước khi áp dụng)?[.!…]?$/iu;
  const THU_TU_CHU=['MỘT','HAI','BA','BỐN','NĂM','SÁU','BẢY','TÁM','CHÍN','MƯỜI'];
  const RE_MOC=new RegExp('^(?:('+THU_TU_CHU.join('|')+')\\s*[—–:-]\\s*|\\((\\d{1,2})\\)\\s+|(\\d{1,2})[.)]\\s+(?=[^\\d\\s]))','u');
  const RE_GHI_CHU_TIEU_DE=/\s*\(((?:cập nhật|bản nối tiếp|bản|bổ sung|sửa|rà soát|rà lại)(?![\p{L}\p{N}_])[^()]*?\d{4}[^()]*)\)\s*$/iu;
  const RE_DOAN_EYEBROW=/(?:\s+—\s+|\s+·\s+|^)(?=(?:bản nối tiếp|bản hợp nhất|lượt nối tiếp|cập nhật|bổ sung|sửa)(?![\p{L}\p{N}_])[^·]{0,40}?\d{1,2}\/\d{1,2}\/\d{4})/giu;
  const TIEU_DE_LUU_Y='Giới hạn và lưu ý', TIEU_DE_LICH_SU='Lịch sử cập nhật';
  const isLower=c=>c!==c.toUpperCase()&&c===c.toLowerCase();
  const isUpper=c=>c!==c.toLowerCase()&&c===c.toUpperCase();
  // = str.isdigit() của Python: Nd + các chữ số «Digit» ngoài Nd (mũ, chỉ số dưới, số khoanh tròn ①…, ❶…).
  const isDigit=c=>/^[\p{Nd}\u00B2-\u00B3\u00B9\u1369-\u1371\u19DA\u2070\u2074-\u2079\u2080-\u2089\u2460-\u2468\u2474-\u247C\u2488-\u2490\u24EA\u24F5-\u24FD\u24FF\u2776-\u277E\u2780-\u2788\u278A-\u2792]$/u.test(c);
  const isAlpha=c=>/^\p{L}$/u.test(c);
  const wUpper=w=>w===w.toUpperCase()&&w!==w.toLowerCase();
  const chars=s=>Array.from(s);
  function laDinhDanh(a,i){let p=i;while(p>0&&a[p-1]!==' ')p--;let q=i;while(q<a.length&&a[q]!==' ')q++;
    const tok=a.slice(p,q).join('');if(tok.includes('/')||tok.includes('@')||/^(?:https?:|www\.|doi:)/i.test(tok))return true;
    let j=i;while(j>0&&isAlpha(a[j-1]))j--;if(j<i&&isUpper(a[j]))return true;
    const m=/^[\p{L}\p{N}]+/u.exec(a.slice(i+1).join(''));return !!(m&&Array.from(m[0]).some(isDigit));}
  function chuanHoa(s){
    let t=String(s==null?'':s).normalize('NFC').replace(/\s+/g,' ').trim();
    const a=chars(t), n=a.length, ra=[];
    for(let i=0;i<n;i++){const c=a[i];ra.push(c);
      if(c==='.'&&i>0&&i+2<n&&(isLower(a[i-1])||isDigit(a[i-1])||')»”%'.includes(a[i-1]))&&isUpper(a[i+1])&&isAlpha(a[i+2])&&!laDinhDanh(a,i))ra.push(' ');}
    return ra.join('');
  }
  function tachCau(s){
    const a=chars(chuanHoa(s)), n=a.length, ra=[]; let bd=0, sau=0;
    for(let i=0;i<n;i++){const c=a[i];
      if('([{'.includes(c))sau++;
      else if(')]}'.includes(c))sau=Math.max(0,sau-1);
      else if('.!?'.includes(c)&&sau===0&&i+2<n&&a[i+1]===' '){const k=a[i+2];
        if((isUpper(k)||isDigit(k)||MO_CAU.includes(k))&&!VIET_TAT.test(a.slice(bd,i+1).join(''))){ra.push(a.slice(bd,i+1).join('').trim());bd=i+2;}}}
    const du=a.slice(bd).join('');if(du.trim())ra.push(du.trim());
    return ra;
  }
  function ngayTuNhom(m){const [d,mo,y]=(m[1]?[m[1],m[2],m[3]]:m[4]?[m[4],m[5],m[6]]:[m[9],m[8],m[7]]).map(Number);
    if(!(d>=1&&d<=31&&mo>=1&&mo<=12))return null;return [y,mo,d];}
  function ngayCapNhat(c){const m=RE_CAP_NHAT.exec(c);return m?ngayTuNhom(m):null;}
  function moc(c){const m=RE_MOC.exec(c);if(!m)return null;
    const so=m[1]?THU_TU_CHU.indexOf(m[1])+1:Number(m[2]||m[3]);return [so,m[0].length];}
  const p2=x=>String(x).padStart(2,'0');
  // Bỏ ở cuối: khoảng trắng, «*», ký hiệu trang trí (\p{So} ⚪ 🔴 ✅, số khoanh ①, «•», bộ chọn biến thể) — cùng tập với _bo_trang_tri_cuoi.
  const boTrangTriCuoi=x=>x.replace(/[\s*•\uFE0F\u200D\u2460-\u24FF\p{So}]+$/u,'');
  function baoToan(goc,kq){
    const ra=[...kq.mo_dau,...kq.y.flat(),...kq.luu_y,...kq.lich_su.flatMap(b=>b.cau)];
    const g=goc.filter(c=>!RE_KIEM_CHUNG.test(c));
    if(ra.length!==g.length)return false;
    const con=[...g].sort();
    for(const c of ra){const i=con.findIndex(x=>x===c||(x.endsWith(c)&&moc(x)&&x.slice(moc(x)[1])===c));if(i<0)return false;con.splice(i,1);}
    return con.length===0;
  }
  function cauTrucKetLuan(s){
    const goc=tachCau(s), kiem_chung=goc.some(c=>RE_KIEM_CHUNG.test(c)), cau=goc.filter(c=>!RE_KIEM_CHUNG.test(c));
    const chinh=[], ban=[];
    for(const c of cau){const ng=ngayCapNhat(c);if(ng)ban.push([ng,[c]]);else if(ban.length)ban[ban.length-1][1].push(c);else chinh.push(c);}
    const luu_y=[], than=[];
    for(const c of chinh){if(luu_y.length||c.startsWith('⚠'))luu_y.push(c);else than.push(c);}
    const mc=than.map(moc); let mo_dau, y;
    if(mc.some(Boolean)){const dau=mc.findIndex(Boolean);mo_dau=than.slice(0,dau);y=[];
      for(let i=dau;i<than.length;i++){const c=than[i], m=mc[i];
        if(m){const bo=m[0]===y.length+1?m[1]:0;y.push([Array.from(c).slice(0).join('').slice(bo)]);}else y[y.length-1].push(c);}}
    else{mo_dau=[];y=than.map(c=>[c]);}
    const xep=ban.map((b,i)=>i).sort((i,j)=>{const a=ban[i][0], b=ban[j][0];return (b[0]-a[0])||(b[1]-a[1])||(b[2]-a[2])||(i-j);});
    const lich_su=xep.map(i=>({ngay:p2(ban[i][0][2])+'/'+p2(ban[i][0][1])+'/'+ban[i][0][0],cau:ban[i][1]}));
    const kq={mo_dau,y,luu_y,lich_su,kiem_chung,bao_toan:true};
    if(!baoToan(goc,kq))return {mo_dau:[],y:cau.map(c=>[c]),luu_y:[],lich_su:[],kiem_chung,bao_toan:false};
    return kq;
  }
  function tachTieuDe(q){const t=chuanHoa(q), m=RE_GHI_CHU_TIEU_DE.exec(t);
    if(!m||!t.slice(0,m.index).trim())return [t,''];return [t.slice(0,m.index).trimEnd(),m[1].trim()];}
  function tachEyebrow(e){const t=chuanHoa(e);RE_DOAN_EYEBROW.lastIndex=0;
    const vt=[...t.matchAll(RE_DOAN_EYEBROW)].map(m=>m.index);if(!vt.length)return [t,[]];
    const dau=t.slice(0,vt[0]).trim(), doan=[];
    vt.forEach((a,i)=>{const b=i+1<vt.length?vt[i+1]:t.length;const x=t.slice(a,b).replace(/^\s*[—·]\s*/u,'').trim();if(x)doan.push(x);});
    return [dau,doan];}
  // ── số mũ, số chú thích (= chuan_ky_hieu của bản Python; bác sĩ 27/12/2026) ──
  /* ▼ KY_HIEU ▼ */
  // Sinh từ trinh_bay_chuan.KY_HIEU bằng tools/dong_bo_khoi_trinh_bay.py; không sửa tay.
  const KY_HIEU=[
    "((?:^|[^0-9])10)\\s?\\^\\s?[({]?([-−–+]?[0-9]{1,2})[)}^]?(?![0-9])",
    "((?:^|[^0-9.,])10)\\*([0-9]{1,2})(?=\\s?/\\s?[A-Za-zµμ])",
    "((?:^|[^0-9.,])10)\\(([0-9]{1,2})\\)(?=\\s?/\\s?[A-Za-zµμ]|\\s?(?:cells|CFU|copies|tế bào|bản sao))",
    "([×xX*]\\s?10)([-−–][1-9]|−[1-9][0-9])(?![0-9%]|[.,·][0-9])",
    "((?:^|[^A-Za-zÀ-ỹ])[Pp](?:[- ](?:trend|value|interaction))?\\s?(?:[=<≤]|&lt;)\\s?[0-9][0-9.,·]*\\s?[×xX*]\\s?10)([-–][1-9][0-9])(?![0-9%]|[.,·][0-9])",
    "([×xX*]\\s?10)([2-9]|1[0-3])(?=\\s?/\\s?(?:[Ll]|[µμu][Ll]|m[Ll]|d[Ll]|mm|cm|kg|g|lít)(?![A-Za-zÀ-ỹ])|\\s?(?:cells?|CFU|cfu|copies|organisms?|platelets|tế bào|bản sao|tiểu cầu|bạch cầu|vi khuẩn|per|vg)(?![A-Za-zÀ-ỹ])|\\s?(?:IU|UI|U)\\s?/\\s?m?[Ll]|\\s?(?:to|and|đến|và|-|–)\\s?[<≤]?\\s?[0-9][0-9.,]*\\s?[×xX]\\s?10)",
    "((?:^|[^0-9.,])10)(9|12)(?=\\s?/\\s?(?:[Ll]|lít)(?![A-Za-zÀ-ỹ]))",
    "((?:^|[^A-Za-zÀ-ỹ_])[cdkmµμ]m)\\^?([23])(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "((?:(?:^|[^A-Za-zÀ-ỹ])(?:(?:kg|mg|g|[µμ]g|mcg|ng|IU|UI|U|mL|ml|L|l|lít|min|phút|giờ|h|day|ngày|W|kcal|kJ|Gy|mCi|MBq|mmol|mol|cells|tế bào|người|patients?)|[cm]?m[²³]?|Kg|grains|particles|spores|hạt)\\s?/\\s?|per |mỗi |(?:^|[^A-Za-zÀ-ỹ0-9.,])[0-9][0-9.,]*\\s?)m)\\^?([23])(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "(\\(\\s?m)\\^?([23])(?=\\s?\\))",
    "((?:^|[^A-Za-zÀ-ỹ])(?:mg|g|[µμ]g|ng|pg|mL|ml|[µμ]L|L|mmol|[µμ]mol|nmol|mEq|U|IU|UI|kcal|kJ|m|cm|kg|W)(?:\\s?[·⋅.]\\s?|\\s)(?:kg|min|hr?|L|l|mL|ml|dL|s|m|phút|giờ))([-−–][123])(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "((?:^|[^A-Za-zÀ-ỹ])(?:mg|g|[µμ]g|ng|pg|mL|ml|[µμ]L|L|mmol|[µμ]mol|nmol|mEq|U|IU|UI|kcal|kJ|m|cm|kg|W)(?:\\s?[·⋅.]\\s?|\\s)min)([-−–]1)(?=\\s?[·⋅.]?\\s?\\[?1[.,·]73\\s?m)",
    "((?:^|[^0-9.,])1[.,·]73\\s?m\\]?)([-−–]2)(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "((?:^|[^A-Za-zÀ-ỹ])(?:mg|g|[µμ]g|ng|pg|mL|ml|[µμ]L|L|mmol|[µμ]mol|nmol|mEq|U|IU|UI|kcal|kJ|m|cm|kg|W)(?:\\s?[·⋅.]\\s?|\\s)(?:day|d|ngày|week|tuần))(−[123])(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "(⁻[¹²³](?:\\s?[·⋅.]\\s?|\\s)(?:kg|min|hr?|L|l|mL|ml|dL|s|m|day|d|phút|giờ|ngày|week|wk|month|year|yr|tuần|tháng|năm))([-−–][123])(?![0-9A-Za-zÀ-ỹ_]|[.,·][0-9])",
    "((?:^|[^A-Za-zÀ-ỹ0-9])(?<!I1 and )(?<!I1 và )(?<!I1\\) and )(?<!I1, )(?<!I1/)(?<![Mm]ục )(?<!ACCORD )I)(2)(?=\\s*(?:[=:<>≤≥≈~¼…]|&[lg]t;)|\\s?\\(?\\s?[0-9]{1,3}(?:[.,][0-9]+)?\\s?%|\\s?\\((?:%|95)|\\s[0-9]{1,3}(?:[.,][0-9]+)?(?:[-–—,;)]|\\s(?:phần trăm|với|và|ở)(?![A-Za-zÀ-ỹ]))|[-\\s]+(?:statistics?|values?|results?|tests?|was|were|is|of|and|index|thống kê|là|cao|thấp|từ|trên|dưới|lớn|nhỏ|không|đều|gần|khoảng|chỉ|đến|tới|theo|cho|của|và|hoặc|rất|thường|vượt|bằng|nằm)(?![A-Za-zÀ-ỹ]))",
    "((?:[Hh]eterogeneity|[Ii]nconsistency|dị biệt|đồng nhất|nhất quán|thống kê|[Bb]áo cáo|[Bb]áo|[Đđ]ánh giá|[Đđ]o|[Gg]hi nhận|[Dd]ùng|[Nn]êu|[Nn]gưỡng|bằng|dù|cả ở|cao|95%|(?:assessed|measured|quantified|evaluated|calculated|estimated|expressed) (?:with|using|by|as|via)(?: the)?)[\\s,(:—–]{1,4}I)(2)(?![0-9A-Za-zÀ-ỹ_])",
    "((?:τ[2²]|[Tt]au[2²]|χ[2²]|[Cc]hi[2²]|Cochran Q|(?:^|[^A-Za-zÀ-ỹ])Q)\\)?[\\s,;/]{1,3}(?:và |and |hoặc |or )?I)(2)(?![0-9A-Za-zÀ-ỹ_])",
    "((?:^|[^A-Za-zÀ-ỹ0-9])I)(2)(?=[\\s,;/]{1,3}(?:và |and |hoặc |or )?(?:τ|[Tt]au|χ|[Cc]hi|Cochran|Q(?![A-Za-zÀ-ỹ])|khoảng dự báo|prediction interval))",
    "((?<!\\n)(?<!^)\\|[^\\S\\n]*I)(2)(?=\\s*(?:\\||$))",
    "((?:^|\\n)[^\\S\\n]*\\|[^\\S\\n]*I)(2)(?=[^\\S\\n]*\\|[^\\S\\n]*(?:[0-9<>≤≥=≈~]|&[lg]t;))",
    "((?:^|[^A-Za-zÀ-ỹ0-9])[IRr])\\^(2)(?![0-9A-Za-zÀ-ỹ_*])",
    "([χτσω]|ηp?|(?:^|[^A-Za-zÀ-ỹ_{\\x22'])(?:[Cc]hi|[Tt]au|[Ee]ta))\\^?(2)(?![0-9A-Za-zÀ-ỹ_]|[\\s-]receptor)",
    "((?:^|[^A-Za-zÀ-ỹ0-9])[Rr])(2)(?=\\s*(?:[=<>≤≥≈]|&[lg]t;)\\s*[-−]?(?:0?[.,][0-9]|[01](?![0-9.,])|[0-9.,]+\\s?%))",
    "((?:[Aa]djusted|[Pp]seudo|Nagelkerke(?:['’]s)?|McFadden|[Hh]ệ số xác định|hiệu chỉnh)[\\s-]R)(2)(?![0-9A-Za-zÀ-ỹ])",
    "((?:regression|hồi quy)\\s?\\(R)(2)(?![0-9A-Za-zÀ-ỹ])",
    "((?:^|[^A-Za-zÀ-ỹ0-9])(?:Ca|Mg|Fe|Zn|Cu|Mn|Ba|Sr|Al|Cr|Pb|Hg|Cd|Ni))([23]\\+)(?![0-9A-Za-zÀ-ỹ+])",
    "((?:^|[\\s(\\[,;>]|(?:[Ll]ow|[Hh]igh)-)(?<!itamin )(?:Na|K|H|Li))(\\+)(?![0-9A-Za-zÀ-ỹ+])",
    "(⁺\\s?/\\s?(?:Na|K|H|Li))(\\+)(?![0-9A-Za-zÀ-ỹ+])",
    "((?:^|[^A-Za-zÀ-ỹ0-9.,]))(99m(?=Tc(?![a-zà-ỹ0-9]))|18(?=F-(?:[A-Z]|[Ff]l[ou]|tetraf|choline|piflu|fallyp|sodium))|6[78](?=Ga(?![a-zà-ỹ0-9]))|177(?=Lu(?![a-zà-ỹ0-9]))|12[345](?=I(?![A-Za-zÀ-ỹ0-9]))|131(?=I(?![A-Za-zÀ-ỹ0-9]))|11(?=C-(?:PiB|PIB|acet|chol|meth))|13(?=N-(?:am|NH3))|15(?=O-(?:H2O|water|nước))|64(?=Cu(?![a-zà-ỹ0-9]))|82(?=Rb(?![a-zà-ỹ0-9]))|89(?=Zr(?![a-zà-ỹ0-9]))|90(?=Y-)|111(?=In(?![a-zà-ỹ0-9]))|201(?=Tl(?![a-zà-ỹ0-9]))|22[35](?=(?:Ra|Ac)(?![a-zà-ỹ0-9])))",
    "([\\[(])(18(?=F\\\\?(?:[\\])]|\\]-)[A-Za-z])|1[14](?=C\\\\?(?:[\\])]|\\]-)[A-Za-z])|6[48](?=(?:Ga|Cu)\\\\?(?:[\\])]|\\]-)[A-Z]))",
    "((?:^|[^A-Za-zÀ-ỹ0-9.,]))(1[34])(?=C(?:[-‐–]?\\s?(?:UBT|ure|label|or |and |hoặc |và |NMR|HSQC)|\\s?/\\s?1[34]C)(?!\\s?1[0-9][ABD]))",
    "((?:hơi thở|test thở|[Uu]rê|[Uu]rea|breath tests?)\\s\\(?|[1¹][3³]C\\s?/\\s?)(1[34])(?=C(?![a-zà-ỹ0-9]))",
    "([0-9]\\s?)(o)(?=C(?![A-Za-zÀ-ỹ0-9]))"
  ].map(x=>new RegExp(x,'gu')), KH_GIU=new RegExp("((?:https?://|www\\.)\\S+|\\b10\\.[0-9]{4,9}/\\S+|data:[a-z]+/[^\\s\\x22')<>]+|`[^`]*`|\\[\\[[^\\]|]*|\\]\\([^)]*\\)|<\/?[A-Za-z][^<>]*>|«[^»]*»(?=[^.;»]{0,40}số mũ))",'u'),
    KH_CO=new RegExp("10\\s?[\\^*(]|[×xX*]\\s?10[-−–0-9]|10(?:9|12)\\s?/|m\\^?[23]|[gnhLlsmtờydkr\\]][-−–][123]|[IRr]\\^?2|(?:[χτσω]|ηp?|hi|au|ta)\\^?2|[23]\\+|(?:Na|K|H|Li)\\+|[0-9]m?(?:Tc|F|Ga|Lu|I|C|N-|O-|Cu|Rb|Zr|Y-|In|Tl|Ra|Ac)|oC",'u');
  /* ▲ KY_HIEU ▲ */
  const KH_MU='⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻ᵐ°', nangMu=c=>KH_MU.charAt('0123456789+-−–mo'.indexOf(c))||c;
  const chuanKyHieu=v=>{const s=String(v==null?'':v);if(!KH_CO.test(s))return s;
    return s.split(KH_GIU).map((x,i)=>i%2?x:KY_HIEU.reduce((t,r)=>t.replace(r,(m,a,b)=>a+Array.from(b,nangMu).join('')),x)).join('');};
  const DAU_THANH=/[̣̀́̃̉]/g;
  // v1.3 (06/12/2026): phần nguyên âm phải là MỘT VẦN có thật (cả dạng không dấu mũ/móc) — «PII», «AGREE II», «CEA» không còn bị hạ.
  const VAN_CO_DAU='a ă â e ê i o ô ơ u ư y ai ao au ay âu ây eo êu ia iê iu oa oă oe oi oo ôi ơi ua uâ uê ui uô uơ uy ưa ưi ươ ưu yê iêu yêu oai oay oeo uây uôi uya uyê uyu ươi ươu'.split(' ');
  const KHONG_MU=s=>s.replace(/[ăâ]/gu,'a').replace(/ê/gu,'e').replace(/[ôơ]/gu,'o').replace(/ư/gu,'u');
  const VAN_HOP_LE=new Set([...VAN_CO_DAU,...VAN_CO_DAU.map(KHONG_MU)]);
  const PHU_AM_DAU=['ngh','ng','nh','ch','gh','gi','kh','ph','qu','th','tr',...'bcdđghklmnprstvx'.split(''),''];
  const RE_VAN=/^([aăâeêioôơuưy]{1,3})(?:ch|ng|nh|[cmnpt])?$/u;
  const cauTrucAmTiet=w=>PHU_AM_DAU.some(d=>{if(!w.startsWith(d))return false;const m=RE_VAN.exec(w.slice(d.length));return !!m&&VAN_HOP_LE.has(m[1]);});
  const VIET_TAT_AM_TIET=new Set(['DOAC','NOAC','THA','TIA','CAP','MAC','HAP','VAP','MI','PE','CI','MA','TAC','GI']);
  const boThanh=s=>s.normalize('NFD').replace(DAU_THANH,'').normalize('NFC');
  const laAmTiet=w=>cauTrucAmTiet(boThanh(w.toLowerCase()))&&!VIET_TAT_AM_TIET.has(w);
  const coDau=w=>/[^\x00-\x7f]/.test(w);
  const DANH_TU_RIENG=['Việt Nam','Hàn Quốc','Nhật Bản','Trung Quốc','Hoa Kỳ','Đông Nam Á','châu Á','châu Âu','châu Phi','châu Mỹ','Bộ Y tế','Hà Nội','Hồ Chí Minh'];
  const DTR=new Map(DANH_TU_RIENG.map(x=>[x.toLowerCase(),x]));
  const RE_DTR=new RegExp('(?<![\\p{L}\\p{N}_])('+[...DANH_TU_RIENG].sort((a,b)=>b.length-a.length).map(x=>x.toLowerCase()).join('|')+')(?![\\p{L}\\p{N}_])','gu');
  const KHONG_DAU_NHAN_MANH=new Set(['NHANH','SOM','MUON','CAO','THAP','MOI','RUNG','GAN','THAN','MAU','NANG','NHE','DAI','NGAN','TOAN','SUY','NGAY','SAU','HAI']);
  const RE_ISO=/(?<![\p{L}\p{N}_\/.\-])(20[0-9]{2})-([01][0-9])-([0-3][0-9])(?:[T ]([0-2][0-9]):([0-5][0-9])(?::[0-5][0-9](?:\.[0-9]+)?)?(Z|[+-][01][0-9]:?[0-5][0-9])?|\/([0-3][0-9])|([a-z]))?(?![\p{L}\p{N}_\/\-]|[.:][\p{L}\p{N}_])/gu;
  const isoVn=(m0,y,mo,d,h,mi,z,den,ban)=>{if(den)return +den>+d?d+'–'+den+'/'+mo+'/'+y:m0;if(ban)return d+'/'+mo+'/'+y+' bản '+ban;if(h&&z){const lech=z==='Z'?0:(z[0]==='+'?1:-1)*(+z.slice(1,3)*60+ +z.slice(-2));const g=new Date(Date.UTC(+y,+mo-1,+d,+h,+mi));if(g.getUTCFullYear()!==+y||g.getUTCMonth()!==+mo-1||g.getUTCDate()!==+d||g.getUTCHours()!==+h)return m0;const t=new Date(g.getTime()+(7*60-lech)*60000);return p2(t.getUTCDate())+'/'+p2(t.getUTCMonth()+1)+'/'+t.getUTCFullYear()+' '+p2(t.getUTCHours())+':'+p2(t.getUTCMinutes())+' (giờ Việt Nam)';}return d+'/'+mo+'/'+y+(h?' '+h+':'+mi:'');};
  const camTruong=t=>{const cam=new Set();for(const m of t.matchAll(/\[[^\]]*\]|«[^»]*»/g))for(let i=m.index;i<m.index+m[0].length;i++)cam.add(i);return cam;};
  function doanNhanManh(s){
    let t=chuanHoa(s), cam=camTruong(t);
    t=chuanKyHieu(t.replace(RE_ISO,(m0,y,mo,d,h,mi,z,den,ban,off)=>cam.has(off)?m0:isoVn(m0,y,mo,d,h,mi,z,den,ban)));
    cam=camTruong(t);
    const tu=[...t.matchAll(/\p{L}+/gu)].map(m=>[m.index,m.index+m[0].length]).filter(x=>!cam.has(x[0]));
    const hoa=x=>{const w=t.slice(x[0],x[1]);const satSo=(x[0]>0&&isDigit(t.charAt(x[0]-1)))||(x[1]<t.length&&isDigit(t.charAt(x[1])));return Array.from(w).length>=2&&wUpper(w)&&!satSo;};
    const hoa1=x=>{const w=t.slice(x[0],x[1]);return Array.from(w).length===1&&wUpper(w)&&coDau(w);};
    const sat=(j,k)=>/^[ \-–]+$/.test(t.slice(tu[j][1],tu[k][0]));
    const cum=[];let i=0;
    while(i<tu.length){if(!(hoa(tu[i])||(hoa1(tu[i])&&i+1<tu.length&&hoa(tu[i+1])&&sat(i,i+1)))){i++;continue;}let j=i;
      while(j+1<tu.length&&(hoa(tu[j+1])||hoa1(tu[j+1]))&&sat(j,j+1))j++;
      const nhom=tu.slice(i,j+1), chu=nhom.map(x=>t.slice(x[0],x[1]));
      if(chu.some(w=>Array.from(w).length>=2&&(coDau(w)||KHONG_DAU_NHAN_MANH.has(w))&&laAmTiet(w)))cum.push(nhom);i=j+1;}
    const ra=[];let bd=0;
    for(const nhom of cum){const a=nhom[0][0], b=nhom[nhom.length-1][1];if(a>bd)ra.push([t.slice(bd,a),false]);
      const doan=[];let p=a;
      for(const [x0,x1] of nhom){doan.push(t.slice(p,x0));const w=t.slice(x0,x1);doan.push(laAmTiet(w)?w.toLowerCase():w);p=x1;}
      let chu=doan.join('').replace(RE_DTR,m=>DTR.get(m));const truoc=boTrangTriCuoi(t.slice(0,a));
      if((!/[\p{L}\p{N}_]/u.test(truoc)||'.!?:—'.includes(truoc.slice(-1)))&&isLower(chu.charAt(0)))chu=chu.charAt(0).toUpperCase()+chu.slice(1);
      ra.push([chu,true]);bd=b;}
    if(bd<t.length)ra.push([t.slice(bd),false]);
    return ra.filter(x=>x[0]);
  }
  const esc=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const htmlNhanManh=s=>doanNhanManh(s).map(([x,d])=>d?'<strong>'+esc(x)+'</strong>':esc(x)).join('');
  const vanBanThuong=s=>doanNhanManh(s).map(x=>x[0]).join('');
  const hoaDau=s=>{const m=/^\p{L}+/u.exec(s);if(!m)return s;const w=m[0], sau=s.charAt(m[0].length);
    if(Array.from(w).length<2||!(w===w.toLowerCase()&&w!==w.toUpperCase())||(sau&&(isDigit(sau)||sau==='=')))return s;
    return s.charAt(0).toUpperCase()+s.slice(1);};
  const ngayVn=s=>{const x=chuanHoa(s);RE_ISO.lastIndex=0;const mz=new RegExp('^(?:'+RE_ISO.source+')$','u').exec(x);if(mz&&mz[6])return isoVn(...mz).slice(0,10);const m=/^(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$/u.exec(x);return m?m[3]+'/'+m[2]+'/'+m[1]:x;};
  function lichSuDayDu(conclusion,question,eyebrow){
    const ls=cauTrucKetLuan(conclusion).lich_su.map(b=>({ngay:b.ngay,cau:[...b.cau]}));
    const them=[];const gc=tachTieuDe(question||'')[1];if(gc)them.push(gc);them.push(...tachEyebrow(eyebrow||'')[1]);
    for(const chu of them){const m=/(?<!\d)(\d{1,2})\/(\d{1,2})\/(\d{4})(?!\d)|ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})/u.exec(chu);let ngay='';
      if(m){const [d,mo,y]=(m[1]?[m[1],m[2],m[3]]:[m[4],m[5],m[6]]).map(Number);ngay=p2(d)+'/'+p2(mo)+'/'+String(y).padStart(4,'0');}
      ls.push({ngay,cau:[chu]});}
    const gop=new Map();let k=0;
    for(const b of ls){if(b.ngay&&gop.has(b.ngay))gop.get(b.ngay).cau.push(...b.cau);else gop.set(b.ngay||('#'+(k++)),{ngay:b.ngay,cau:[...b.cau]});}
    const khoa=b=>{if(!b.ngay)return [1,0,0,0];const [d,mo,y]=b.ngay.split('/').map(Number);return [0,-y,-mo,-d];};
    return [...gop.values()].map((b,i)=>[b,i]).sort((x,y)=>{const a=khoa(x[0]), c=khoa(y[0]);for(let q=0;q<4;q++)if(a[q]!==c[q])return a[q]-c[q];return x[1]-y[1];}).map(x=>x[0]);
  }
  function htmlKetLuan(s,question,eyebrow){
    const k=cauTrucKetLuan(s), ra=[];
    for(const c of k.mo_dau)ra.push('<p class="kl-mo">'+htmlNhanManh(c)+'</p>');
    if(k.y.length)ra.push('<ol class="kl-y">'+k.y.map(khoi=>'<li>'+khoi.map(c=>htmlNhanManh(hoaDau(c))).join(' ')+'</li>').join('')+'</ol>');
    if(k.luu_y.length)ra.push('<div class="kl-luuy"><div class="kl-h">'+TIEU_DE_LUU_Y+'</div><ul>'+k.luu_y.map(c=>'<li>'+htmlNhanManh(c)+'</li>').join('')+'</ul></div>');
    const ls=lichSuDayDu(s,question,eyebrow);
    if(ls.length){const hang=ls.map(b=>'<tr><td class="kl-ngay">'+(b.ngay||'—')+'</td><td>'+b.cau.map(c=>'<div class="kl-cau">'+htmlNhanManh(hoaDau(c))+'</div>').join('')+'</td></tr>').join('');
      ra.push('<details class="kl-ls"><summary>'+TIEU_DE_LICH_SU+' ('+ls.length+')</summary><table><thead><tr><th>Ngày</th><th>Nội dung</th></tr></thead><tbody>'+hang+'</tbody></table></details>');}
    return ra.join('')||'—';
  }
  // ── trường văn bản của MỤC chứng cứ (= phan_doan / the_muc / html_doan / html_ghi_chu_muc của bản Python) ──
  const TIEU_DE_DOI_CHIEU='Đối chiếu và lịch sử thẩm định', TIEU_DE_CHO_BAC_SI='Việc chờ bác sĩ';
  const THE_MUC=[['action','Khuyến cáo / hành động'],['effectText','Hiệu quả và tác hại'],['gradeSource','Cơ sở phân hạng'],
    ['gradeBy','Tổ chức phân hạng'],['monitoring','Theo dõi'],['vn','Bối cảnh Việt Nam'],['safety','An toàn / chuyển tuyến'],['flag','Lưu ý']];
  const tenTruong=(khoa,item)=>khoa==='effectText'?((item&&item.effect)?'Hiệu số (theo nguồn)':'Tóm tắt nghiên cứu (theo nguồn)'):((THE_MUC.find(x=>x[0]===khoa)||[0,khoa])[1]);
  const LOAI_GHI_CHU=[['cho_bac_si',TIEU_DE_CHO_BAC_SI,'cần bác sĩ (?!kiểm chứng)'],['nguon_moi','Nguồn mới hơn chưa đọc','nguồn mới hơn'],
    ['dat_canh','Đặt cạnh (chưa phán chiều)','đặt cạnh'],['kiem_phien_ban','Kiểm phiên bản','đã kiểm phiên bản'],
    ['vuot_qua','Kiểm vượt-qua','lượt vượt-qua'],['muc_doc','Mức đọc nguồn','(?:đã đọc toàn văn|chỉ đọc tóm tắt|đã đối chiếu toàn văn|đọc toàn văn)'],
    ['tham_dinh','Thẩm định máy','thẩm định máy'],['ghi_chu','Ghi chú','ghi chú\\s*:'],['lich_su',TIEU_DE_LICH_SU,null]];
  const NHAN_LOAI=Object.fromEntries(LOAI_GHI_CHU.map(x=>[x[0],x[1]]));
  const RE_MO_GHI_CHU=LOAI_GHI_CHU.filter(x=>x[2]).map(x=>[x[0],new RegExp('^'+x[2],'iu')]);
  const RE_VE_NOI_DUNG=/^(?:tuyệt đối \(|tóm tắt pubmed:|toàn văn(?: pmc)?\s*[:(]|đề xuất|áp dụng|phần áp dụng|chống chỉ định|cảnh báo|tương tác|thận trọng|liều\s*:)/iu;
  const RE_NGAY_BAT_KY=/(?<!\d)(?:(\d{1,2})\/(\d{1,2})\/(\d{4})|ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})|(20\d\d)(0[1-9]|1[0-2])([0-3]\d))(?!\d)/u;
  const laMoGhiChu=x=>{for(const [k,r] of RE_MO_GHI_CHU)if(r.test(x))return k;return null;};
  // v1.2 (06/12/2026): KHÔNG cắt bên trong ngoặc ( ) / [ ] — «ACG 2026 (GRADE; đọc toàn văn …): …» từng bị cắt tại «; ».
  const doSauNgoac=s=>{let d=0;for(const ch of s){if(ch==='('||ch==='[')d++;else if((ch===')'||ch===']')&&d>0)d--;}return d;};
  // v1.2: ghép đoạn giữ « · » (đoạn trước kết bằng . ! ? : ; ⇒ dấu cách) — bản JS của trinh_bay_chuan.noi_doan
  function noiDoan(chinh,bien){const d=(chinh||[]).map(x=>String(x).trim()).filter(Boolean);let ra='';
    d.forEach((x,i)=>{if(i)ra+='.!?:;'.includes(d[i-1].slice(-1))?' ':' · ';ra+=bien?bien(x):x;});return ra;}
  function tachDoan(cau){const ra=[], phan=[];let bd0=0;
    for(const m of cau.matchAll(/\s+·\s+/gu)){if(!doSauNgoac(cau.slice(0,m.index))){phan.push(cau.slice(bd0,m.index));bd0=m.index+m[0].length;}}
    phan.push(cau.slice(bd0));
    for(const x of phan){let bd=0;
      for(const m of x.matchAll(/;\s+|\s+[—|]\s+|(?<=[.!?])\s+/gu)){if(doSauNgoac(x.slice(0,m.index)))continue;
        const k=laMoGhiChu(x.slice(m.index+m[0].length));
        if(k&&!(k==='dat_canh'&&m[0].includes('—'))){ra.push(x.slice(bd,m.index));bd=m.index+m[0].length;}}
      ra.push(x.slice(bd));}
    return ra.map(y=>y.trim()).filter(Boolean);}
  function ngayDoan(x){const m=RE_NGAY_BAT_KY.exec(x.slice(0,160));if(!m)return '';const g=ngayTuNhom(m);return g?p2(g[2])+'/'+p2(g[1])+'/'+String(g[0]).padStart(4,'0'):'';}
  const chuSo=s=>s.match(/[\p{L}\p{N}_]+/gu)||[];
  const cungDay=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
  function phanDoan(s){
    const goc=tachCau(s), kiem_chung=goc.some(c=>RE_KIEM_CHUNG.test(c)), giu=goc.filter(c=>!RE_KIEM_CHUNG.test(c));
    const doan=giu.flatMap(tachDoan), chinh=[], ghi_chu=[];let hien=null;
    for(const d of doan){let k=laMoGhiChu(d);
      if(!k&&d.includes('ĐẶT CẠNH'))k='dat_canh';
      if(!k&&ngayCapNhat(d))k='lich_su';
      if(k){hien={loai:k,nhan:NHAN_LOAI[k],ngay:ngayDoan(d),noi_dung:[d]};ghi_chu.push(hien);}
      else if(hien&&!RE_VE_NOI_DUNG.test(d))hien.noi_dung.push(d);
      else{hien=null;chinh.push(d);}}
    const sau=[...chinh,...ghi_chu.flatMap(g=>g.noi_dung)];
    if(!cungDay([...sau].sort(),[...doan].sort())||!cungDay(chuSo(giu.join(' ')),chuSo(doan.join(' '))))
      return {chinh:doan,ghi_chu:[],kiem_chung,bao_toan:false};
    return {chinh,ghi_chu,kiem_chung,bao_toan:true};
  }
  const khoaNgay=n=>{if(!n)return [1,0,0,0];const [d,mo,y]=n.split('/').map(Number);return [0,-y,-mo,-d];};
  function theMuc(item){const truong=[], cho=[], dc=[];let bt=true;
    for(const [khoa] of THE_MUC){const ten=tenTruong(khoa,item), v=item&&item[khoa];if(typeof v!=='string'||!v.trim())continue;
      const pd=phanDoan(v);bt=bt&&pd.bao_toan;if(pd.chinh.length)truong.push([khoa,ten,pd.chinh]);
      for(const g0 of pd.ghi_chu){const g={...g0,truong:ten};(g.loai==='cho_bac_si'?cho:dc).push(g);}}
    const tt=Object.fromEntries(LOAI_GHI_CHU.map((x,i)=>[x[0],i]));
    const kk=g=>[tt[g.loai],...khoaNgay(g.ngay)];
    dc.sort((a,b)=>{const x=kk(a), y=kk(b);for(let q=0;q<5;q++)if(x[q]!==y[q])return x[q]-y[q];return 0;});
    return {truong,cho_bac_si:cho,doi_chieu:dc,bao_toan:bt};}
  function htmlDoan(chinh){if(!chinh||!chinh.length)return '';
    if(chinh.length===1)return '<p class="tm-p">'+htmlNhanManh(hoaDau(chinh[0]))+'</p>';
    return '<ul class="tm-y">'+chinh.map(c=>'<li>'+htmlNhanManh(hoaDau(c))+'</li>').join('')+'</ul>';}
  function htmlGhiChuMuc(the){const ra=[];
    if(the.cho_bac_si.length)ra.push('<div class="tm-cho"><div class="kl-h">⚑ '+TIEU_DE_CHO_BAC_SI+'</div><ul>'+the.cho_bac_si.map(g=>'<li>'+noiDoan(g.noi_dung,c=>htmlNhanManh(hoaDau(c)))+'</li>').join('')+'</ul></div>');
    if(the.doi_chieu.length){const nhom=[];let loai=null;
      for(const g of the.doi_chieu){if(g.loai!==loai){nhom.push([g.nhan,[]]);loai=g.loai;}
        const meta=g.ngay?g.ngay+' · '+g.truong:g.truong;
        nhom[nhom.length-1][1].push('<div class="tm-gc"><div class="tm-gm">'+esc(meta)+'</div><div>'+noiDoan(g.noi_dung,c=>htmlNhanManh(hoaDau(c)))+'</div></div>');}
      ra.push('<details class="kl-ls tm-dc"><summary>'+TIEU_DE_DOI_CHIEU+' ('+the.doi_chieu.length+')</summary>'+nhom.map(([n,x])=>'<div class="tm-nhom"><div class="tm-nh">'+n+'</div>'+x.join('')+'</div>').join('')+'</details>');}
    return ra.join('');}
  // ── Ô HÌNH ẢNH của mục (= hinh_anh_muc / html_hinh_anh của bản Python; bác sĩ 25/12/2026) ──
  const TIEU_DE_DAU_HIEU='Dấu hiệu hình ảnh', TIEU_DE_BOI_CANH='Đặt trong bối cảnh người bệnh', TIEU_DE_ANH='Hình minh hoạ';
  const DAU_HIEU=[['sign','Đặc điểm hình ảnh'],['disease','Bệnh liên quan'],['reliability','Độ tin cậy của dấu hiệu'],['differential','Giúp phân biệt'],
    ['impact','Ảnh hưởng đến điều trị'],['standard','Tiêu chuẩn và phân loại chuẩn hoá']];
  const BOI_CANH=[['symptoms','Triệu chứng'],['history','Tiền sử'],['labs','Xét nghiệm'],['risks','Yếu tố nguy cơ'],['ddx','Chẩn đoán phân biệt']];
  const RE_TEP_ANH=/^[A-Za-z0-9][A-Za-z0-9_-]*\.(?:jpg|jpeg|png|webp)$/;
  function hinhAnhMuc(item){const im=(item&&item.imaging&&typeof item.imaging==='object')?item.imaging:{}, bc=(im.context&&typeof im.context==='object')?im.context:{};
    const lay=(ds,o)=>ds.filter(([k])=>typeof o[k]==='string'&&o[k].trim()).map(([k,n])=>[n,o[k].trim()]);
    const anh=(Array.isArray(item&&item.images)?item.images:[]).filter(a=>a&&RE_TEP_ANH.test(String(a.file||'')));
    return {dau_hieu:lay(DAU_HIEU,im),boi_canh:lay(BOI_CANH,bc),anh};}
  const escNhay=x=>esc(x).replace(/"/g,'&quot;').replace(/'/g,'&#x27;');
  function htmlHinhAnh(item,goc){const h=hinhAnhMuc(item), g=goc==null?'hinh-anh/':goc, ra=[];
    const bang=(ten,ds)=>ds.length?'<div class="ha-h">'+ten+'</div><dl class="ha-b">'+ds.map(([n,c])=>'<dt>'+n+'</dt><dd>'+htmlNhanManh(c)+'</dd>').join('')+'</dl>':'';
    if(h.anh.length)ra.push('<div class="ha-luoi">'+h.anh.map(a=>'<figure class="ha-f"><a href="'+escNhay(g+a.file)+'" target="_blank" rel="noopener"><img loading="lazy" src="'+escNhay(g+a.file)+'" alt="'+escNhay(String(a.kind||'Hình'))+'"></a><figcaption><b>'+esc(String(a.kind||'Hình'))+'.</b> '+htmlNhanManh(String(a.caption||''))+'<span class="ha-n">'+esc(String(a.credit||''))+'</span></figcaption></figure>').join('')+'</div>');
    ra.push(bang(TIEU_DE_DAU_HIEU,h.dau_hieu),bang(TIEU_DE_BOI_CANH,h.boi_canh));return ra.join('');}
  return {chuanKyHieu,KY_HIEU,ngayVn,chuanHoa,tachCau,cauTrucKetLuan,tachTieuDe,tachEyebrow,doanNhanManh,htmlNhanManh,vanBanThuong,lichSuDayDu,htmlKetLuan,
    THE_MUC,tenTruong,phanDoan,noiDoan,theMuc,htmlDoan,htmlGhiChuMuc,hinhAnhMuc,htmlHinhAnh};
})();
/* ▲ EBM-TRINH-BAY-CHUAN ▲ */
