#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ban_do_3d_bac_si.py — phần việc của BÁC SĨ làm trọn ngay trên bản đồ 3D (bác sĩ 28/12/2026: «Các tác vụ được thực hiện một
cách đầy đủ trên bàn đồ 3D»). Dùng bởi `ban_do_3d_nghien_cuu.py --mo`, không chạy riêng.

Trước đó bản đồ chỉ đo và giao việc: muốn đọc gói, xác thực, trả lời câu hỏi hay mở hồ sơ thì phải rời bản đồ. Nay:
  - đọc trọn gói chờ xác thực, đọc hồ sơ căn cứ, xem tài liệu từng cổng ngay trên trang;
  - trả lời câu hỏi đang chờ: máy ghi nguyên văn vào sổ `quyet_dinh_cho.py`, rồi giao điều phối tổng làm tiếp;
  - xác thực: bấm trên bản đồ, gõ DONG-Y ở hộp của máy hiện đè lên bản đồ, rồi xem từng mục đang ghi ngay trên bản đồ (bác sĩ 28/12/2026: «Tất cả phải
    được thực hiện chi tiết trên bản đồ 3D và thực hiện các tác vụ trên đó»).

Ranh giới: agent chạy trên máy này về nguyên tắc cũng gọi được máy chủ bản đồ, nên trang mạng không bao giờ là bằng chứng có
bác sĩ ở đó. Vì thế:
  - XÁC THỰC: máy chủ chỉ khởi động `ky_mot_lan.py --ky-tren-ban-do` rồi thuật lại nó đang làm gì. Lời DONG-Y do CHÍNH công cụ ấy hỏi bằng hộp của hệ điều
    hành; trang và máy chủ không có đường nào chuyển lời ấy. Mọi chốt của công cụ giữ nguyên. Máy không có hộp gõ chữ thì mở cửa sổ của nút.
  - TRẢ LỜI CÂU HỎI, TỰ MỞ CÙNG MÁY: chỉ làm khi có người bấm trên hộp xác nhận của hệ điều hành; hộp hiện nguyên văn điều sắp làm.
  - ĐỌC, MỞ TỆP: chỉ tài liệu trong audit/ và exports/<đề tài>/, chỉ các đuôi ở `MO_DUOC`; không mở được tệp chạy."""
from __future__ import annotations

import base64
import http.client
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import unquote

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import hop_hoi_may as HH  # noqa: E402 — hộp hỏi của hệ điều hành
import quyet_dinh_cho as QDC  # noqa: E402

CONG_MANG = 8977  # địa chỉ cố định của bản đồ hệ nghiên cứu: tab bác sĩ đã ghim phải mở lại được ở đúng chỗ cũ
NUT = "Xac Thuc Thong Qua"
DOC_DUOC = {".md", ".txt"}
MO_DUOC = DOC_DUOC | {".docx", ".pdf", ".xlsx", ".pptx", ".csv", ".png", ".jpg"}
TRAN_DOC = 2_000_000
ANH_DUOC, TRAN_ANH = {".png": "image/png", ".jpg": "image/jpeg"}, 8_000_000  # hình in ngay trong hồ sơ; TRAN_ANH là tổng của một hồ sơ
NGUON = "ban-do-3d"
DONG_Y, KHONG = "Đúng, ghi lại", "Không ghi"
CHO_BAM = 180  # giây chờ người bấm hộp xác nhận; hết giờ là không ghi
TRAN_LOI, TRAN_HOP = 1200, 1600  # chữ của một câu trả lời, của cả hộp: dài hơn thì hộp cao quá màn hình, người bấm không đọc hết
CHO_CUA_SO = 25  # giây chờ thấy cửa sổ của nút chạy thật; quá hạn thì báo chưa mở được, không báo bừa là đã mở
DAU_BAO = "@@"  # đầu dòng máy đọc của `ky_mot_lan.py --ky-tren-ban-do`
TAM = "xac-thuc-"  # đầu tên thư mục tạm của một lần xác thực
NHO_XAC_THUC = 900  # giây còn nhớ kết quả một lần xác thực, để trang tải lại vẫn hiện được
TEN_NHAT_KY, DONG_NHAT_KY = "ban-do-3d-nhat-ky.jsonl", 400
_MOT_HOP = threading.Lock()  # mỗi lúc một hộp: hai hộp chồng nhau thì người bấm không biết đang đồng ý điều gì

# Tên tài liệu cho người đọc. Tệp ngoài bảng thì hiện tên tệp: không đoán.
TEN_TAI_LIEU = {
    "G0_A1_PICO_FINER": "Câu hỏi nghiên cứu, PICO, FINER", "G1_A1b_PROJECT_CHARTER": "Điều lệ đề tài",
    "G1_A2_PROTOCOL_DESIGN": "Thiết kế, đề cương lõi", "G1_A2b_EVIDENCE_LEDGER": "Sổ bằng chứng",
    "G1_A13_IMPLEMENTATION_PLAN": "Kế hoạch triển khai", "G1_A13b_RISK_REGISTER": "Sổ rủi ro", "G1_KINH_TE_Y_TE": "Phân tích kinh tế y tế",
    "G2_A3_ETHICS_PACKAGE": "Hồ sơ đạo đức", "G2_SAFETY_PLAN": "Kế hoạch an toàn người tham gia", "G3_A4_SAMPLE_SIZE": "Cỡ mẫu",
    "G3_BO_BIEN_SO": "Bộ biến số", "G4_A5_SAP_FINAL": "Kế hoạch phân tích thống kê", "G5_A6_DATA_MGMT": "Kế hoạch quản lý dữ liệu",
    "G6_A7_ANALYSIS_SCRIPTS": "Kết quả phân tích", "G6_DIEN_GIAI": "Diễn giải kết quả", "G7_A8_MANUSCRIPT": "Bản thảo",
    "G7_A8_MANUSCRIPT_EN": "Bản thảo tiếng Anh", "A12_CITATION_VERIFICATION": "Kiểm trích dẫn", "G8_A9_PRESUBMISSION": "Phản biện trước khi nộp",
    "G9_A10_AUTHOR_INTEGRITY": "Khai báo của tác giả", "G9_COVER_LETTER": "Thư nộp bài", "REPORTING_CHECKLIST": "Bảng kiểm chuẩn báo cáo",
    "DE_CUONG_THONG_NHAT": "Đề cương thống nhất", "DE_CUONG_NOP_HOI_DONG": "Đề cương nộp Hội đồng", "SO_TRANG_THAI": "Sổ trạng thái đề tài",
    "PHIEU_CHOT_G0_G1": "Phiếu chốt câu hỏi và đề cương lõi",
}
#: Tài liệu bác sĩ cần ở cổng này mà bảng nhiệm vụ của cổng không khai là đầu ra.
THEM_O_CONG = {"G2": ("DE_CUONG_NOP_HOI_DONG",)}


# ── Đọc và mở hồ sơ ──────────────────────────────────────────────────────────────────────────────────────────────────
def bo_bam(duong: str) -> str:
    """Bỏ mã băm trong ngoặc vuông mà gói xác thực ghi sau tên tệp."""
    return re.sub(r"\s+\[[^\]]*\]$", "", duong.strip())


def tep_ho_so(goc: Path, duong: Any, study: str = "") -> Path:
    """Đường dẫn trang gửi lên → tệp thật. Chỉ nhận tài liệu của audit/, của exports/, và gói căn cứ của câu đang chờ; lạ ⇒ ValueError.

    Gói xác thực ghi tệp kèm mã băm trong ngoặc vuông, có lúc chỉ ghi tên tệp trong thư mục đề tài: nhận cả hai kiểu."""
    p = Path(bo_bam(duong)) if isinstance(duong, str) and duong.strip() else None
    if p is None or p.is_absolute() or any(x.startswith(".") for x in p.parts) or p.suffix.lower() not in MO_DUOC:
        raise ValueError("Tệp này không mở được từ bản đồ.")
    yk = goc / "medical-ebm-automation"
    goi = {(nen / m["goi"]).resolve() for m in QDC.dang_cho(QDC.doc(goc / "state" / QDC.TEN_SO)[0]) for nen in (goc, yk)}
    cho_phep = [(goc / "audit").resolve(), (yk / "exports").resolve()]
    for nen in (goc, yk, *([yk / "exports" / study] if study else [])):
        that = (nen / p).resolve()
        if that.is_file() and that.suffix.lower() in MO_DUOC and (that in goi or any(that.is_relative_to(g) for g in cho_phep)):
            return that
    raise ValueError("Không thấy tệp này trong hồ sơ. Có thể tệp vừa được đổi tên.")


def doc_tep(goc: Path, duong: Any, study: str = "") -> Dict[str, Any]:
    """Nội dung một tài liệu để đọc ngay trên trang, kèm bản Word cùng tên nếu có."""
    p = tep_ho_so(goc, duong, study)
    if p.suffix.lower() not in DOC_DUOC or p.stat().st_size > TRAN_DOC:
        raise ValueError("Tệp này mở bằng ứng dụng của máy, không đọc được trên trang.")
    word, chu = p.with_suffix(".docx"), p.read_text(encoding="utf-8", errors="replace")
    return {"ten": ten_tai_lieu(p, study), "tep": p.name, "noi_dung": chu, **lien_ho_so(goc, p, chu, study),
            "sua_luc": _gio(p), "word": duong_hien(goc, word) if word.is_file() else ""}


def lien_ho_so(goc: Path, p: Path, chu: str, study: str = "") -> Dict[str, Dict[str, str]]:
    """Chỗ hồ sơ nhắc tới tài liệu khác, bằng liên kết hay bằng tên tệp đặt trong dấu huyền: chữ đã viết → đường dẫn trang gửi lại được (`lien`),
    kèm chính các hình in trong hồ sơ (`anh`), vì trang không được tự lấy tệp nào của máy.

    Tính từ thư mục chứa hồ sơ trước, rồi từ gốc như `tep_ho_so`. Chỉ kê thứ mở được thật: trên trang không có liên kết bấm vào là báo lỗi."""
    ra: Dict[str, str] = {}
    anh: Dict[str, str] = {}
    hinh, con = set(re.findall(r"!\[[^\]]*\]\(([^()\s]+)\)", chu)), TRAN_ANH
    for d in dict.fromkeys(a or b for a, b in re.findall(r"\]\(([^()\s]+)\)|`([^`\n]+)`", chu)):
        ten = unquote(d.split("#")[0])
        if "://" in d or Path(ten).suffix.lower() not in MO_DUOC:
            continue
        for nen in (p.parent, None):
            try:
                that = tep_ho_so(goc, (nen / ten).resolve().relative_to(goc.resolve()).as_posix() if nen else ten, study)
                ra[d] = duong_hien(goc, that)
                if d in hinh and that.suffix.lower() in ANH_DUOC and that.stat().st_size <= con:
                    con -= that.stat().st_size
                    anh[d] = f"data:{ANH_DUOC[that.suffix.lower()]};base64,{base64.b64encode(that.read_bytes()).decode('ascii')}"
                break
            except (ValueError, OSError):
                continue
    return {"lien": ra, "anh": anh}


def duong_hien(goc: Path, p: Path) -> str:
    """Đường dẫn tương đối để trang gửi lại được. Luôn viết bằng «/», kể cả trên Windows: gói xác thực và sổ câu hỏi cũng ghi như vậy."""
    for nen in (goc / "medical-ebm-automation", goc):
        try:
            return p.resolve().relative_to(nen.resolve()).as_posix()
        except ValueError:
            continue
    return p.name


def _gio(p: Path) -> str:
    return datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(timespec="minutes")


def ten_tai_lieu(p: Path, study: str = "") -> str:
    goc_ten = p.stem.removesuffix(f"_{study}") if study else p.stem
    return TEN_TAI_LIEU.get(goc_ten, p.stem.replace("_", " "))


def tai_lieu_cong(goc: Path, study: str, cong: str, dau_ra: List[str]) -> List[Dict[str, Any]]:
    """Tài liệu ĐANG CÓ của một cổng, mỗi tài liệu một dòng dù có cả bản Markdown lẫn Word. Bản lưu và tệp của máy không liệt kê."""
    thu_muc = goc / "medical-ebm-automation" / "exports" / study
    ten = [x.strip().replace("<mã>", study) for d in dau_ra for x in re.split(r"\s+hoặc\s+", d)] + [f"{t}_{study}.md" for t in THEM_O_CONG.get(cong, ())]
    stem = list(dict.fromkeys([Path(x).stem for x in ten if Path(x).suffix == ".md" and "/" not in x]
                              + sorted(p.stem for p in thu_muc.glob(f"{cong}_A*_{study}.md"))))
    ra = []
    for s in stem:
        md, khac = thu_muc / f"{s}.md", next((q for q in (thu_muc / f"{s}{d}" for d in (".docx", ".pdf")) if q.is_file()), None)
        if md.is_file() or khac:
            ra.append({"ten": ten_tai_lieu(Path(s), study), "sua_luc": _gio(md if md.is_file() else khac),
                       "doc": duong_hien(goc, md) if md.is_file() else "", "mo": duong_hien(goc, khac) if khac else ""})
    return ra


def mo_bang_may(p: Path) -> None:
    """Mở tệp hay thư mục bằng ứng dụng mặc định của máy."""
    try:
        if os.name == "nt":
            os.startfile(str(p))  # type: ignore[attr-defined]  # noqa: S606
            return
        r = subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(p)], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        raise ValueError(f"Máy không mở được tệp này ({type(e).__name__}).") from e
    if r.returncode:
        raise ValueError("Máy không mở được tệp này.")


# ── Xác thực: máy chủ chỉ khởi động công cụ và thuật lại, không xác thực thay ────────────────────────────────────────
_TU_CHOI = re.compile(r"^\s*(?:✗|⛔|🔴|❌)\s*(\S.*)$")


def ly_do_dung(loi: str) -> str:
    """Vì sao công cụ dừng, rút từ lời của nó: dòng từ chối cuối cùng và các dòng thụt vào ngay sau. Lời đầy đủ dài cả trang mà lý do nằm ở cuối;
    không có dòng nào như thế thì trả rỗng, trang để bác sĩ đọc nguyên lời của công cụ chứ không đoán thay."""
    dong = loi.splitlines()
    i = max((k for k, x in enumerate(dong) if _TU_CHOI.match(x)), default=-1)
    if i < 0:
        return ""
    ra = [_TU_CHOI.sub(r"\1", dong[i])]
    for x in dong[i + 1:]:
        if not x.strip() or not x[0].isspace():
            break
        ra.append(x.strip())
    chu = "\n".join(ra)
    return chu if len(chu) <= 900 else chu[:900].rsplit(None, 1)[0] + "…"


class XacThuc:
    """Một lần xác thực bấm từ bản đồ. Công cụ xác thực chạy riêng, tự hỏi bác sĩ bằng hộp của máy; ở đây chỉ đưa cho nó ĐÚNG gói trang đang hiện và
    đọc lại từng bước. Lời của công cụ ghi ra tệp tạm chứ không qua ống dẫn: bản đồ có tắt giữa chừng thì phần đang ghi vẫn chạy trọn."""

    def __init__(self, goc: Path, cong_cu: Path, python: str, xong: Callable[[str], None] = lambda _s: None) -> None:
        self.goc, self.cong_cu, self.python, self.xong = goc, cong_cu, python, xong
        self._lan: Dict[str, Dict[str, Any]] = {}
        self._khoa, self._mot_luot = threading.Lock(), threading.Lock()

    def dang(self) -> Optional[Dict[str, Any]]:
        """Lần đang chạy; không có thì lần vừa xong ít phút. None: không có gì để hiện."""
        with self._khoa:
            chay = next((v for v in self._lan.values() if "ma" not in v), None)
            v = chay or max((v for v in self._lan.values() if time.time() - v["het"] < NHO_XAC_THUC), key=lambda v: v["het"], default=None)
            return v and {"id": v["id"], "study": v["study"], "xong": "ma" in v}

    def dang_ghi(self, study: str) -> bool:
        v = self.dang()
        return bool(v and v["study"] == study and not v["xong"])

    def bat_dau(self, study: str, goi: Dict[str, Any], ten: str) -> str:
        """Trả mã để trang hỏi tiếp. Bấm lần nữa khi lần trước của cùng đề tài chưa xong thì trả lại đúng lần ấy, không hiện hai hộp."""
        if os.environ.get("CLAUDECODE"):
            raise ValueError("Bản đồ này do một phiên Claude mở nên không xác thực được từ đây. Tắt đi rồi mở lại bằng nút «Ban Do 3D Nghien Cuu».")
        with self._mot_luot:  # bấm đúp là hai yêu cầu tới cùng lúc
            return self._mo(study, goi, ten)

    def _mo(self, study: str, goi: Dict[str, Any], ten: str) -> str:
        cu = self.dang()
        if cu and not cu["xong"]:
            if cu["study"] == study:
                return str(cu["id"])
            raise ValueError("Một đề tài khác đang được xác thực. Đợi xong rồi bấm lại.")
        for cu_ in Path(tempfile.gettempdir()).glob(TAM + "*"):  # bản đồ tắt giữa chừng thì lần ấy không ai dọn
            if cu_.is_dir() and time.time() - cu_.stat().st_mtime > 86400:
                shutil.rmtree(cu_, ignore_errors=True)
        thu_muc = Path(tempfile.mkdtemp(prefix=TAM))
        try:
            (thu_muc / "goi.json").write_text(json.dumps({**goi, "ten": ten, "viec": [
                {**v, "doc": [x["tep"] if isinstance(x, dict) else x for x in v.get("doc") or []]} for v in goi.get("viec") or []]}, ensure_ascii=False), encoding="utf-8")
            with (thu_muc / "loi.txt").open("wb") as f:
                # --yk: đúng cây hồ sơ bản đồ đang hiện. Bỏ đi thì công cụ tự tìm cây chính, tức là đọc một nơi mà ghi vào nơi khác
                p = subprocess.Popen([self.python, "-B", "-u", str(self.cong_cu), "--study", study, "--yk", str(self.goc / "medical-ebm-automation"),
                                      "--ky-tren-ban-do", str(thu_muc / "goi.json")],
                                     cwd=str(self.goc), stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=os.name != "nt",
                                     env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
        except OSError as e:
            shutil.rmtree(thu_muc, ignore_errors=True)
            raise ValueError("Máy chưa khởi động được công cụ xác thực. Đợi một lát rồi bấm lại.") from e
        ma = secrets.token_hex(6)
        with self._khoa:
            self._lan[ma] = {"id": ma, "study": study, "luc": time.time(), "thu_muc": thu_muc}
        threading.Thread(target=self._doi, args=(self._lan[ma], p), daemon=True).start()
        return ma

    def _doi(self, v: Dict[str, Any], p: "subprocess.Popen[bytes]") -> None:
        ma = p.wait()
        chu = self._doc(v)
        with self._khoa:
            v.update(chu=chu, het=time.time(), ma=ma)
        shutil.rmtree(v["thu_muc"], ignore_errors=True)
        self.xong(v["study"])

    @staticmethod
    def _doc(v: Dict[str, Any]) -> str:
        try:
            return (v["thu_muc"] / "loi.txt").read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    def xem(self, ma: str) -> Optional[Dict[str, Any]]:
        """Các bước đã qua (`buoc`), lời của công cụ (`loi`), và mã thoát khi đã xong."""
        with self._khoa:
            v = dict(self._lan.get(ma) or {})
        if not v:
            return None
        dong, buoc = (v["chu"] if "chu" in v else self._doc(v)).splitlines(), []
        for x in dong:
            if x.startswith(DAU_BAO):
                try:
                    buoc.append(json.loads(x[len(DAU_BAO):]))
                except ValueError:
                    pass  # dòng đang ghi dở: lần hỏi sau sẽ đủ
        loi = re.sub(r"\n{3,}", "\n\n", "\n".join(x for x in dong if not x.startswith(DAU_BAO))).strip()
        return {"id": v["id"], "study": v["study"], "giay": round(v.get("het", time.time()) - v["luc"]), "xong": "ma" in v, "ma": v.get("ma"), "het": v.get("het"),
                "buoc": buoc, "loi": loi[-6000:], "ly_do": ly_do_dung(loi) if v.get("ma") else ""}


def co_hop_go() -> bool:
    """Máy này hiện được hộp gõ chữ của hệ điều hành không. Không thì xác thực ở cửa sổ của nút."""
    return sys.platform == "darwin"


def mo_xac_thuc(goc: Path, study: str) -> None:
    """Đường dự phòng: mở cửa sổ của nút «Xac Thuc Thong Qua» cho đúng một đề tài. Cửa sổ do hệ điều hành mở nên không thừa hưởng môi trường
    của phiên Claude, và chỉ nhận lời gõ của người ngồi ở máy; mọi chốt của nút giữ nguyên. Chỉ trả về khi đã thấy cửa sổ chạy thật."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{1,120}", study):
        raise ValueError("Mã đề tài không hợp lệ.")
    nut = goc / (NUT + (".bat" if os.name == "nt" else ".command"))
    if not nut.is_file():
        raise ValueError(f"Không thấy nút «{NUT}» trong thư mục Claude AI.")
    if os.name == "nt":
        os.startfile(str(nut), arguments=f"--study {study}", cwd=str(goc))  # type: ignore[attr-defined,call-arg]  # noqa: S606
        return
    if sys.platform != "darwin":
        raise ValueError(f"Máy này không mở được cửa sổ xác thực từ bản đồ. Chạy tệp «{nut.name}».")
    # Finder không truyền được tham số cho tệp .command, nên mở qua một tệp tạm; tệp tự xoá ngay khi chạy
    thu_muc = Path(tempfile.mkdtemp(prefix=TAM))
    tam = thu_muc / f"{NUT}.command"
    tam.write_text(f"#!/bin/bash\nrm -rf {shlex.quote(str(thu_muc))}\nexec /bin/bash {shlex.quote(str(nut))} --study {shlex.quote(study)}\n",
                   encoding="utf-8", newline="\n")
    tam.chmod(0o700)
    mo_bang_may(tam)
    het = time.time() + CHO_CUA_SO
    while thu_muc.exists():  # việc đầu tiên cửa sổ làm là xoá thư mục tạm này
        if time.time() > het:
            raise ValueError(f"Đã gọi mở cửa sổ xác thực nhưng chưa thấy nó chạy. Bấm đúp nút «{NUT}» trong thư mục Claude AI để xác thực.")
        time.sleep(0.2)


