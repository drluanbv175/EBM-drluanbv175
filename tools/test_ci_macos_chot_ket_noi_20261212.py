#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lane CI macOS cho bộ chốt §6.6 kết nối ngoài + «skip là đỏ» cho bài st_flags (12/12/2026).

VÌ SAO CÓ. `.github/workflows/kiem-tinh-da-nen.yml` chỉ có lane ubuntu và windows, nên bài
`tools/test_endnote_ket_noi_20261019.py::test_tep_chua_tai_dem_co_dataless` (đếm tệp EndNote «chỉ còn trên mây» bằng
`os.stat_result.st_flags` — thuộc tính chỉ macOS/BSD có) TỰ SKIP ở mọi lane: từ 19/10/2026 chưa một lần chạy thật trên CI,
mà «skipped» không làm CI đỏ. Lane «ubuntu + 3.14» chỉ phủ BẢN Python của máy Mac, không phủ HỆ ĐIỀU HÀNH Mac.

CHỐT NÀY GÁC (ô KN-10/endnote của `sync/nguyen-tac-ket-noi.json`):
  1. có ĐÚNG MỘT job chạy macOS (không nằm trong ma trận), `runs-on` đúng nhãn `NHAN_MAC`, có trần thời gian, Python 3.14
     (máy Mac thật), hành động ghim SHA y như job `kiem-tinh`. Từ 23/12/2026 nhãn là máy Intel `macos-26-intel`: kho máy arm64
     của `macos-latest` thiếu, 22–23/12 có 86/178 lần chạy không được cấp máy (audit/nhat-ky/2026-12-23-ci-macos-may-intel.md).
     Tên hàm `…_macos_latest_…` giữ nguyên vì là mã chốt trong sổ và bản khoá đạt chuẩn;
  2. job đó chạy bộ chốt §6.6 bằng `python tools/nguyen_tac_ket_noi.py kiem --chay` (skip là đỏ) và KHÔNG chạy cả
     `pytest tools/` (tiết kiệm phút — ba lane kia đã chạy cả bộ), không có lối nuốt lỗi;
  3. bước st_flags làm đỏ khi bài bị BỎ QUA / xfail / không thu được / đỏ — kiểm bằng HÀNH VI: chạy thật chính đoạn mã
     của bước trong thư mục tạm với một bài giả từng kiểu, không chỉ khớp chuỗi;
  4. `ci-ok` cần (`needs`) job macOS và đòi kết quả `success` (huỷ/bỏ qua cũng là đỏ).

