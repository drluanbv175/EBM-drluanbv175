#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TỰ SỬA CHỮA — vá mọi lỗi MÁY MÓC của hệ cập nhật chứng cứ, không cần bác sĩ.

RANH GIỚI (đọc trước khi thêm bất cứ gì vào file này)
======================================================
Công cụ này CHỈ tự sửa những thứ có MỘT đáp án đúng xác định được bằng máy:
skill lệch bản, sản phẩm phái sinh thiếu, mốc chuẩn kho công cụ lệch, cấu hình
gọi nhầm interpreter, danh mục tra cứu cũ.

Nó TUYỆT ĐỐI KHÔNG tự sửa NỘI DUNG Y KHOA. Cụ thể, ba việc sau đây bị CẤM tự
động, vĩnh viễn:

  1. Đổi `decision` của một mục chứng cứ (apply / consider / notyet).
  2. Đổi `gradeLevel` hoặc bất kỳ phân hạng nào của nguồn.
  3. Quyết định bản nào đúng khi hai dashboard nói ngược nhau.

VÌ SAO CẤM — đây không phải sự thận trọng thừa:
73 mục đang khai "Áp dụng ngay" trên chứng cứ yếu thuộc HAI nhóm ngược nhau.
Nhóm QUY PHẠM (guideline chính thức, nhãn thuốc FDA) mang `gradeLevel:'na'` vì
nguồn KHÔNG dùng thang GRADE — hạ `decision` của một CHỐNG CHỈ ĐỊNH hay liều
theo CrCl xuống "cân nhắc" là LÀM GIẢM AN TOÀN. Nhóm YẾU THẬT thì ngược lại,
phải hạ. Máy không phân biệt được hai nhóm này một cách đáng tin, và đoán sai
theo hướng nào cũng gây hại cho người bệnh.

Nâng `gradeLevel` còn tệ hơn: đó là lỗi TỰ GÁN MỨC (R4 của `tham-dinh-dau-ra`).

Nên với nội dung y khoa, công cụ này chỉ CHUẨN BỊ (phân loại, gom bằng chứng,
dựng đề xuất) rồi DỪNG ở bác sĩ — đúng Cổng A/B mà chính bác sĩ đặt ra.

Dùng:
    python3 tools/tu_sua_chua.py            # xem trước, không ghi gì
    python3 tools/tu_sua_chua.py --ap-dung  # tự sửa phần máy móc
    python3 tools/tu_sua_chua.py --im-khi-on  # chỉ nói khi có việc (hook)

Mã thoát: 0 = không còn việc máy · 1 = còn việc máy chưa sửa · 2 = có việc CẦN BÁC SĨ.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
PY = sys.executable

# apply_vi.py PHẢI chạy bằng trình thông dịch CÓ PyYAML. Hook SessionStart gọi
# tu_sua_chua bằng python3 hệ thống (không có PyYAML), mà parser thủ công có thể
# lưu SAI bản gốc tiếng Anh — bản gốc sai thì --restore không cứu lại được. Nay
# apply_vi tự từ chối ghi khi thiếu PyYAML, nên đường dẫn venv này là để việc sửa
# CHẠY ĐƯỢC, không phải để tránh hỏng.
# VÁ 26/09/2026 (#38): dò venv qua ban_sao_tran.venv_python() — thử `bin/python` rồi
# `Scripts/python.exe`. Bản cũ chỉ biết bố cục POSIX nên trên Windows PY_YAML rơi về
# python hệ thống, apply_vi --im-khi-on trả 0 vì thiếu PyYAML ⇒ mục Việt hoá LẶNG LẼ
# không bao giờ chạy mà bảng tự sửa vẫn báo sạch. `_VENV` là None khi chưa dựng venv.
import importlib.util as _ilu_bst  # noqa: E402
_sp_bst = _ilu_bst.spec_from_file_location(
    "_bst_tu_sua_chua", Path(__file__).resolve().parent / "ban_sao_tran.py")
_bst = _ilu_bst.module_from_spec(_sp_bst)
_sp_bst.loader.exec_module(_bst)
_VENV = _bst.venv_python()
PY_YAML = str(_VENV) if _VENV is not None else PY


def _cong_cu_ghi_cowork() -> str:
    """Bản `dong_bo_skill.py` mà mục «Skill đang chạy lệch nguồn» được phép chạy.

    VÌ SAO KHÔNG DÙNG `tools/dong_bo_skill.py` TƯƠNG ĐỐI (16/09/2026): `chay()` chạy
    với `cwd=REPO`, mà REPO là cây chứa CHÍNH file này — trong một git worktree phụ
    thì đó là mã + nguồn CỦA worktree, trong khi nơi chạy Cowork dùng chung cho mọi
    phiên. Ca thật 16/09 17:09:12: phiên resume ở worktree HEAD `0ec62fc` (trước bản
    vá sao lưu 13/09) → mục này chạy `dong_bo_skill.py` CŨ của worktree → sao lưu
    NGAY TRONG nơi chạy ⇒ Claude chào ra 23 skill trùng `…-bak-20260916-170912`.
    Bản vá 08/09 chỉ đưa đường `dong_bo_skill_claude_codex.sync_cowork` về repo chính
    và quên đường này. Nay cả hai đường chạy CÙNG một bản: bản của repo chính.
    Không nạp được thì lùi về cách cũ — tự sửa chữa không được chết vì bước phụ;
    chốt BH105 canh để lối lùi đó không âm thầm thành mặc định."""
    thu_muc = str(Path(__file__).resolve().parent)
    try:
        if thu_muc not in sys.path:
            sys.path.insert(0, thu_muc)
        import dong_bo_skill as _dbs
        return str(_dbs.cong_cu_dong_bo_cowork())
    except Exception:  # noqa: BLE001
        return "tools/dong_bo_skill.py"


DONG_BO_COWORK = _cong_cu_ghi_cowork()