# ── Trả lời câu hỏi đang chờ ─────────────────────────────────────────────────────────────────────────────────────────
def hoi_nguoi(chu: str, cho: int = CHO_BAM) -> bool:
    """Hộp xác nhận của hệ điều hành. True chỉ khi có người bấm nút đồng ý; bấm huỷ, hết giờ, máy không có hộp ⇒ False."""
    return HH.bam(chu, DONG_Y, KHONG, cho)


def ghi_tra_loi(goc: Path, study: str, tra_loi: Any, hoi: Optional[Callable[[str], bool]] = None) -> List[Dict[str, str]]:
    """Ghi câu trả lời của bác sĩ cho các câu đang chờ của MỘT đề tài (hoặc của hệ thống), sau khi có người bấm hộp xác nhận.

    `tra_loi`: danh sách {ma, loi, bam}; `bam` là bản gói mà trang đang hiện. Gói đổi trong lúc đọc ⇒ không ghi, đọc lại (NTD-12)."""
    tep = goc / "state" / QDC.TEN_SO
    try:
        cho = {m["ma"]: m for m in QDC.cua_de_tai(study or QDC.HE_THONG, tep)}
    except QDC.SoHong as e:
        raise ValueError(f"Sổ câu hỏi không đọc được ({e}). Chưa ghi gì.") from e
    if not isinstance(tra_loi, list) or not tra_loi:
        raise ValueError("Chưa có câu trả lời nào.")
    loi: Dict[str, str] = {}
    for x in tra_loi:
        ma, chu = (x.get("ma"), x.get("loi")) if isinstance(x, dict) else (None, None)
        if ma not in cho or ma in loi:
            raise ValueError("Có câu không còn chờ trả lời. Tải lại trang rồi trả lời lại.")
        if not isinstance(chu, str) or not 1 <= len(chu.strip()) <= TRAN_LOI:
            raise ValueError("Có câu trả lời đang trống hoặc quá dài.")
        if x.get("bam") != (QDC.bam_goi(cho[ma]["goi"], goc) or ""):
            raise ValueError("Gói căn cứ của câu này vừa đổi. Đọc lại rồi trả lời.")
        loi[ma] = chu.strip()
    hop = "\n\n".join(f"{i}. {cho[ma]['cau_hoi']}\nTrả lời: {chu}" for i, (ma, chu) in enumerate(loi.items(), 1))
    if len(hop) > TRAN_HOP:
        raise ValueError("Phần trả lời dài quá một hộp xác nhận. Trả lời từng câu một, hoặc viết gọn lại.")
    if not _MOT_HOP.acquire(blocking=False):
        raise ValueError("Đang có một hộp xác nhận chờ bấm trên màn hình máy này.")
    try:
        if not (hoi or hoi_nguoi)(f"Ghi lời này làm quyết định của bác sĩ?\n\n{hop}\n\nChỉ bấm «{DONG_Y}» nếu chính bác sĩ vừa trả lời trên bản đồ."):
            raise ValueError(f"Chưa ghi gì, vì hộp xác nhận chưa được bấm «{DONG_Y}».")
        muc = QDC.ghi_loi_bac_si(loi, NGUON, tep, goc)
    except QDC.SoHong as e:
        raise ValueError(f"Sổ câu hỏi không đọc được ({e}). Chưa ghi gì.") from e
    finally:
        _MOT_HOP.release()
    return [{k: str(m.get(k) or "") for k in ("ma", "cau_hoi", "goi", "lenh_ghi")} | {"loi": loi[m["ma"]]} for m in muc]


