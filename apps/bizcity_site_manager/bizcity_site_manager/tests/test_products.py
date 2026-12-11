# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — ca kiểm luật tạo app theo sản phẩm (không cần Frappe)
"""Chạy: `python -m unittest discover -s apps/bizcity_site_manager -p "test_*.py"`."""

from __future__ import annotations

import json
import unittest

from bizcity_site_manager.products import ProductRule, check_create, lines, parse_product_input, source_label

KETOAN = ProductRule("ketoan", root_domains=["openketoan.com"], trial_rule="one_per_email", max_sites=200)
VIBE = ProductRule("vibe", root_domains=["bizcity.vn"], trial_rule="unlimited", max_sites=0, banned_parts=["login", "dang-nhap", "admin", "bizcity", "ngan-hang", "bank"])


class CheckCreateTest(unittest.TestCase):
    def test_ke_toan_giu_luat_cu(self) -> None:
        self.assertIsNone(check_create(KETOAN, "anphat", "openketoan.com"))
        self.assertEqual(check_create(KETOAN, "anphat", "bizcity.vn"), "ROOT_DOMAIN_NOT_ALLOWED")
        self.assertEqual(check_create(KETOAN, "anphat", "openketoan.com", customer_live_sites=1), "TRIAL_EXISTS")
        self.assertEqual(check_create(KETOAN, "anphat", "openketoan.com", live_sites=200), "SITE_LIMIT_REACHED")
        self.assertEqual(check_create(KETOAN, "ab", "openketoan.com"), "SITE_SLUG_INVALID")
        self.assertEqual(check_create(KETOAN, "anphat", "openketoan.com", reserved={"anphat"}), "SITE_SLUG_INVALID")

    def test_vibe_khong_han_muc_nhieu_app_moi_nguoi(self) -> None:
        self.assertIsNone(check_create(VIBE, "soghichu", "bizcity.vn", live_sites=10_000, customer_live_sites=50))

    def test_vibe_tu_choi_ten_gia_trang_dang_nhap(self) -> None:
        for s in ("dang-nhap-vcb", "mybank", "bizcityshop", "loginpage", "superadmin"):
            self.assertEqual(check_create(VIBE, s, "bizcity.vn"), "SITE_SLUG_INVALID", s)
        # Kế toán không có luật này: tên công ty có chữ "bank" vẫn được.
        self.assertIsNone(check_create(KETOAN, "bankvn", "openketoan.com"))

    def test_san_pham_tat(self) -> None:
        off = ProductRule("kiot", enabled=False, root_domains=["bizcity.vn"])
        self.assertEqual(check_create(off, "cuahang", "bizcity.vn"), "PRODUCT_NOT_ENABLED")


class ProductInputTest(unittest.TestCase):
    def test_trong(self) -> None:
        for v in (None, "", {}):
            self.assertIsNone(parse_product_input(v))

    def test_doi_tuong_va_chuoi_json(self) -> None:
        d = {"source": {"link": "https://claude.ai/artifact/x"}, "data": "shared"}
        self.assertEqual(parse_product_input(d), d)
        self.assertEqual(parse_product_input(json.dumps(d)), d)

    def test_sai_khuon(self) -> None:
        for v in ("[1,2]", "khong phai json", "42", [1]):
            with self.assertRaises(ValueError, msg=repr(v)):
                parse_product_input(v)

    def test_qua_lon(self) -> None:
        with self.assertRaises(ValueError):
            parse_product_input({"source": {"html": "x" * (6 * 1024 * 1024 + 1)}})

    def test_nhan_nguon(self) -> None:
        self.assertEqual(source_label({"source": {"link": "https://a.b/c"}}), "https://a.b/c")
        self.assertEqual(source_label({"source": {"html": "<p>"}}), "html")
        self.assertIsNone(source_label(None))


class LinesTest(unittest.TestCase):
    def test_lines(self) -> None:
        self.assertEqual(lines("bizcity.vn\n*.Openketoan.com.\n\nbizcity.vn"), ["bizcity.vn", "openketoan.com"])


if __name__ == "__main__":
    unittest.main()