def _cong_cu_cay_chinh(ten: str) -> str:
    """Đường dẫn công cụ `tools/<ten>` của CÂY CHÍNH (không phải worktree phiên đang đứng).

    29/11/2026: phiên mới của app có thể mở trong worktree (`~/claude-worktrees`), và hook gọi tu_sua_chua TỪ đó.
    `sync_memory.py` suy gốc từ vị trí tệp của chính nó ⇒ chạy bản của worktree là đồng bộ nhầm thư mục
    (`<worktree>/memory-sync` không phải mirror thật trên OneDrive). Cùng họ lỗi với `_cong_cu_ghi_cowork`.
    Không dò được cây chính hoặc cây chính chưa có tệp ⇒ lùi về đường dẫn tương đối như cũ."""
    try:
        import importlib.util as _ilu
        sp = _ilu.spec_from_file_location("_tsc_dbcc", Path(__file__).resolve().parent / "dong_bo_skill_claude_codex.py")
        mod = _ilu.module_from_spec(sp)
        sys.modules["_tsc_dbcc"] = mod
        sp.loader.exec_module(mod)
        duong = Path(mod._resolve_repo_root(Path(__file__).resolve().parent)) / "tools" / ten
        return str(duong) if duong.is_file() else f"tools/{ten}"
    except (OSError, subprocess.SubprocessError, ValueError, ImportError):
        return f"tools/{ten}"


SYNC_MEMORY = _cong_cu_cay_chinh("sync_memory.py")


def _cong_cu_y_khoa(ten: str) -> str | None:
    """Đường dẫn `medical-ebm-automation/tools/<ten>` của CÂY CHÍNH; không có (Cloud, máy chưa có repo y khoa, worktree phiên
    không chứa repo y khoa mà cây chính cũng không dò được) ⇒ None — mục dùng nó bị BỎ khỏi danh sách, không thành lỗi «còn việc»
    mỗi phiên (BH08: «không áp dụng ở đây» không phải «có vấn đề»)."""
    try:
        cay = Path(_cong_cu_cay_chinh("sync_memory.py"))
        goc = cay.parents[1] if cay.is_absolute() else REPO
        for g in (goc, REPO):
            duong = Path(g) / "medical-ebm-automation" / "tools" / ten
            if duong.is_file():
                return str(duong)
    except (OSError, IndexError):
        pass
    return None


RW_Y_KHOA = _cong_cu_y_khoa("tai_retraction_watch.py")


def chay(lenh: list[str], nhan: str) -> tuple[int, str]:
    try:
        r = subprocess.run(lenh, cwd=REPO, capture_output=True, text=True, timeout=900, encoding="utf-8", errors="replace")
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.SubprocessError) as e:
        return 99, f"{nhan}: không chạy được ({e})"


