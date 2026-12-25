# -*- coding: utf-8 -*-
"""`xuat_goi_cap_nhat.py --khong-endnote` phải chặn MỌI đường ghi EndNote, kể cả đường nằm trong ⑦ (25/12/2026).

Ca thật 25/12/2026, 18:26: một lượt xuất bộ năm có `--khong-endnote` vẫn gắn ba PDF vào thư viện thật. Cờ chỉ bỏ ⑧, trong khi ⑦ gọi
`toan_van_theo_chu_de.py` → `gom_toan_van_dashboard.py` → `gan_vao_endnote` khi thư viện đang mở. Lượt lịch tuần dùng đúng cờ này với
ranh giới «lượt lịch không ghi EndNote» (BH173).

Phép thử nối ba tầng bằng ĐÚNG đối số tầng trên sinh ra (không tự gõ lại lệnh), chỉ thay mạng và mô-đun EndNote bằng hàm giả.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import types
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CO = "--khong-endnote"


def _nap(rel: str, ten: str):
    sp = importlib.util.spec_from_file_location(ten, REPO / rel)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


g2 = _nap("tools/test_lan_toan_van_g2_20261015.py", "_g2_khung_1225")  # khung chạy main() của bộ năm với run() giả
tv = _nap("tools/toan_van_theo_chu_de.py", "_tv_1225")
gom = _nap("tools/gom_toan_van_dashboard.py", "_gom_1225")


def _doi_so_gom(tmp_path: Path, them: list[str]) -> list[str]:
    """Đối số mà `toan_van_theo_chu_de` giao cho bước gom, với một dashboard có một trích dẫn."""
    kho = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    kho.mkdir(parents=True)
    dash = kho.parent / "WebDashboard_X_20261225.html"
    dash.write_text("<script>const DATA={items:[{id:'ITEM-01', title:'x', pmid:'11111111'}]};</script>",
                    encoding="utf-8", newline="\n")
    goi: list[list[str]] = []
    ma = tv.main(["--dashboard", str(dash), "--moi-trich-dan", "--kho", str(kho), "--bao-cao", str(tmp_path / "bc.md"), *them],
                 chay=lambda ln: (goi.append([str(x) for x in ln]) or (0, "")), lap_phieu=lambda *a, **k: [])
    assert ma == 0
    lenh = [ln for ln in goi if Path(ln[1]).name == "gom_toan_van_dashboard.py"]
    assert len(lenh) == 1, goi
    return lenh[0][2:]


def _chay_gom(monkeypatch, tmp_path: Path, doi_so: list[str]) -> list[list[str]]:
    """Chạy `gom.main()` thật với đối số trên; Unpaywall giả đặt một PDF vào kho. Trả các lượt gọi gắn EndNote."""
    kho = tmp_path / "EBM-Dashboards" / "toan_van_oa"
    goi: list[list[str]] = []

    def unpaywall(thu, gom=None):
        for pm in thu:
            (kho / f"PMID-{pm}_UPW.pdf").write_bytes(b"%PDF-1.4")
        return len(thu), []
    monkeypatch.setattr(gom, "KHO", kho)
    monkeypatch.setattr(gom, "_nap_gom", lambda: types.SimpleNamespace(lien_ket_pmc=lambda can: {}))
    monkeypatch.setattr(gom, "_nap_nguon_su_that", lambda: None)
    monkeypatch.setattr(gom, "tang_unpaywall", unpaywall)
    monkeypatch.setattr(gom, "gan_vao_endnote", lambda pmids, k, nap=None: goi.append(list(pmids)))
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)  # chỗ này PHẢI đi qua nhánh của máy thật
    monkeypatch.setattr(sys, "argv", ["gom_toan_van_dashboard.py", *doi_so])
    assert gom.main() == 0
    assert (kho / "PMID-11111111_UPW.pdf").exists(), "PDF vẫn phải vào kho — cờ chỉ chặn EndNote"
    return goi


@pytest.mark.parametrize("co_co", [True, False], ids=["co-co", "khong-co"])
def test_main_bo_nam_dua_co_xuong_buoc_7(monkeypatch, tmp_path, co_co):
    thu_tu, lenh = g2._main_bo_nam(monkeypatch, tmp_path, online=True, rc_cong=0, them=(CO,) if co_co else ())
    assert (CO in lenh["toan_van_theo_chu_de.py"]) is co_co, lenh["toan_van_theo_chu_de.py"]
    assert ("nap_endnote_chu_de.py" in lenh) is not co_co, thu_tu


def test_co_co_thi_pdf_vao_kho_nhung_khong_cham_endnote(monkeypatch, tmp_path, capsys):
    doi_so = _doi_so_gom(tmp_path, [CO])
    assert _chay_gom(monkeypatch, tmp_path, doi_so) == []
    ra = capsys.readouterr().out
    assert "⚪ EndNote: KHÔNG gắn 1 PDF mới (--khong-endnote) — PMID 11111111" in ra, "phải nói rõ bài nào chưa gắn"


def test_khong_co_co_thi_van_gan_nhu_cu(monkeypatch, tmp_path):
    doi_so = _doi_so_gom(tmp_path, [])
    assert CO not in doi_so
    assert _chay_gom(monkeypatch, tmp_path, doi_so) == [["11111111"]]


@pytest.mark.parametrize("ten", ["xuat_goi_cap_nhat.py", "toan_van_theo_chu_de.py", "gom_toan_van_dashboard.py"])
def test_ca_ba_cong_cu_that_su_nhan_co(ten):
    """Cờ lạ làm argparse chết mã 2 ⇒ ⑦ hỏng âm thầm. Hỏi chính công cụ thật."""
    r = subprocess.run([sys.executable, str(REPO / "tools" / ten), "--help"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120, cwd=str(REPO))
    assert r.returncode == 0 and CO in r.stdout, (ten, r.stdout[-300:], r.stderr[-300:])