# ── Tự mở cùng máy ───────────────────────────────────────────────────────────────────────────────────────────────────
CONG_TAC = {True: ("Bật tự mở", "Cho bản đồ hệ nghiên cứu tự mở mỗi khi đăng nhập máy này?\n\nBản đồ chạy ở nền và chỉ máy này xem được. Địa chỉ không đổi nên thẻ đã "
                   "ghim trong Chrome lúc nào cũng mở được. Muốn tắt thì tắt ngay trên bản đồ."),
            False: ("Tắt tự mở", "Thôi cho bản đồ hệ nghiên cứu tự mở khi đăng nhập?\n\nBản đồ đang mở vẫn dùng được. Từ lần đăng nhập sau, muốn có bản đồ thì "
                    "bấm nút «Ban Do 3D Nghien Cuu» trong thư mục Claude AI.")}


def doi_tu_mo(bat: Any, chuan_bi: Callable[[bool], Callable[[], None]], hoi: Callable[[str, str, str, int], bool] = HH.bam) -> bool:
    """Công tắc «tự mở cùng máy». Thứ máy tự chạy khi đăng nhập là cài đặt của bác sĩ: chỉ đổi khi có người bấm hộp của máy, và không đổi từ bản đồ
    do một phiên Claude mở. `chuan_bi` chạy trước khi hỏi: máy chưa bật được thì nói luôn, không hỏi rồi mới từ chối."""
    if not isinstance(bat, bool):
        raise ValueError("Yêu cầu không hợp lệ.")
    if os.environ.get("CLAUDECODE"):
        raise ValueError("Bản đồ này do một phiên Claude mở nên không đổi được cách máy tự mở. Tắt đi rồi mở lại bằng nút «Ban Do 3D Nghien Cuu».")
    (nut, chu), lam = CONG_TAC[bat], chuan_bi(bat)
    if not _MOT_HOP.acquire(blocking=False):
        raise ValueError("Đang có một hộp xác nhận chờ bấm trên màn hình máy này.")
    try:
        if not hoi(chu, nut, "Không đổi", CHO_BAM):
            raise ValueError(f"Chưa đổi gì, vì hộp xác nhận chưa được bấm «{nut}».")
        lam()
    finally:
        _MOT_HOP.release()
    return bat