# ---------------------------------------------------------------------------
# Các việc MÁY MÓC — mỗi việc: (nhãn, lệnh kiểm, lệnh sửa hoặc None)
# ---------------------------------------------------------------------------
# CLOUD=True: an toàn (không crash khi thiếu medical-ebm-automation/EBM-Dashboards) VÀ có ý
# nghĩa cho một container dựng mới mỗi phiên (khác Mac/Windows là máy SỐNG LÂU DÀI mà công
# cụ vốn được viết cho). Khai TƯỜNG MINH theo từng mục — không suy đoán (BH28) — vì im lặng
# chạy cả 9 mục sẽ in ra ồn ào 2 dòng "cần bác sĩ, không tự sửa được" cho những thứ cloud
# KHÔNG THỂ sửa (baseline machine-riêng `moc_chuan_plugin.json`, `.env` của một repo vắng mặt)
# — đúng lỗi BH08 cấm: biến "không áp dụng ở đây" thành "có vấn đề". 02/09/2026 (BH90):
#   ①②⑨ CLOUD=True — skill/lệnh Việt hoá tồn tại y hệt trên cloud qua sync/skills + plugin
#       cache; ⑨ (apply_vi) đặc biệt QUAN TRỌNG trên cloud vì mỗi phiên cài plugin MỚI (qua
#       cai_plugin_phien_cloud.py) và mô tả gốc luôn tiếng Anh cho tới khi việt hoá chạy.
#   ③④⑥⑦⑧ CLOUD=False — cần medical-ebm-automation/EBM-Dashboards vắng mặt trên bản trần,
#       hoặc cần khái niệm "máy sống lâu dài có baseline riêng" (moc_chuan_plugin.json,
#       enabledPlugins) mà cloud không có — cloud đã có công cụ cloud-native riêng
#       (cai_plugin_phien_cloud.py) thay cho ⑥.
#   ⑤ CLOUD=False vì trùng việc: hook cloud đã tự gọi kiem_cau_hinh_nguoi_dung.py riêng
#       (--tao-neu-thieu) TRƯỚC bước này; gọi lại ở đây chỉ tốn thời gian, không sai nhưng dư.
VIEC_MAY = [
    # Thêm 29/11/2026 — bác sĩ hỏi «Có tự động tải repo…chưa» rồi chốt «Tiếp tục làm 2 vấn đề còn lại». PHẢI đứng ĐẦU:
    # mọi việc sau chạy script từ cây chính — kéo trước thì chúng chạy mã mới (cây lạc hậu ⇒ lượt tuần 29/09 chạy mã
    # chưa có bản vá đã gộp). Chỉ tua nhanh, chỉ nhánh chính, không thao tác dở, không lệch, an toàn OneDrive không 🔴;
    # mọi điều kiện ở docstring tu_keo_repo.py. Cloud=False: container clone mới mỗi phiên.
    ("Cây chính hai repo lạc hậu GitHub (tự kéo tua nhanh)",
     [PY, "tools/tu_keo_repo.py", "--im-khi-on"],
     [PY, "tools/tu_keo_repo.py", "--ap-dung", "--im-khi-on"], False),
    # Thêm 26/12/2026 — bác sĩ: «Giải quyết cho trọn vẹn và tự động cho tôi». Đứng ở Mac không trả lời được máy Windows đã đồng bộ chưa. Mỗi máy
    # tự đo và ghi state/may/<Mac|Windows>.json; lượt nền chờ 120 giây cho các việc dưới đây tự sửa xong rồi mới đo. Cloud=False: container mới.
    ("Máy này chưa ghi trạng thái đồng bộ cho máy kia đọc (ghi ở nền)",
     [PY, "tools/trang_thai_may.py", "--kiem"],
     [PY, "tools/trang_thai_may.py", "--phong-nen"], False),
    # Thêm 27/08/2026 — PHẢI đứng TRƯỚC dong_bo_skill: sự cố BH77 tái phát lần 2
    # (OneDrive đồng bộ lại bản «Claude Science» cũ từ máy kia đè lên 2 skill đã
    # Việt hoá) cho thấy nếu đồng bộ chạy TRƯỚC khi nguồn được khôi phục, chính
    # hook này sẽ đẩy bản hỏng sang Cowork runtime — đúng chuyện đã xảy ra sáng
    # 27/08. Khôi phục nguồn sạch từ git HEAD trước, rồi mới đồng bộ.
    ("Skill mất khối EBM-VN-GUARD (ghi đè lạ — BH77)",
     [PY, "tools/phuc_hoi_skill_guard.py", "--im-khi-on"],
     [PY, "tools/phuc_hoi_skill_guard.py", "--ap-dung"], True),
    ("Skill đang chạy lệch nguồn",
     [PY, DONG_BO_COWORK, "--im-khi-on"],
     [PY, DONG_BO_COWORK, "--ap-dung"], True),
    # Thêm 01/09/2026 — ca thật: bác sĩ bị hook pre-commit CHẶN commit khoá công
    # Ed25519 vì ESD02 đỏ (bản EBM-Dashboards/tools/surveillance_scan.py lệch hash
    # với 2 bản sync/skills). Bộ ba này trước đó được giữ khớp BẰNG TAY — tức với
    # dây chuyền hằng ngày cơ chế đó không tồn tại (BH41). Chốt phát hiện (ESD02)
    # đã có; đây là mảnh tự-vá, theo luật nội-dung 21/08: nguồn bao trùm mới chép,
    # bản đích có dòng riêng thì giữ lại chờ bác sĩ.
    # MỞ RỘNG 17/11/2026 (BH179) — từ riêng surveillance_scan sang MỌI tool của nguồn chuẩn:
    # PR #402 vá check_topic_relevance.py ở nguồn, gộp xong, nhưng dây chuyền máy thật nạp bản
    # EBM-Dashboards/tools/ còn cũ ⇒ cổng kiểm lạc chủ đề trơ. BH11 đỏ mà không có đường tự vá.
    ("Công cụ dây chuyền: bản chạy tụt hậu nguồn chuẩn (BH11 phát hiện · ESD02 chặn commit)",
     [PY, "tools/dong_bo_scanner_giam_sat.py", "--im-khi-on"],
     [PY, "tools/dong_bo_scanner_giam_sat.py", "--ap-dung"], False),
    # Thêm 18/10/2026 — cầu nạp sổ cái hub (EBM_MASTER/tools/ingest_dashboard.py) nay có nguồn chuẩn
    # trong git (sync/ebm-master-tools/); không ai chạy bước chép thì PR đã gộp không có hiệu lực (BH41).
    # Chỉ tua nhanh từ phiên bản đã biết + chỉ từ master sạch; bản chạy có sửa riêng ⇒ giữ lại chờ bác sĩ.
    # Thêm 14/11/2026 — bác sĩ chọn «Một chiều + tự động»: kho chứng cứ ở lại OneDrive, Cloud đọc gương tóm tắt qua git.
    # Hook đã sinh lại gương mỗi phiên nhưng không gì commit/đẩy ⇒ đo 14/11: 7 tệp đo sống chờ trên Mac 9 ngày (BH41).
    # Chỉ danh sách trắng đo sống, chỉ từ master tua nhanh được, an toàn không 🔴; tệp/commit khác để nguyên.
    # 16/12/2026: đẩy ở NỀN — sinh gương mất 73,8 giây > hạn 60 giây của hook ⇒ từ 29/11 hook bị cắt trước khi commit, 15 ngày
    # không lượt nào đẩy được (gốc trong docstring tools/day_do_song_cloud.py). Kiểm lại ngay sau khi phóng vẫn báo «còn việc»
    # tới khi lượt nền xong — đúng như các mục «(làm mới ở nền)» bên dưới.
    ("Dữ liệu đo sống (gương Cloud, sổ nguồn, cảnh báo) chưa lên GitHub (đẩy ở nền)",
     [PY, "tools/day_do_song_cloud.py", "--im-khi-on"],
     [PY, "tools/day_do_song_cloud.py", "--phong-nen", "--im-khi-on"], False),
    # Thêm 21/12/2026 — bác sĩ: «Tác vụ PR rất chậm» rồi «Giải quyết công cụ huỷ hẳn lượt CI phí». GitHub Free chỉ 20 job
    # đồng thời CHUNG hai repo; lượt cũ bị `cancel-in-progress` huỷ vẫn chờ máy cho job tổng hợp `if: always()` ⇒ nhóm
    # concurrency giữ lượt MỚI ở «pending» hàng giờ. Chỉ huỷ hẳn lượt của PR đã đóng/gộp hoặc đầu PR đã bị thay; KHÔNG đụng
    # lượt đầu hiện hành, nhánh nền, lịch, chạy tay (luật ở docstring don_luot_ci_phi.py). Cần mạng ⇒ kiểm không mạng (đọc
    # kết quả lượt nền) + phóng nền như mục đẩy đo sống. Cloud=False: container không giữ khoá/kết quả giữa các phiên.
    # 22/12/2026 — bác sĩ: «PR vẫn đỏ lại»: cùng lượt nền này chạy lại lượt đỏ CHỈ vì GitHub không cấp máy (18/52 job macOS).
    ("Lượt CI phí (PR đã đóng/gộp · đầu PR đã bị thay) hoặc đỏ vì thiếu máy chưa xử ≥ 20 phút — làm ở nền, kết quả state/don-luot-ci-phi.json",
     [PY, "tools/don_luot_ci_phi.py", "--kiem-nhanh", "--im-khi-on"],
     [PY, "tools/don_luot_ci_phi.py", "--phong-nen", "--im-khi-on"], False),
    ("Công cụ sổ cái hub (EBM_MASTER/tools) tụt hậu nguồn git",
     [PY, "tools/dong_bo_cong_cu_hub.py", "--im-khi-on"],
     [PY, "tools/dong_bo_cong_cu_hub.py", "--ap-dung"], False),
    # Thêm 29/09/2026 — đo thật: 13/14 bản chạy SKILL.md của tác vụ lịch tụt hậu nguồn git suốt 6 tuần (luật CLAUDE.md
    # §9 «chép nguồn git → bản chạy» có mà không ai chạy — BH41), tác vụ mới `kiem-rut-bai-kho-thang` chưa từng được tạo.
    # Chỉ tự chép khi bản chạy trùng khít MỘT phiên bản cũ của nguồn; có sửa riêng / chưa tạo ⇒ việc của bác sĩ.
    ("Tác vụ lịch đang chạy bản SKILL cũ (tụt hậu nguồn git)",
     [PY, "tools/dong_bo_tac_vu_lich.py", "--im-khi-on"],
     [PY, "tools/dong_bo_tac_vu_lich.py", "--ap-dung"], False),
    # 14/11/2026 (đính chính PR #339): thêm «SKILL mới chờ áp quyền» — dong_bo_tac_vu_lich giữ bản chạy cũ khi lệnh của SKILL
    # mới chưa được phép trên máy (chép vào thì lượt lịch kế tiếp bị cắt ngay lệnh mới, mất phần bản cũ vẫn chạy được).
    ("Tác vụ lịch chưa tạo trong app / bản chạy có sửa riêng / SKILL mới chờ bác sĩ áp quyền",
     [PY, "tools/dong_bo_tac_vu_lich.py", "--can-bac-si", "--im-khi-on"],
     None, False),                # tạo/xoá tác vụ trong app là việc của bác sĩ
    # Thêm 25/10/2026 — ca thật: repo đổi skill 24/10 sau lần đóng ZIP 23/10; hòm việc báo «bác sĩ tải ZIP lên», bác sĩ tải lại
    # ZIP 23/10 nhiều lần mà cảnh báo không hết vì chưa ai đóng lại ZIP (BH41). Đóng gói chỉ ghi CLAUDE_AI_SKILLS/ (ngoài git);
    # tải lên tài khoản claude.ai vẫn là việc của bác sĩ. Cloud=False: container không có gương bộ skill tài khoản.
    # Thêm 26/12/2026 — bác sĩ: «Xây dựng tự động cập nhật skill theo các chuẩn…». PHẢI đứng TRƯỚC mục đóng ZIP. Sổ quy chuẩn hoặc
    # hợp đồng cổng của repo y khoa đổi ⇒ sinh lại khối trong skill ở worktree riêng, mở PR (không tự gộp). Câu chữ trích bản cũ
    # là việc đọc rồi sửa ⇒ hòm việc nêu (giac_quan_skill_theo_chuan). Cloud=False: container thiếu gh/đăng nhập và repo y khoa.
    ("Skill lệch sổ quy chuẩn hoặc hợp đồng cổng (mở PR ở nền)",
     [PY, "tools/cap_nhat_skill_theo_chuan.py", "--chi-may", "--im-khi-on"],
     [PY, "tools/cap_nhat_skill_theo_chuan.py", "--phong-nen", "--im-khi-on"], False),
    # 26/12/2026 — bác sĩ: «phải hoàn thiện những vấn đề tự động vào hệ thống»: tự gộp PR của chính công cụ trên khi đủ điều kiện, và
    # dò chuẩn mới mỗi tuần (sổ quy chuẩn chỉ rà lại sau 365 ngày). Cả hai chạy nền.
    ("PR cập nhật skill theo chuẩn chờ gộp (gộp ở nền khi CI xanh)",
     [PY, "tools/cap_nhat_skill_theo_chuan.py", "--co-pr-cho"],
     [PY, "tools/cap_nhat_skill_theo_chuan.py", "--gop", "--phong-nen"], False),
    ("Chưa dò phiên bản mới của chuẩn báo cáo trong 7 ngày (dò ở nền)",
     [PY, "tools/do_chuan_moi.py", "--kiem-han"],
     [PY, "tools/do_chuan_moi.py", "--phong-nen"], False),
    # Thêm 26/12/2026 — bác sĩ: «Giải quyết cho trọn vẹn và tự động cho tôi». Chín agent mới hơn ở repo y khoa nằm chờ vì chiều về gốc phải
    # làm tay (BH41). Mở PR gương ở bên cũ hơn, gộp khi CI xanh và nội dung còn trùng byte repo nguồn; làm ở nền, kết quả ở
    # state/guong-agent-tu-dong.json. Cloud=False: container thiếu gh và repo kia.
    ("Agent hai repo lệch nhau hoặc PR gương chờ gộp (mở và gộp ở nền)",
     [PY, "tools/guong_agent_tu_dong.py", "--kiem"],
     [PY, "tools/guong_agent_tu_dong.py", "--phong-nen"], False),
    # 26/12/2026: dựng luôn thư mục cho SavePlugin ⇒ phiên có người chỉ còn gọi SavePlugin, bác sĩ bấm đồng ý (chốt của ứng dụng).
    ("ZIP skill tài khoản cũ hơn repo — đóng lại và dựng sẵn thư mục lưu lên tài khoản",
     [PY, "tools/dong_goi_skill_tai_khoan.py", "--im-khi-on"],
     [PY, "tools/dong_goi_skill_tai_khoan.py", "--thu-muc-luu"], False),
    ("Cờ TẮT của plugin trùng bị app xoá",
     [PY, "tools/kiem_co_tat_plugin_trung.py", "--im-khi-on"],
     [PY, "tools/kiem_co_tat_plugin_trung.py", "--ap-dung"], False),
    # 22/08/2026 — cùng sự cố «app ghi đè settings.json» với dòng trên, nhưng khoá
    # KHÁC: đợt ghi đè xoá cả bản vá ngân sách danh sách skill, mà trước công cụ
    # này không gì khôi phục nó. Mất khoá đó là skill vẫn đủ trên đĩa nhưng model
    # không được cho biết chúng tồn tại — đúng triệu chứng «gọi skill không được».
    ("Khoá cấu hình người dùng bị app xoá",
     [PY, "tools/kiem_cau_hinh_nguoi_dung.py", "--im-khi-on"],
     [PY, "tools/kiem_cau_hinh_nguoi_dung.py", "--ap-dung"], False),
    # 29/11/2026 — bác sĩ: «…không bị quên giữa các phiên». MEMORY.md nạp vào MỌI lượt và Claude Code chỉ đọc ~200 dòng
    # đầu; mục dự án ĐÃ ĐÓNG ≥ 14 ngày dời NGUYÊN VĂN sang chỉ mục lưu trữ (không mất gì, tệp chủ đề còn nguyên, có sao
    # lưu). Luật phân loại tất định ở docstring chi_muc_bo_nho.py; mục mang lời dặn «đừng/cấm/giữ» không bao giờ bị dời.
    # Cloud=False: container không có bộ nhớ của máy.
    # Thêm 29/11/2026 (cùng lời bác sĩ ở mục đầu) — PHẢI đứng TRƯỚC mục nén chỉ mục: kéo dòng chỉ mục máy kia về TRƯỚC
    # rồi mới nén. sync_memory chạy tay mỗi máy từ 08/2026 ⇒ đổi máy là quên. Chỉ mục gộp theo mục, ba phía (bản gốc riêng
    # máy ở ~/.claude/ebm-sync-memory-base, ngoài OneDrive) — không còn «mới hơn đè cả tệp» làm mất dòng máy kia (01/10).
    ("Bộ nhớ máy này ↔ OneDrive (máy kia) chưa đồng bộ",
     [PY, SYNC_MEMORY, "--dry-run", "--im-khi-on"],
     [PY, SYNC_MEMORY, "--im-khi-on"], False),
    ("Chỉ mục bộ nhớ còn mục đã đóng (MEMORY.md phình)",
     [PY, "tools/chi_muc_bo_nho.py", "--kiem-nen", "--im-khi-on"],
     [PY, "tools/chi_muc_bo_nho.py", "--nen", "--ap-dung"], False),
    ("Kho plugin/skill thiếu so với mốc",
     [PY, "tools/kiem_plugin_day_du.py", "--im-khi-on"],
     None, False),                # cài lại plugin cần mạng + quyết định của bác sĩ
    # Thêm 24/09/2026 (audit/15): container Cloud mới không có nền Retraction Watch (gitignore)
    # và proxy Cloud chặn NCBI/Europe PMC ⇒ cả 3 tầng kiểm rút bài cùng câm. Tải qua gương GitLab
    # chính thức của Crossref (~7 giây). Trên máy thật công cụ là no-op (mã 0).
    ("Phiên Cloud thiếu nền Retraction Watch (kiểm rút bài câm)",
     [PY, "tools/nap_nen_rut_bai_cloud.py", "--im-khi-on"],
     [PY, "tools/nap_nen_rut_bai_cloud.py", "--ap-dung"], True),
    # Thêm 24/09/2026 (audit/15 §7quater): Python 3.11 của container Cloud không chạy được engine
    # (thiếu sqlalchemy/dotenv/pypdf/wiley-tdm; lock cần ≥3.12) ⇒ phiên Cloud mới không chạy được
    # MỘT connector nào. Dựng `~/.ebm-venv` ở NỀN bằng python3.12. Trên máy thật: no-op (mã 0).
    ("Phiên Cloud thiếu venv engine (connector nguồn chứng cứ không chạy)",
     [PY, "tools/dung_venv_engine_cloud.py", "--im-khi-on"],
     [PY, "tools/dung_venv_engine_cloud.py", "--ap-dung"], True),
    # Thêm 26/09/2026: container Cloud dựng mới mỗi phiên ⇒ bước «kích hoạt hook 1 lần/máy» (CLAUDE.md §2)
    # không bao giờ còn; đo thật cả hai repo core.hooksPath=None ⇒ commit trên Cloud bỏ qua cổng pre-commit.
    # 16/12/2026: repo y khoa nằm ở core.hooksPath=/dev/null (TẮT mọi hook) nhiều tuần mà nhãn chỉ nói «chưa bật»
    # ⇒ nhãn nêu cả trường hợp TẮT + mất bit thực thi, trỏ lệnh in chi tiết (lệnh bật/lùi từng repo).
    ("Git hook chưa bật / đang TẮT (core.hooksPath ≠ .githooks, kể cả /dev/null) hoặc hook mất bit thực thi — chi tiết: python3 tools/bat_git_hook.py",
     [PY, "tools/bat_git_hook.py", "--im-khi-on"],
     [PY, "tools/bat_git_hook.py", "--ap-dung"], True),
    # (Mục «Mirror Codex agent lệch nguồn» thêm 17/10/2026 đã GỠ 19/11/2026 cùng bản sao Codex — bác sĩ không còn dùng Codex.)
    ("Nguồn chứng cứ có thật không",
     [PY, "tools/kiem_nguon_that.py", "--nhanh", "--im-khi-on"],
     None, False),                # cấu hình secrets — không tự điền
    # Thêm 23/08/2026. Bản cập nhật plugin tạo thư mục PHIÊN BẢN MỚI với file gốc
    # tiếng Anh; bản đã Việt hoá nằm lại thư mục cũ thành mồ côi. apply_vi.py là
    # thứ DUY NHẤT ghi tiếng Việt vào file plugin, mà trước hôm nay KHÔNG chỗ nào
    # chạy lại nó — nên mỗi lần cập nhật là một lần mất tiếng Việt, im lặng, và chỉ
    # lộ ra khi bác sĩ tình cờ gõ `/` rồi thấy mô tả tiếng Anh. Đo ngày 23/08:
    # claude-code-harness 5.9.0→5.11.0 và humanizer 2.11.1→2.11.2 làm 85 mục trở
    # lại tiếng Anh. Lớp phủ vi_descriptions.json chỉ cứu DANH-MUC/TRA-CUU, KHÔNG
    # cứu menu gõ `/` — menu đọc thẳng file plugin.
    # Thêm 02/09/2026. `~/.claude/skills/` tích các bản SAO tiếng Anh của skill plugin
    # («bóng»): mỗi skill hiện HAI lần khi gõ `/`, bản tiếng Anh không có tiền tố nên
    # thường thắng. Mac đã dọn 26/08 (1720 → 1092 mục gọi được); bản chụp Windows
    # 28/08 vẫn còn 706 mục user-skills, 666 tiếng Anh. CỐ Ý chỉ BÁO, không tự dọn:
    # chuyển hàng trăm thư mục là việc khó lùi, và lần dọn tay 26/08 đã cuốn nhầm 15
    # skill riêng của bác sĩ — công cụ nay có rào, nhưng quyết định vẫn thuộc bác sĩ.
    ("Bóng tiếng Anh trong ~/.claude/skills",
     [PY, "tools/don_bong_tieng_anh.py", "--im-khi-on"],
     None, False),
    ("Việt hoá plugin bị bản cập nhật trả về tiếng Anh",
     [PY_YAML, "tools/vietnamize/apply_vi.py", "--tu-quet", "--im-khi-on"],
     [PY_YAML, "tools/vietnamize/apply_vi.py", "--tu-quet"], True),
    # Thêm 01/12/2026 — bác sĩ: «Hãy hoàn thiện vấn đề kết nối Obsidian…». Bản sao Obsidian là gương MỘT CHIỀU, chỉ ĐỌC,
    # sinh từ dashboard ĐÃ QUA cổng liêm chính (tools/xuat_obsidian.py). `--kiem` nhanh (chỉ so băm, KHÔNG chạy cổng):
    # mã 0 khi vault chưa bật (chưa `--khoi-tao`) hoặc còn mới ⇒ máy không dùng Obsidian không bị nhắc. Lệnh sửa chỉ PHÓNG lượt
    # làm mới ở NỀN (lần đầu ~4 phút vì chạy cổng cho ~250 dashboard — hook SessionStart chỉ có 60 giây); lượt nền có khoá
    # ngoài OneDrive (~/.claude/ebm-khoa/) và nhường CPU. Cloud=False: container không có vault của bác sĩ.
    ("Bản sao Obsidian lệch so với dashboard đã qua cổng (làm mới ở nền)",
     [PY, "tools/xuat_obsidian.py", "--kiem", "--im"],
     [PY, "tools/xuat_obsidian.py", "--phong-nen", "--im"], False),
    # ĐỐI CHIẾU BA NƠI (02/12/2026): ảnh chụp «nguồn Áp dụng ↔ EndNote ↔ Obsidian ↔ đề tài» làm mới ở nền. CHỈ ĐỌC (EndNote qua sdb.eni
    # chế độ ro; không AppleScript, không ghi thư viện/vault) nên chạy được ở lượt không người trông; `--kiem` mã 0 khi chưa bật EndNote.
    # Việc GHI (nạp bản ghi thiếu, gắn thẻ) vẫn do phiên có người — giác quan `giac_quan_doi_chieu_ba_noi` chỉ xếp 🛎.
    ("Ảnh chụp đối chiếu ba nơi (nguồn Áp dụng ↔ EndNote ↔ Obsidian) cũ hoặc lệch dữ liệu (làm mới ở nền)",
     [PY, "tools/doi_chieu_ba_noi.py", "--kiem"],
     [PY, "tools/doi_chieu_ba_noi.py", "--phong-nen"], False),
    # ỨNG VIÊN CHỨNG CỨ CHO KHOẢNG TRỐNG (05/12/2026, bác sĩ: «…tìm các chứng cứ giúp giải quyết các vấn đề…»): trang «Khoảng trống
    # và đề xuất nghiên cứu» trên vault đọc `state/khoang-trong-ung-vien.json`. `--kiem` < 1 giây, KHÔNG mạng (chỉ đọc ngày của tệp):
    # mã 1 khi chưa tìm hoặc quá 30 ngày. Lệnh sửa chỉ PHÓNG `--ghi` ở nền (~20 nguồn × ~6 lời gọi PubMed miễn phí, nghỉ 0,4 giây/lời
    # gọi, khoá ngoài OneDrive); ứng viên là CANDIDATE — không đụng dashboard/quyết định. Cloud=False: container không có vault.
    ("Ứng viên chứng cứ cho khoảng trống chưa tìm hoặc quá 30 ngày (tìm lại ở nền)",
     [PY, "tools/tim_chung_cu_khoang_trong.py", "--kiem"],
     [PY, "tools/tim_chung_cu_khoang_trong.py", "--phong-nen"], False),
    # HÀNG CHỜ BẢN NỐI TIẾP (22/12/2026): chỉ tác vụ tháng ghi tệp này nên sau loạt bản nối tiếp 17–18/12 nó vẫn ghi 1 phiếu trong khi
    # thật là 25. `--kiem` < 1 giây (đọc hai tệp state/), mã 1 khi lạc hậu so với sổ vòng; lệnh sửa phóng `--ghi` ở nền (~26 giây,
    # không mạng, không agent, không token). Trần bác sĩ đã đặt không lan sang phiếu mới. Cloud=False: không có kho.
    ("Hàng chờ bản nối tiếp đã cũ so với sổ vòng (lập lại ở nền)",
     [PY, "tools/lam_moi_hang_cho_noi_tiep.py", "--kiem"],
     [PY, "tools/lam_moi_hang_cho_noi_tiep.py", "--phong-nen"], False),
    # CHẤM TRA ĐIỂM KHÁM (23/12/2026): CI không có sổ nên bộ câu mẫu ở đó luôn bị bỏ qua. `--kiem` < 1 giây (băm sổ và mã), mã 1 khi sổ hay mã đổi, mã 0 khi máy
    # không có sổ (hòm việc nói ⚪); lệnh sửa phóng lượt chấm ~1 phút ở nền, chỉ đọc sổ, không mạng, không token. Tụt mốc ⇒ giác quan hòm việc báo.
    ("Bộ câu mẫu tra điểm khám chưa chấm lại sau khi sổ hoặc mã đổi (chấm ở nền)",
     [PY, "tools/cham_tra_diem_kham.py", "--kiem"],
     [PY, "tools/cham_tra_diem_kham.py", "--phong-nen"], False),
    # CẢNH BÁO THUỐC ↔ KHUYẾN CÁO (23/12/2026): cảnh báo mới hoặc dashboard đổi thì bảng đặt cạnh cũ đi. `--kiem` chỉ băm (mã 0 khi máy không có kho cảnh
    # báo); lệnh sửa đo lại dưới 30 giây ở nền, chỉ đọc kho và dashboard, ghi một ảnh chụp trong state/. Không mạng, không token.
    ("Bảng cảnh báo thuốc ↔ khuyến cáo cũ hơn kho cảnh báo hoặc dashboard (đo lại ở nền)",
     [PY, "tools/canh_bao_thuoc_khuyen_cao.py", "--kiem"],
     [PY, "tools/canh_bao_thuoc_khuyen_cao.py", "--phong-nen"], False),
    # CÙNG NGHIÊN CỨU, NHIỀU BẢNG + BẢN HƯỚNG DẪN MỚI (BH204, 23/12/2026): `--kiem` chỉ băm tên, cỡ, giờ sửa của các bảng (mã 0 khi máy không có kho); lệnh
    # sửa đo lại ở nền, hỏi PubMed (miễn phí, hai luồng, ~1 phút) mỗi 7 ngày xem 89 họ hướng dẫn có bản mới không. Chỉ báo, không sửa bảng, không token.
    ("Bảng chứng cứ chưa so lại với nhau, hoặc tới kỳ hỏi PubMed về bản hướng dẫn mới (đo ở nền)",
     [PY, "tools/kiem_nhat_quan_lien_bang.py", "--kiem"],
     [PY, "tools/kiem_nhat_quan_lien_bang.py", "--phong-nen"], False),
    # DANH MỤC BẢO HIỂM Y TẾ + HƯỚNG DẪN BỘ Y TẾ (BH202, 23/12/2026): `--kiem` chỉ đọc ngày trong ảnh chụp (mã 0 khi máy không có thư mục state); quá 7 ngày thì
    # lệnh sửa hỏi cổng văn bản Chính phủ và kcb.vn ở nền (~10 giây) xem có thông tư hay quyết định mới không. Chỉ báo, không sửa danh mục, không token.
    ("Tới kỳ hỏi có thông tư mới về thuốc bảo hiểm y tế, hướng dẫn điều trị mới của Bộ Y tế không (dò ở nền)",
     [PY, "tools/tra_bhyt_byt.py", "--kiem"],
     [PY, "tools/tra_bhyt_byt.py", "--phong-nen"], False),
    # Ô AN TOÀN THEO NHÃN THUỐC (BH203, 23/12/2026): `--kiem` chỉ đọc ngày trong ảnh chụp (mã 0 khi máy không có thư mục state); quá 7 ngày thì lệnh sửa hỏi
    # openFDA ở nền ngày hiệu lực của từng nhãn (miễn phí, bốn luồng, vài phút), nhãn đổi mới tải về đối chiếu câu. Chỉ báo, không sửa câu, không token.
    ("Tới kỳ hỏi nhãn thuốc FDA có bản mới không, câu an toàn còn đúng không (hỏi ở nền)",
     [PY, "tools/o_an_toan_thuoc.py", "--kiem"],
     [PY, "tools/o_an_toan_thuoc.py", "--phong-nen"], False),
    # BẢN ĐỒ CHUYÊN KHOA ENDNOTE (05/12/2026): ảnh chụp chỉ-đọc cây bộ nhóm (chuyên khoa) → nhóm (vấn đề) → bản ghi cho trang
    # «Bản đồ chuyên khoa EndNote» của vault. `--kiem` (< 1 giây, không mở EndNote) mã 1 khi chưa có / thư viện đổi / quá 7 ngày;
    # lệnh sửa chỉ PHÓNG `--ghi` ở nền (đọc BẢN SAO thư viện, không ghi EndNote; khoá ngoài OneDrive). Cloud=False: không có EndNote.
    # BẢN DỰ PHÒNG THƯ VIỆN ENDNOTE (24/12/2026, BH206): thư viện đang dùng nằm ngoài OneDrive, OneDrive giữ bản chép một chiều.
    # `--kiem` (< 1 giây) mã 1 khi thư viện đã đổi và lần dự phòng trước quá 12 giờ; lệnh sửa chỉ PHÓNG lượt chép ở nền.
    ("Bản dự phòng thư viện EndNote tới kỳ (chép phần đổi sang OneDrive ở nền)",
     [PY, "tools/endnote_vi_tri.py", "--kiem"],
     [PY, "tools/endnote_vi_tri.py", "--phong-nen"], False),
    ("Ảnh chụp cây chuyên khoa EndNote chưa có, cũ hoặc thư viện đã đổi (chụp lại ở nền)",
     [PY, "tools/cay_chuyen_khoa_endnote.py", "--kiem"],
     [PY, "tools/cay_chuyen_khoa_endnote.py", "--phong-nen"], False),
]
if RW_Y_KHOA:
    # NỀN RETRACTION WATCH (05/12/2026): bản tải 07/11 quá hạn 30 ngày vào 07/12 mà tác vụ tháng 04/12 chỉ tải khi «> 30 ngày»
    # ⇒ ~4 tuần canh rút bài (EndNote · dashboard · Obsidian) chạy trên nền quá hạn. `--kiem` (< 1 giây, không mạng) nay mã 1 cả khi
    # còn ≤ 7 ngày; lệnh sửa chỉ PHÓNG `--neu-can` ở nền (khoá ngoài OneDrive, ưu tiên ~/.ebm-venv có certifi) — dữ liệu CC0
    # (Crossref), không đụng nội dung y khoa. Cloud=False: container không giữ nền tải về giữa các phiên. Máy/cây không có repo y
    # khoa ⇒ mục vắng (không thành «còn việc» mỗi phiên). Thêm SAU danh sách gốc để chốt AST đọc `VIEC_MAY = [...]` không vỡ.
    VIEC_MAY.append(("Nền Retraction Watch sắp/đã quá hạn 30 ngày (tải lại ở nền)",
                     [PY, RW_Y_KHOA, "--kiem"],
                     [PY, RW_Y_KHOA, "--phong-nen"], False))


