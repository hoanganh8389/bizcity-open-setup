# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — nhà máy chung: có dòng sản phẩm ketoan, mọi site cũ thuộc ketoan
"""Chạy một lần khi migrate. Không chép khoá: dòng ketoan để trống địa chỉ, nên vẫn dùng địa chỉ + khoá trong Settings."""

import frappe

from bizcity_site_manager.install import ensure_products


def execute():
	ensure_products()
	frappe.db.sql("UPDATE `tabBizcity Ketoan Site` SET product = 'ketoan' WHERE product IS NULL OR product = ''")
	frappe.db.commit()
