# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — một sản phẩm của nhà máy: địa chỉ + khoá xưởng, luật tạo app

import frappe
from frappe import _
from frappe.model.document import Document

from bizcity_site_manager.products import PRODUCT_KEY_RE, lines


class BizcityProduct(Document):
	def validate(self):
		self.product = (self.product or "").strip().lower()
		if not PRODUCT_KEY_RE.match(self.product):
			frappe.throw(_("Mã sản phẩm chỉ gồm chữ thường không dấu, số và _, dài 2–20 ký tự, bắt đầu bằng chữ."))
		self.root_domains = "\n".join(lines(self.root_domains))
		self.banned_parts = "\n".join(lines(self.banned_parts))
		if self.provisioning_url:
			self.provisioning_url = self.provisioning_url.strip().rstrip("/")
			local = self.provisioning_url.startswith(("http://127.0.0.1", "http://localhost"))
			if not self.provisioning_url.startswith("https://") and not local and not frappe.conf.get("developer_mode"):
				frappe.throw(_("Địa chỉ xưởng phải là https://, hoặc http://127.0.0.1 khi xưởng chạy cùng máy."))
		if (self.max_sites or 0) < 0:
			frappe.throw(_("Trần số app không được âm."))