def id_muc_apply(dau_ra: str) -> set[str]:
    """Các ITEM-id bị cổng chặn vì `decision='apply'` — ĐẾM MỤC, KHÔNG ĐẾM DÒNG.

    Một mục có thể sinh HAI dòng lỗi (vừa "gradeLevel='na'" vừa "chỉ dựa Consensus").
    Đo thật 13/08: 64 dòng nhưng chỉ 49 mục ⇒ bản cũ dùng `out.count(...)` đã phóng
    đại khối lượng việc của bác sĩ 31%. Con số thổi phồng trong bản báo việc cũng là
    nói sai, và nó khiến người ta hoãn một việc thật ra nhỏ hơn tưởng.
    """
    import re as _re
    return {m.group(1) for dong in dau_ra.splitlines()
            if "decision='apply'" in dong and (m := _re.search(r"\[(ITEM-\d+)\]", dong))}


def phai_sinh_lech() -> tuple[list[str], list[str]]:
    """(thiếu bản Word, bản Word cũ hơn dashboard).

    GHÉP TÊN THEO CẢ HAI DẠNG — đây là chỗ đã đo sai HAI LẦN trong ngày 13/08.
    Sản phẩm phái sinh sinh ra theo hai quy ước tên khác nhau tuỳ thời điểm:
        WebDashboard_EBM_<chủ-đề>_<ngày>_TaiLieuChiTiet.docx   (giữ nguyên tiền tố)
        <chủ-đề>_<ngày>_TaiLieuChiTiet.docx                    (đã bỏ tiền tố)
    Chỉ khớp một dạng thì 14 bản CÓ ĐỦ file bị báo là "thiếu Word" — một báo động
    giả đủ sức đẩy người ta đi dựng lại 14 tài liệu vốn đã tồn tại. Gom logic vào
    một chỗ để lần sau không ai đo lại bằng tay rồi sai y hệt.
    """
    D = REPO / "EBM-Dashboards"
    DER = D / "derivatives"
    if not DER.is_dir():
        return [], []
    import re
    docx = list(DER.glob("*.docx"))
    thieu, cu = [], []
    for f in sorted(D.glob("WebDashboard_*.html")):
        goc = re.sub(r"\.html$", "", f.name)
        ngan = re.sub(r"^WebDashboard_EBM_(VanDeCuThe_)?", "", goc)
        co = [p for p in docx if p.name.startswith(goc) or p.name.startswith(ngan)]
        if not co:
            thieu.append(ngan)
        elif max(p.stat().st_mtime for p in co) < f.stat().st_mtime - 60:
            cu.append(ngan)
    return thieu, cu