# ── Nhật ký yêu cầu ──────────────────────────────────────────────────────────────────────────────────────────────────
_KHOA_NHAT_KY = threading.Lock()


def ghi_yeu_cau(goc: Path, viec: str, ma: int, loi: str = "") -> None:
    """Mỗi lệnh bác sĩ bấm để lại một dòng: loại việc, mã trả lời, lý do nếu bị từ chối. Không tên đề tài, không nội dung. Trước 28/12/2026 không có dòng
    nào, nên khi bác sĩ báo «không thực hiện được lệnh» thì không biết cú bấm có tới máy chủ không."""
    tep = goc / "state" / TEN_NHAT_KY
    dong = json.dumps({"luc": datetime.now().astimezone().isoformat(timespec="seconds"), "viec": viec, "ma": ma, **({"loi": loi} if loi else {})}, ensure_ascii=False)
    try:
        with _KHOA_NHAT_KY:
            cu = tep.read_text(encoding="utf-8").splitlines()[-DONG_NHAT_KY + 1:] if tep.is_file() else []
            tep.parent.mkdir(parents=True, exist_ok=True)
            tep.write_text("\n".join([*cu, dong]) + "\n", encoding="utf-8", newline="\n")
    except OSError:
        pass  # nhật ký hỏng không được làm hỏng lệnh của bác sĩ


