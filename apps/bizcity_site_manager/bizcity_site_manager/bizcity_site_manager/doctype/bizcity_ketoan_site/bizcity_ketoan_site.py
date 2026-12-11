# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-11-21 10:48 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 — W1: site kế toán — kiểm slug (R-SLUG-1), tên miền gốc từ cấu hình (D001-2, R-DOMAIN-1), trần số site (D001-8)
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — luật theo sản phẩm (Bizcity Product): tên miền gốc, trần số app, chữ cấm; ketoan không có dòng riêng thì giữ luật cũ ở Settings

import frappe
from frappe import _
from frappe.model.document import Document

from bizcity_site_manager.catalog import product_key, rule_for
from bizcity_site_manager.products import check_create
from bizcity_site_manager.provisioning import FRIENDLY

SITE = "Bizcity Ketoan Site"
MESSAGES = {
	"SITE_SLUG_INVALID": FRIENDLY["SITE_SLUG_INVALID"],
	"SITE_LIMIT_REACHED": FRIENDLY["SITE_LIMIT_REACHED"],
	"PRODUCT_NOT_ENABLED": "Sản phẩm {product} đang tắt.",
	"ROOT_DOMAIN_NOT_ALLOWED": "Tên miền gốc {root} chưa được bật cho sản phẩm {product}.",
}


class BizcityKetoanSite(Document):
	def validate(self):
		self.slug = (self.slug or "").strip().lower()
		self.root_domain = (self.root_domain or "").strip().lower()
		self.product = product_key(self.product)
		rule = rule_for(self.product)
		if rule is None:
			frappe.throw(_("Chưa có sản phẩm {0} trong danh mục.").format(self.product))
		settings = frappe.get_cached_doc("Bizcity Site Manager Settings")
		live = frappe.db.count(SITE, {"status": ["!=", "deleted"], "product": self.product}) if self.is_new() else 0
		code = check_create(rule, self.slug, self.root_domain, reserved=settings.extra_reserved(), live_sites=live)
		if code == "SITE_SLUG_INVALID" or (self.is_new() and code):
			frappe.throw(_(MESSAGES.get(code, code)).format(product=self.product, root=self.root_domain))
		self.domain = f"{self.slug}.{self.root_domain}"