Đọc workflow bằng văn bản (runner trần không có PyYAML; `importorskip` sẽ biến chốt thành chốt giả). Chỉ khớp DÒNG THI
HÀNH: dòng chú thích toàn dòng bị bỏ trước khi khớp (bình luận cùng chuỗi không được làm xanh giả). Ngoại tuyến, dữ liệu
giả. Cần bác sĩ kiểm chứng.
"""
from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
TEP = REPO / ".github" / "workflows" / "kiem-tinh-da-nen.yml"
CHOT_ST_FLAGS = "tools/test_endnote_ket_noi_20261019.py::test_tep_chua_tai_dem_co_dataless"
NHAN_MAC = "macos-26-intel"   # máy Intel, cùng macOS 26 với `macos-latest`; đổi nhãn phải kèm số đo cấp máy
PY_MAC = "3.14"          # bản Python của máy Mac thật (3.14.6) — cùng bản lane «ubuntu + 3.14» đang đại diện
TRAN_PHUT = 15           # trần thời gian tối đa chấp nhận cho job macOS


# ───────────────────────────── đọc workflow bằng văn bản
def _doc() -> str:
    return TEP.read_text(encoding="utf-8")


def _cac_job(van: str) -> dict[str, list[str]]:
    """{tên job: các dòng của job} — tách theo tiêu đề job thụt 2 khoảng dưới `jobs:`; bỏ dòng chú thích toàn dòng."""
    dong = van.splitlines()
    i = dong.index("jobs:")
    jobs: dict[str, list[str]] = {}
    ten: str | None = None
    for d in dong[i + 1:]:
        if d.lstrip().startswith("#"):
            continue
        m = re.match(r"^  ([\w-]+):\s*$", d)
        if m:
            ten = m.group(1)
            jobs[ten] = []
            continue
        if d.strip() and not d.startswith(" "):
            break  # khoá cấp gốc mới — hết khối jobs
        if ten is not None:
            jobs[ten].append(d)
    return jobs


def _gia_tri(v: str) -> str:
    """Giá trị vô hướng: bỏ chú thích cuối dòng và dấu nháy bao ngoài."""
    v = re.sub(r"\s+#.*$", "", v).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v


def _khoa_job(dong_job: list[str]) -> dict[str, str]:
    """Khoá cấp job (thụt 4): runs-on, timeout-minutes, needs, if, continue-on-error…"""
    ra: dict[str, str] = {}
    for d in dong_job:
        m = re.match(r"^    ([\w-]+):\s*(.*)$", d)
        if m:
            ra[m.group(1)] = _gia_tri(m.group(2))
    return ra


def _doc_khoi(dong: list[str], tu: int, thut: int) -> tuple[list[str], int]:
    """Các dòng sau `tu` thụt SÂU hơn `thut` (hay trống) — thân một khoá lồng/khối `|`."""
    ra: list[str] = []
    j = tu
    while j < len(dong) and (not dong[j].strip() or len(dong[j]) - len(dong[j].lstrip(" ")) > thut):
        ra.append(dong[j])
        j += 1
    while ra and not ra[-1].strip():
        ra.pop()
    return ra, j


def _cac_buoc(dong_job: list[str]) -> list[dict[str, object]]:
    """Các bước của job: {name, uses, shell, run, with{}, env{}, khoa{}}; bước mở bằng `      - ` (thụt 6)."""
    try:
        dau = next(i for i, d in enumerate(dong_job) if re.match(r"^    steps:\s*$", d))
    except StopIteration:
        return []
    tho: list[list[str]] = []
    for d in dong_job[dau + 1:]:
        if re.match(r"^    \S", d):
            break  # khoá cấp job sau `steps:`
        if d.startswith("      - "):
            tho.append([])
            d = "        " + d[8:]
        if tho:
            tho[-1].append(d)
    buoc: list[dict[str, object]] = []
    for dong in tho:
        b: dict[str, object] = {"khoa": {}, "with": {}, "env": {}, "run": ""}
        j = 0
        while j < len(dong):
            m = re.match(r"^        ([\w-]+):\s*(.*)$", dong[j])
            if not m:
                j += 1
                continue
            k, v = m.group(1), m.group(2).strip()
            if k == "run" and v in ("|", ">", "|-", ">-"):
                than, j = _doc_khoi(dong, j + 1, 8)
                b["run"] = textwrap.dedent("\n".join(than)) + "\n"
                continue
            if k in ("with", "env") and not v:
                than, j = _doc_khoi(dong, j + 1, 8)
                for t in than:
                    mm = re.match(r"^\s+([\w-]+):\s*(.*)$", t)
                    if mm:
                        b[k][mm.group(1)] = _gia_tri(mm.group(2))  # type: ignore[index]
                continue
            gt = _gia_tri(v)
            b["khoa"][k] = gt  # type: ignore[index]
            if k in ("name", "uses", "shell"):
                b[k] = gt
            if k == "run":
                b["run"] = gt + "\n"
            j += 1
        buoc.append(b)
    return buoc


def _job_macos() -> tuple[str, list[str]]:
    jobs = _cac_job(_doc())
    mac = [t for t, d in jobs.items() if _khoa_job(d).get("runs-on", "").startswith("macos-")]
    assert len(mac) == 1, (f"cần ĐÚNG MỘT job `runs-on: {NHAN_MAC}` riêng (không trong ma trận) — thấy {mac}; mất job ⇒ "
                           "bài st_flags lại chỉ skip ở mọi lane, «skipped» không làm CI đỏ")
    nhan = _khoa_job(jobs[mac[0]])["runs-on"]
    assert nhan == NHAN_MAC, (f"job {mac[0]} chạy `{nhan}`, cần `{NHAN_MAC}` — `macos-latest` là arm64, kho máy thiếu nên "
                              "job bị huỷ và ci-ok đỏ dù mã không lỗi")
    return mac[0], jobs[mac[0]]


_NUOT_LOI = re.compile(r"\|\|\s*(true|:)\b|\bset \+e\b|;\s*true\s*$", re.M)


# ───────────────────────────── 1. job macOS có thật, có trần, đúng Python, ghim SHA
def test_co_dung_mot_job_macos_latest_co_tran_va_ghim_sha():
    ten, dong = _job_macos()
    nhac = [(t, d.strip()) for t, ds in _cac_job(_doc()).items() for d in ds
            if re.search(r"\bmacos-(latest|\d)", re.sub(r"\s+#.*$", "", d))]
    assert nhac == [(ten, f"runs-on: {NHAN_MAC}")], f"nhãn máy macOS chỉ được đứng ở `runs-on` của job {ten} — thấy {nhac}"
    k = _khoa_job(dong)
    assert "strategy" not in k, f"job {ten} không được chạy theo ma trận — lane macOS HẸP, một môi trường"
    tran = k.get("timeout-minutes", "")
    assert tran.isdigit() and 1 <= int(tran) <= TRAN_PHUT, f"job {ten} cần `timeout-minutes` 1–{TRAN_PHUT} — thấy {tran!r}"
    assert "continue-on-error" not in k, f"job {ten} có `continue-on-error` — đỏ mà CI vẫn xanh"
    buoc = _cac_buoc(dong)
    uses = [str(b["uses"]) for b in buoc if b.get("uses")]
    for u in uses:
        assert re.search(r"@[0-9a-f]{40}$", u), f"hành động không ghim SHA: {u}"
    ghim_kiem_tinh = {str(b["uses"]) for b in _cac_buoc(_cac_job(_doc())["kiem-tinh"]) if b.get("uses")}
    assert set(uses) <= ghim_kiem_tinh, f"ghim SHA lệch job kiem-tinh: {sorted(set(uses) - ghim_kiem_tinh)}"
    assert any(u.startswith("actions/checkout@") for u in uses), "job macOS không checkout mã"
    py = [b["with"].get("python-version") for b in buoc  # type: ignore[union-attr]
          if str(b.get("uses", "")).startswith("actions/setup-python@")]
    assert py == [PY_MAC], f"job macOS phải dựng Python {PY_MAC} (máy Mac thật) — thấy {py}"


# ───────────────────────────── 2. chạy đúng bộ chốt §6.6, không chạy cả tools/, không nuốt lỗi
def test_job_macos_chay_bo_chot_6_6_bang_kiem_chay_khong_chay_ca_tools():
    ten, dong = _job_macos()
    buoc = _cac_buoc(dong)
    chay = [b for b in buoc if re.search(r"(?m)^python3? (-B )?tools/nguyen_tac_ket_noi\.py kiem --chay\s*$", str(b["run"]))]
    assert len(chay) == 1, (f"job {ten} phải chạy ĐÚNG lệnh `python tools/nguyen_tac_ket_noi.py kiem --chay` (bộ chốt §6.6, "
                            "skip là đỏ) — thiếu `--chay` thì chốt không chạy thật")
    b = chay[0]
    assert "continue-on-error" not in b["khoa"] and "if" not in b["khoa"], "bước chốt §6.6 bị điều kiện/`continue-on-error`"  # type: ignore[operator]
    assert b.get("shell") in (None, "bash"), f"bước chốt §6.6 chạy bằng shell lạ: {b.get('shell')}"
    for x in buoc:
        assert not _NUOT_LOI.search(str(x["run"])), f"job {ten} có lối nuốt lỗi: {x.get('name')}"
        assert not re.search(r"pytest\s+(-\S+\s+)*tools/?(\s|$)", str(x["run"])), (
            f"job {ten} chạy CẢ `pytest tools/` — lane macOS hẹp có chủ ý (ba lane kia đã chạy cả bộ)")


# ───────────────────────────── 3. bước st_flags: bỏ qua / xfail / vắng / đỏ ⇒ ĐỎ (chạy thật đoạn mã của bước)
def _buoc_st_flags() -> dict[str, object]:
    ten, dong = _job_macos()
    buoc = [b for b in _cac_buoc(dong) if CHOT_ST_FLAGS in str(b["run"])]
    assert len(buoc) == 1, f"job {ten} thiếu bước canh `{CHOT_ST_FLAGS}` — bài st_flags lại chỉ skip ở mọi nơi"
    b = buoc[0]
    assert b.get("shell") == "python", "bước st_flags phải là `shell: python` (chốt chạy thật chính đoạn mã đó, mọi hệ điều hành)"
    assert "continue-on-error" not in b["khoa"] and "if" not in b["khoa"], "bước st_flags bị điều kiện/`continue-on-error`"  # type: ignore[operator]
    return b


def test_bai_st_flags_duoc_canh_co_that_va_dung_la_bai_st_flags():
    """Bước canh đúng một bài CÓ THẬT, và bài đó đúng là bài tự skip khi thiếu `st_flags` (đổi tên bài ⇒ chốt đỏ)."""
    _buoc_st_flags()
    tep, ham = CHOT_ST_FLAGS.split("::")
    cay = ast.parse((REPO / tep).read_text(encoding="utf-8"))
    fn = [n for n in ast.walk(cay) if isinstance(n, ast.FunctionDef) and n.name == ham]
    assert len(fn) == 1, f"{tep} không còn hàm `{ham}`"
    assert "st_flags" in ast.unparse(fn[0]), f"`{ham}` không còn dựa `st_flags` — bước macOS đang canh nhầm bài"


_THAN_BAI_GIA = {
    "pass": "def test_tep_chua_tai_dem_co_dataless():\n    assert True\n",
    "skip": "def test_tep_chua_tai_dem_co_dataless():\n    pytest.skip('không có st_flags trên nền tảng này')\n",
    "xfail": "@pytest.mark.xfail(reason='giả')\ndef test_tep_chua_tai_dem_co_dataless():\n    assert False\n",
    "do": "def test_tep_chua_tai_dem_co_dataless():\n    assert False\n",
    "vang": "def test_bai_khac():\n    assert True\n",
}


@pytest.mark.parametrize("kieu", sorted(_THAN_BAI_GIA))
def test_buoc_st_flags_chi_xanh_khi_bai_pass_that(tmp_path, kieu):
    """Chạy THẬT đoạn mã của bước trong một repo giả: chỉ «pass» được mã 0; skip/xfail/vắng/đỏ đều phải ĐỎ."""
    b = _buoc_st_flags()
    (tmp_path / "tools").mkdir()
    shutil.copy2(REPO / "tools" / "nguyen_tac_ket_noi.py", tmp_path / "tools" / "nguyen_tac_ket_noi.py")
    (tmp_path / CHOT_ST_FLAGS.split("::")[0]).write_text(
        "# -*- coding: utf-8 -*-\nimport pytest\n\n\n" + _THAN_BAI_GIA[kieu], encoding="utf-8", newline="\n")
    kich_ban = tmp_path / "buoc_st_flags.py"
    kich_ban.write_text(str(b["run"]), encoding="utf-8", newline="\n")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS", "PYTHONPATH")}
    env.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
    r = subprocess.run([sys.executable, "-B", str(kich_ban)], cwd=str(tmp_path), env=env, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=300)
    if kieu == "pass":
        assert r.returncode == 0, f"bài PASS thật mà bước đỏ:\n{r.stdout}\n{r.stderr}"
    else:
        assert r.returncode != 0, f"bài «{kieu}» mà bước vẫn XANH — skip/không đo được bị tính là đạt:\n{r.stdout}"


# ───────────────────────────── 4. ci-ok đợi job macOS, đòi success
def test_ci_ok_doi_job_macos_xanh_huy_hay_bo_qua_cung_la_do():
    ten_mac, _ = _job_macos()
    jobs = _cac_job(_doc())
    assert "ci-ok" in jobs, "mất job tổng `ci-ok` (tên kiểm tra ổn định cho bảo vệ nhánh)"
    k = _khoa_job(jobs["ci-ok"])
    assert k.get("if") == "always()", "ci-ok phải `if: always()` — job con đỏ/huỷ vẫn phải ra kết luận ĐỎ"
    m = re.fullmatch(r"\[\s*([\w\s,-]+?)\s*\]", k.get("needs", ""))
    can = [x.strip() for x in m.group(1).split(",")] if m else [k.get("needs", "")]
    assert ten_mac in can and "kiem-tinh" in can, f"ci-ok `needs` phải gồm kiem-tinh và {ten_mac} — thấy {can}"
    buoc = _cac_buoc(jobs["ci-ok"])
    for job in can:
        bien = [(b, v) for b in buoc for v, gt in b["env"].items()  # type: ignore[union-attr]
                if re.fullmatch(r"\$\{\{\s*needs\." + re.escape(job) + r"\.result\s*\}\}", gt)]
        assert bien, f"ci-ok không đọc kết quả của job {job}"
        assert any(re.search(r'(?m)^\[ "\$' + v + r'" = "success" \] \|\| \{ .*exit 1; \}\s*$', str(b["run"]))
                   and "continue-on-error" not in b["khoa"] for b, v in bien), (  # type: ignore[operator]
            f"ci-ok không đòi {job} == success (huỷ/bỏ qua cũng phải là ĐỎ)")