# ── Địa chỉ cố định ──────────────────────────────────────────────────────────────────────────────────────────────────
def o_dia_chi(cong: int, dau_hieu: str) -> str:
    """Cổng mạng này đang là gì: "trong" · "ban_do" (chính trang này, đang chạy sẵn) · "khac" (chương trình khác)."""
    k = http.client.HTTPConnection("127.0.0.1", cong, timeout=15)
    try:
        k.request("GET", "/")
        than = k.getresponse().read(4000).decode("utf-8", "replace")
        return "ban_do" if dau_hieu in than else "khac"
    except ConnectionRefusedError:
        return "trong"
    except (OSError, http.client.HTTPException):
        return "khac"
    finally:
        k.close()


def mo_may_chu(tao: Callable[[int], Any], cong: int, dau_hieu: str) -> Tuple[Optional[Any], str]:
    """(máy chủ, địa chỉ). Trang đang chạy sẵn ⇒ (None, địa chỉ cũ): chỉ việc mở lại. Cổng bị chương trình khác giữ ⇒ tự chọn cổng khác."""
    o = o_dia_chi(cong, dau_hieu) if cong else "trong"
    if o == "ban_do":
        return None, f"http://127.0.0.1:{cong}/"
    may = tao(0 if o == "khac" else cong)
    return may, f"http://127.0.0.1:{may.server_address[1]}/"
