# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — danh mục sản phẩm trong Frappe: luật và khoá xưởng của từng sản phẩm; `ketoan` thiếu thì đọc cấu hình cũ (Settings) để luồng Kế Toán không đổi
"""Phần dán vào Frappe của `products.py`."""

from __future__ import annotations

import frappe

from bizcity_site_manager.products import DEFAULT_PRODUCT, ProductRule, lines
from bizcity_site_manager.provisioning import ProvisioningClient

PRODUCT = "Bizcity Product"
SETTINGS = "Bizcity Site Manager Settings"


def product_key(value: str | None) -> str:
	return (value or DEFAULT_PRODUCT).strip().lower() or DEFAULT_PRODUCT


def get_product(key: str):
	"""Bản ghi Bizcity Product, hoặc None."""
	return frappe.get_cached_doc(PRODUCT, key) if frappe.db.exists(PRODUCT, key) else None


def rule_for(key: str) -> ProductRule | None:
	"""Luật tạo app. `ketoan` không có dòng hoặc để trống ô nào thì dùng giá trị trong Settings (luật cũ)."""
	key = product_key(key)
	doc = get_product(key)
	if doc is None and key != DEFAULT_PRODUCT:
		return None
	settings = frappe.get_cached_doc(SETTINGS)
	roots = lines(doc.root_domains) if doc else []
	if not roots and key == DEFAULT_PRODUCT:
		roots = settings.enabled_root_domains()
	max_sites = int(doc.max_sites or 0) if doc else 0
	if not max_sites and key == DEFAULT_PRODUCT:  # trần của ketoan vẫn ở Settings khi dòng sản phẩm để 0
		max_sites = int(settings.max_sites or 0)
	return ProductRule(
		key=key,
		enabled=bool(doc.enabled) if doc else True,
		root_domains=roots,
		trial_rule=(doc.trial_rule if doc else "one_per_email") or "one_per_email",
		max_sites=max_sites,
		banned_parts=lines(doc.banned_parts) if doc else [],
	)


def client_for(key: str) -> ProvisioningClient:
	"""Lớp gọi xưởng của sản phẩm. `ketoan` chưa có địa chỉ riêng thì dùng địa chỉ + khoá trong Settings."""
	key = product_key(key)
	doc = get_product(key)
	if doc and doc.provisioning_url:
		secret = doc.get_password("provisioning_key", raise_exception=False)
		if not secret:
			frappe.throw(f"Chưa nhập khoá xưởng cho sản phẩm {key}.")
		return ProvisioningClient(doc.provisioning_url, secret)
	if key == DEFAULT_PRODUCT:
		return frappe.get_single(SETTINGS).client()
	frappe.throw(f"Chưa cấu hình địa chỉ xưởng cho sản phẩm {key}.")


def workshops() -> list[str]:
	"""Các sản phẩm có xưởng gọi được (để đồng bộ mỗi giờ)."""
	keys = [d.product for d in frappe.get_all(PRODUCT, filters={"provisioning_url": ["is", "set"]}, fields=["product"])]
	if DEFAULT_PRODUCT not in keys and frappe.db.get_single_value(SETTINGS, "provisioning_url"):
		keys.append(DEFAULT_PRODUCT)
	return keys