def viec_can_bac_si() -> list[str]:
    """Đếm các việc CHỈ bác sĩ quyết được. Chỉ ĐO và BÁO, không bao giờ sửa."""
    ra: list[str] = []

    # (a) Mục 'apply' trên chứng cứ yếu — cần phân loại quy phạm vs yếu thật
    vd = REPO / "EBM-Dashboards/tools/verify_dashboard.py"
    if vd.exists():
        # VÁ 13/08/2026 — ĐẾM MỤC, KHÔNG ĐẾM DÒNG LỖI. Bản cũ dùng
        # out.count("decision='apply'"), mà MỘT mục có thể sinh HAI dòng (vừa
        # "gradeLevel='na'" vừa "chỉ dựa Consensus"). Đo thật: 64 dòng nhưng chỉ 49
        # mục — phóng đại khối lượng việc của bác sĩ 31%. Một con số thổi phồng trong
        # bản báo việc cũng là nói sai, và nó khiến người ta hoãn một việc thật ra
        # nhỏ hơn tưởng.
        muc: set[tuple[str, str]] = set()
        d = 0
        for f in sorted((REPO / "EBM-Dashboards").glob("WebDashboard_*.html")):
            rc, out = chay([PY, str(vd), str(f), "--strict-sources"], f.name)
            ids = id_muc_apply(out)
            muc |= {(f.name, i) for i in ids}
            d += 1 if ids else 0
        n = len(muc)
        if n:
            ra.append(f"{n} mục khai 'Áp dụng ngay' trên chứng cứ yếu/không phân hạng, "
                      f"trên {d} dashboard — phải phân loại NGUỒN QUY PHẠM (khai "
                      f"normativeBasis, GIỮ decision) vs CHỨNG CỨ YẾU THẬT (hạ decision). "
                      f"Máy không phân biệt đáng tin được.")

    # (a-bis) Sản phẩm phái sinh thiếu/tụt hậu. KHÔNG tự xuất lại ở đây: một lượt
    # xuất đi mạng và mất vài phút, không hợp với chốt lúc mở phiên; và với bản còn
    # mục 'apply' chờ duyệt thì cổng sẽ chặn xuất — đúng như thiết kế.
    thieu, cu = phai_sinh_lech()
    if thieu:
        ra.append(f"{len(thieu)} dashboard CHƯA có bản Word — chạy "
                  f"`tools/xuat_goi_cap_nhat.py <file>.html --online`.")
    if cu:
        ra.append(f"{len(cu)} dashboard có bản Word/PDF CŨ HƠN dashboard "
                  f"({', '.join(x[:30] for x in cu[:3])}) — bác sĩ đang đọc bản lỗi thời; "
                  f"xuất lại được ngay khi các mục 'apply' của bản đó được duyệt xong.")

    # (b) Hai bản nói ngược nhau
    dk = REPO / "tools/dang_ky_chu_de.py"
    if dk.exists():
        _, out = chay([PY, str(dk)], "dang_ky_chu_de")
        import re
        m = re.search(r"(\d+)\s+MỤC HAI BẢN NÓI NGƯỢC NHAU", out)
        if m and int(m.group(1)):
            ra.append(f"{m.group(1)} mục hai bản cùng chủ đề nói ngược nhau — "
                      f"bác sĩ quyết bản nào đúng. Nâng decision là làm khuyến cáo "
                      f"MẠNH hơn, không được tự động.")
    return ra


