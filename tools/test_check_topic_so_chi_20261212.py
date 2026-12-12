#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chốt: lượt kiểm chủ đề (gọi Claude API trả phí) PHẢI vào sổ chi API tháng (12/12/2026).

LỖI THẬT. `check_topic_relevance.py` gọi SDK trực tiếp, chỉ ghi nhật ký SỨC KHOẺ (`~/.ebm-api-claude.json`), không ghi
sổ CHI (`~/.ebm-api-claude-chi-phi.json`) mà mọi công cụ khác ghi qua cầu nối `api_claude_nc.py` ⇒ «đã chi tháng» và trần
tháng bỏ sót mọi lượt kiểm chủ đề (đo 12/12: bộ năm mắt + mạch vành chấm 4 lượt, sổ không có dòng nào). Bác sĩ: «Ghi chi
phí kiểm chủ đề vào sổ chi API tháng».

Mọi ca dùng sổ TẠM (`EBM_SO_CHI_PHI`) và SDK giả — không chạm mạng, không tốn tiền, không đụng sổ thật."""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CTR = REPO / "sync" / "skills" / "cap-nhat-chung-cu-y-khoa" / "tools" / "check_topic_relevance.py"
# Worktree không có repo y khoa ⇒ trỏ bằng biến môi trường để vẫn đo được trên cầu nối thật.
CAU_NOI_THAT = Path(os.environ.get("EBM_KIEM_CAU_NOI_THAT") or REPO / "medical-ebm-automation" / "tools" / "api_claude_nc.py")

CAU_NOI_GIA = '''
import json, os
GOI = []
def uoc_chi_phi(vao, ra, model, batch=False, cache_ghi=0, cache_doc=0, cache_ghi_1h=0):
    return (vao * 2 + ra * 10) / 1e6 if model == "claude-sonnet-5-5" else None
def doc_so_chi_phi(duong=None):
    try:
        return json.load(open(duong, encoding="utf-8"))
    except FileNotFoundError:
        return {"usd": 0.0, "luot": [], "theo_nguon_thang": {}}
def ghi_chi_phi(usd, nguon, model, token, batch_id=None, duong=None, truot_cache=None):
    GOI.append({"usd": usd, "nguon": nguon, "model": model, "token": token, "duong": duong})
    so = doc_so_chi_phi(duong)
    g = so.setdefault("theo_nguon_thang", {}).setdefault(nguon, {})
    g["luot"] = int(g.get("luot") or 0) + 1
    so["usd"] = so.get("usd", 0) + (usd or 0)
    json.dump(so, open(duong, "w", encoding="utf-8"))
'''


def _nap(ten: str, duong: Path):
    spec = importlib.util.spec_from_file_location(ten, duong)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ten] = mod
    spec.loader.exec_module(mod)
    return mod


def _resp(stop="end_turn", usage=True, text='{"ITEM-1": {"verdict": "in_topic", "reason": "x"}}'):
    u = types.SimpleNamespace(input_tokens=1000, output_tokens=200, cache_creation_input_tokens=0,
                              cache_read_input_tokens=0) if usage else None
    return types.SimpleNamespace(stop_reason=stop, usage=u, content=[types.SimpleNamespace(text=text)],
                                 stop_details=None)


class _CoSo(unittest.TestCase):
    def setUp(self):
        if not CTR.exists():
            self.skipTest("⚪ không có check_topic_relevance.py ở cây này — KHÔNG phải «đạt»")
        self.tmp = Path(tempfile.mkdtemp())
        self.so = self.tmp / "so-chi.json"
        self.cu_env = {k: os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "EBM_SO_CHI_PHI", "EBM_CAU_NOI_API_CLAUDE")}
        os.environ["ANTHROPIC_API_KEY"] = "khoa-gia-cho-kiem-thu"
        os.environ["EBM_SO_CHI_PHI"] = str(self.so)
        self.ctr = _nap("_ctr_so_chi", CTR)
        self.ctr.NHAT_KY_API = str(self.tmp / "nk.json")
        self.ctr.NHAT_KY_CHU_DE = str(self.tmp / "so-chu-de.json")
        self.tra_ve = _resp()
        tra = self

        class _Msgs:
            def create(self, **kw):
                return tra.tra_ve

        class _Cli:
            def __init__(self, api_key=None):
                self.messages = _Msgs()
                self.beta = types.SimpleNamespace(messages=_Msgs())

        gia = types.ModuleType("anthropic")
        gia.Anthropic = _Cli
        sys.modules["anthropic"] = gia

    def tearDown(self):
        sys.modules.pop("anthropic", None)
        for k, v in self.cu_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _cau_noi_gia(self) -> Path:
        p = self.tmp / "api_claude_nc.py"
        p.write_text(CAU_NOI_GIA, encoding="utf-8", newline="\n")
        os.environ["EBM_CAU_NOI_API_CLAUDE"] = str(p)
        return p

    def _dashboard(self) -> str:
        p = self.tmp / "d.html"
        p.write_text("""<html><script>const DATA = {
          meta: { question: 'Chủ đề thử' },
          items: [ { id: 'ITEM-1', title: 'Bài thử', action: 'Cân nhắc' } ],
          summary: { conclusion: 'x', doNow: [], dontDo: [], redFlags: [] }
        };</script></html>""", encoding="utf-8", newline="\n")
        return str(p)


class GhiSoChiQuaCauNoi(_CoSo):
    def test_luot_cham_vao_so_chi_dung_nguon_model_token(self):
        """★ Chốt chính: một lượt chấm ⇒ đúng MỘT lần ghi sổ, nguồn «check_topic_relevance», token theo `usage`."""
        self._cau_noi_gia()
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertEqual(kq["status"], "ok", kq)
        so = json.loads(self.so.read_text(encoding="utf-8"))
        self.assertEqual(so["theo_nguon_thang"]["check_topic_relevance"]["luot"], 1)
        cp = kq["chi_phi"]
        self.assertTrue(cp["ghi_so"], cp)
        self.assertEqual(cp["token"], {"vao": 1000, "ra": 200, "cache_ghi": 0, "cache_doc": 0})
        self.assertAlmostEqual(cp["usd"], (1000 * 2 + 200 * 10) / 1e6)
        self.assertEqual(cp["model"], "claude-sonnet-5-5")

    def test_luot_bi_cat_cut_van_tinh_phi(self):
        """★ max_tokens ⇒ status «error» NHƯNG lượt đã tính phí vẫn vào sổ (ghi TRƯỚC khi kiểm stop_reason)."""
        self._cau_noi_gia()
        self.tra_ve = _resp(stop="max_tokens")
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertEqual(kq["status"], "error")
        self.assertTrue(kq.get("chi_phi", {}).get("ghi_so"), kq)
        so = json.loads(self.so.read_text(encoding="utf-8"))
        self.assertEqual(so["theo_nguon_thang"]["check_topic_relevance"]["luot"], 1)

    def test_khong_thay_cau_noi_thi_noi_ro_chua_ghi(self):
        """Bản skill chạy ở máy không có repo y khoa ⇒ KHÔNG ghi và nói rõ, không im lặng như đã ghi."""
        os.environ["EBM_CAU_NOI_API_CLAUDE"] = str(self.tmp / "khong-co.py")
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertEqual(kq["status"], "ok")
        self.assertFalse(kq["chi_phi"]["ghi_so"])
        self.assertIn("CHƯA vào sổ chi", self.ctr.dong_chi_phi(kq["chi_phi"]))
        self.assertFalse(self.so.exists())

    def test_cau_noi_khong_ghi_duoc_thi_khong_bao_da_ghi(self):
        """Cầu nối nuốt lỗi ghi ⇒ phải ĐỌC LẠI sổ; không có lượt mới thì «ghi_so» False."""
        p = self._cau_noi_gia()
        p.write_text(CAU_NOI_GIA.replace("    json.dump(so, open(duong, \"w\", encoding=\"utf-8\"))\n", "    pass\n"),
                     encoding="utf-8", newline="\n")
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertFalse(kq["chi_phi"]["ghi_so"], kq)
        self.assertIn("không ghi được", kq["chi_phi"]["ly_do"])

    def test_phan_hoi_khong_co_usage_thi_khong_ghi(self):
        self._cau_noi_gia()
        self.tra_ve = _resp(usage=False)
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertNotIn("chi_phi", kq)
        self.assertFalse(self.so.exists())

    def test_dong_in_co_so_tien_va_trang_thai_so(self):
        self._cau_noi_gia()
        kq = self.ctr._cham_chu_de(self._dashboard())
        dong = self.ctr.dong_chi_phi(kq["chi_phi"])
        self.assertIn("0.0040 USD", dong)
        self.assertIn("đã ghi sổ chi tháng", dong)


class KhopCauNoiThat(_CoSo):
    """★ Đi qua CẦU NỐI THẬT của repo y khoa trên sổ TẠM: khuôn sổ thật nhận được lượt kiểm chủ đề."""

    def test_cau_noi_that_ghi_vao_so_tam(self):
        if not CAU_NOI_THAT.exists():
            self.skipTest("⚪ cây này không có medical-ebm-automation/tools/api_claude_nc.py — KHÔNG phải «đạt»")
        os.environ["EBM_CAU_NOI_API_CLAUDE"] = str(CAU_NOI_THAT)
        kq = self.ctr._cham_chu_de(self._dashboard())
        self.assertTrue(kq["chi_phi"]["ghi_so"], kq["chi_phi"])
        so = json.loads(self.so.read_text(encoding="utf-8"))
        g = so["theo_nguon_thang"]["check_topic_relevance"]
        self.assertEqual((g["luot"], g["vao"], g["ra"]), (1, 1000, 200))
        self.assertEqual(so["luot"][-1]["nguon"], "check_topic_relevance")
        self.assertAlmostEqual(so["usd"], kq["chi_phi"]["usd"])


class HaiBanSaoGiongNhau(unittest.TestCase):
    def test_ban_dark_analyst_giong_ban_chuan(self):
        ban = REPO / "sync" / "skills" / "dark-analyst" / "tools" / "check_topic_relevance.py"
        if not (CTR.exists() and ban.exists()):
            self.skipTest("⚪ thiếu một trong hai bản sao")
        self.assertEqual(CTR.read_bytes(), ban.read_bytes())


if __name__ == "__main__":
    unittest.main()