def main() -> int:
    ap = argparse.ArgumentParser(description="Tự sửa lỗi máy móc của hệ chứng cứ")
    ap.add_argument("--ap-dung", action="store_true", help="thật sự sửa")
    ap.add_argument("--im-khi-on", action="store_true", help="chỉ nói khi có việc")
    ap.add_argument("--bo-qua-lam-sang", action="store_true",
                    help="không chạy phần đo việc cần bác sĩ (nhanh hơn, cho hook)")
    ap.add_argument("--pham-vi-cloud", action="store_true",
                    help="chỉ chạy các mục an toàn/có ý nghĩa trên container cloud "
                         "(chay_tren_cloud=True) — dùng cho hook SessionStart trên "
                         "claude.ai/code, bỏ qua việc lâm sàng (bo-qua-lam-sang ngầm bật)")
    a = ap.parse_args()
    if a.pham_vi_cloud:
        a.bo_qua_lam_sang = True

    viec = [v for v in VIEC_MAY if v[3]] if a.pham_vi_cloud else VIEC_MAY

    con_lai, da_sua = [], []
    for nhan, lenh_kiem, lenh_sua, _cloud in viec:
        rc, _ = chay(lenh_kiem, nhan)
        if rc == 0:
            continue
        if a.ap_dung and lenh_sua:
            rc2, _ = chay(lenh_sua, nhan)
            rc3, _ = chay(lenh_kiem, nhan)
            (da_sua if rc3 == 0 else con_lai).append(nhan)
        else:
            con_lai.append(nhan + ("" if lenh_sua else "  (cần bác sĩ, không tự sửa được)"))

    bac_si = [] if a.bo_qua_lam_sang else viec_can_bac_si()

    if a.im_khi_on and not con_lai and not da_sua and not bac_si:
        return 0

    print("TỰ SỬA CHỮA — hệ cập nhật chứng cứ")
    if da_sua:
        print("\n✓ ĐÃ TỰ SỬA:")
        for x in da_sua:
            print(f"   • {x}")
    if con_lai:
        print("\n▸ CÒN VIỆC MÁY:")
        for x in con_lai:
            print(f"   • {x}")
        if not a.ap_dung:
            print("   (thêm --ap-dung để tự sửa)")
    if bac_si:
        print("\n🔴 CẦN BÁC SĨ — máy KHÔNG được tự quyết:")
        for x in bac_si:
            print(f"   • {x}")
        print("\n   Đây không phải hạn chế kỹ thuật mà là ranh giới an toàn: hạ nhầm một")
        print("   chống chỉ định, hay tự nâng phân hạng cho nguồn không dùng GRADE, đều")
        print("   gây hại trực tiếp cho người bệnh.")

    if not con_lai and not bac_si:
        print("\n🟢 Không còn việc nào.")
    return 2 if bac_si else (1 if con_lai else 0)


if __name__ == "__main__":
    raise SystemExit(main())
