# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-11-21 10:48 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 — W1: REST cho bizcity-llm-router (D001-11) — tạo site, hỏi site của một người dùng WordPress, hỏi trạng thái việc; một site dùng thử mỗi email (R-ABUSE-1)
# [2026-11-22 08:05 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 B2 — phía gọi là trang dùng thử của bizcity-web (bizcity-web PHASE-02 D02-1/D02-2): lỗi có `code` cố định (relay.API_ERRORS), `sample`, `slug_available`, `job_status` trả bước ngay + mật khẩu ban đầu MỘT lần cho đúng `external_ref`
"""Gọi bằng khoá API Frappe của một người dùng có vai trò được phép (máy chủ gọi máy chủ):
`POST /api/method/bizcity_site_manager.api.create_site` …

Lỗi: HTTP 4xx/5xx, thân `{"message": {"error": {"code": "…", "message": "…"}}}` (Frappe bọc kết quả trong `message`).

Không có API key của khách ở đây: khoá `biz-…` thuộc bizcity-llm-router (R-KEY-1).
"""

from __future__ import annotations

import json

import frappe

from bizcity_site_manager import site_manager
from bizcity_site_manager.catalog import client_for, product_key, rule_for
from bizcity_site_manager.products import check_create, parse_product_input, source_label
from bizcity_site_manager.provisioning import ProvisioningError, check_slug
from bizcity_site_manager.relay import error_body, public_job, ref_matches

ALLOWED_ROLES = ("System Manager", "Bizcity Site Operator")


def _fail(code: str) -> dict:
	status, body = error_body(code)
	frappe.local.response["http_status_code"] = status
	return body


# [2026-11-22 11:00 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 W0-2 — thử trên bench thật: dùng đúng luật của DocType (bảng tên miền gốc rỗng = không nhận, trần số site, slug cấm) để trả lỗi có mã thay vì ValidationError 417
def _settings():
	return frappe.get_cached_doc("Bizcity Site Manager Settings")


def _reserved() -> set[str]:
	return set(_settings().extra_reserved())


@frappe.whitelist(methods=["POST"])
def create_site(
	full_name: str,
	company_name: str,
	email: str,
	slug: str,
	root_domain: str,
	phone: str | None = None,
	province: str | None = None,
	external_ref: str | None = None,
	sample: int | str | bool | None = None,
	product: str | None = None,
	product_input: str | dict | None = None,
) -> dict:
	"""Tạo một app cho khách. [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-3 — `product` (mặc định ketoan: bizcity-web bản cũ không đổi gì)
	và `product_input` (chuyển nguyên văn cho xưởng thành `productInput`, hợp đồng 1.1.0 §9.2). Luật dùng thử,
	tên miền gốc, trần số app theo dòng Bizcity Product của sản phẩm."""
	frappe.only_for(ALLOWED_ROLES)
	email = (email or "").strip().lower()
	slug = (slug or "").strip().lower()
	root_domain = (root_domain or "").strip().lower()
	product = product_key(product)
	rule = rule_for(product)
	if rule is None:
		return _fail("PRODUCT_NOT_FOUND")
	try:
		pinput = parse_product_input(product_input)
	except ValueError:
		return _fail("PRODUCT_INPUT_INVALID")

	customer = frappe.db.get_value("Bizcity Site Customer", {"email": email}, "name")
	customer_live = frappe.db.count("Bizcity Ketoan Site", {"customer": customer, "product": product, "status": ["not in", ["failed", "deleted"]]}) if customer else 0
	live = frappe.db.count("Bizcity Ketoan Site", {"product": product, "status": ["!=", "deleted"]})
	code = check_create(rule, slug, root_domain, reserved=_reserved(), live_sites=live, customer_live_sites=customer_live)
	if code in ("SITE_SLUG_INVALID", "PRODUCT_NOT_ENABLED", "ROOT_DOMAIN_NOT_ALLOWED"):
		return _fail(code)
	# Một tên chỉ trỏ tới một thứ, ở mọi sản phẩm (PHASE-004 Q4).
	if frappe.db.exists("Bizcity Ketoan Site", slug):
		return _fail("SITE_SLUG_TAKEN")
	if code:
		return _fail(code)
	if not customer:
		# [2026-12-11 08:50 PM Johnny Chu - Chu Hoàng Anh] W005-3 — thử trên bench: người tạo app OpenVibe thường không có tên công ty (ô bắt buộc của sổ khách) → lấy họ tên, rồi email
		full_name = (full_name or "").strip() or email
		customer = frappe.get_doc({
			"doctype": "Bizcity Site Customer",
			"full_name": full_name,
			"company_name": (company_name or "").strip() or full_name,
			"email": email,
			"phone": phone,
			"province": province,
			"external_ref": external_ref or None,
		}).insert(ignore_permissions=True).name

	site = frappe.get_doc({
		"doctype": "Bizcity Ketoan Site",
		"slug": slug,
		"root_domain": root_domain,
		"customer": customer,
		"product": product,
		"product_input": json.dumps(pinput, ensure_ascii=False) if pinput else None,
		"source": source_label(pinput),
		"sample": 1 if str(sample).lower() in ("1", "true", "yes") else 0,
	})
	site.insert(ignore_permissions=True)
	job = site_manager.start(site.name, "provision")
	return {"site": site.name, "domain": site.domain, "job": job, "product": product}


@frappe.whitelist(methods=["GET"])
def slug_available(slug: str) -> dict:
	"""Cho ô "địa chỉ" của trang dùng thử: hợp lệ không, còn trống không (theo sổ Site Manager)."""
	frappe.only_for(ALLOWED_ROLES)
	slug = (slug or "").strip().lower()
	if check_slug(slug, _reserved()):
		return {"slug": slug, "valid": False, "available": False}
	return {"slug": slug, "valid": True, "available": not frappe.db.exists("Bizcity Ketoan Site", slug)}


@frappe.whitelist(methods=["GET"])
def sites_of(external_ref: str, product: str | None = None) -> list[dict]:
	frappe.only_for(ALLOWED_ROLES)
	customers = frappe.get_all("Bizcity Site Customer", filters={"external_ref": external_ref}, pluck="name")
	if not customers:
		return []
	f = {"customer": ["in", customers], "status": ["!=", "deleted"]}
	if product:
		f["product"] = product_key(product)
	return frappe.get_all(
		"Bizcity Ketoan Site",
		filters=f,
		fields=["slug", "domain", "status", "license_status", "last_backup_at", "product", "source"],  # [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-3 — + product, source
		order_by="creation asc",
	)


# [2026-11-22 10:05 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 W1c — khách quên mật khẩu (trang dùng thử bizcity-web gửi email liên kết một lần → gọi lệnh này)
@frappe.whitelist(methods=["POST"])
def reset_owner_password(site: str, external_ref: str) -> dict:
	"""Mật khẩu ban đầu mới cho chủ site. Chỉ khi `external_ref` trùng khách của site và site đang chạy.
	Trả `{"job": …}`; hỏi `job_status(job, external_ref)` tới `done` — lần đầu kèm `owner` (mật khẩu mới), rồi xoá."""
	frappe.only_for(ALLOWED_ROLES)
	row = frappe.db.get_value("Bizcity Ketoan Site", site, ["customer", "status", "site_id"], as_dict=True) if site else None
	stored = frappe.db.get_value("Bizcity Site Customer", row.customer, "external_ref") if row and row.customer else None
	if not row or not ref_matches(stored, external_ref):
		return _fail("SITE_NOT_FOUND")
	if row.status != "active" or not row.site_id:
		return _fail("SITE_NOT_ACTIVE")
	busy = frappe.db.exists("Bizcity Provision Job", {"site": site, "status": ["in", ["queued", "running"]]})
	if busy:
		return _fail("SITE_BUSY")
	return {"job": site_manager.start(site, "reset_owner_password")}


@frappe.whitelist(methods=["GET"])
def job_status(job: str, external_ref: str | None = None) -> dict:
	"""Trạng thái việc, đọc ngay từ bản ghi (việc nền ghi bước sau mỗi lần hỏi Open Kế Toán).

	Có `external_ref`: phải trùng khách của site, không trùng → JOB_NOT_FOUND; việc provision xong thì lần
	hỏi đầu tiên kèm `owner` (mật khẩu ban đầu) rồi xoá. Không có `external_ref`: không bao giờ kèm mật khẩu.
	"""
	frappe.only_for(ALLOWED_ROLES)
	if not frappe.db.exists("Bizcity Provision Job", job):
		return _fail("JOB_NOT_FOUND")
	d = frappe.get_doc("Bizcity Provision Job", job)
	site = frappe.db.get_value("Bizcity Ketoan Site", d.site, ["domain", "customer"], as_dict=True) or frappe._dict()

	owner = None
	if external_ref is not None:
		stored = frappe.db.get_value("Bizcity Site Customer", site.customer, "external_ref") if site.customer else None
		if not ref_matches(stored, external_ref):
			return _fail("JOB_NOT_FOUND")
		if d.kind in ("provision", "reset_owner_password") and d.status == "done":  # [2026-11-22 10:05 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 W1c
			owner = site_manager.take_owner(d.name)

	return public_job(
		status=d.status,
		kind=d.kind,
		site=d.site,
		domain=site.domain,
		steps_raw=d.steps,
		error_code=d.error_code,
		error_message=d.error_message,
		owner=owner,
	)


# [2026-12-11 11:42 PM Johnny Chu - Chu Hoàng Anh] W05-4 — tên miền riêng của khách (bizcity-web workspace, PHASE-05 Y4): ketoan.tranghana.vn → abc.openketoan.com.
# bizcity-web đã kiểm DNS về máy trước khi gọi; ở đây chỉ kiểm khách đúng chủ site rồi chuyển lệnh hợp đồng sang xưởng của sản phẩm (đồng bộ, trả Site).
def _own_site(site: str, external_ref: str):
	row = frappe.db.get_value("Bizcity Ketoan Site", site, ["customer", "status", "site_id", "product"], as_dict=True) if site else None
	stored = frappe.db.get_value("Bizcity Site Customer", row.customer, "external_ref") if row and row.customer else None
	if not row or not ref_matches(stored, external_ref) or row.status == "deleted":
		return None, _fail("SITE_NOT_FOUND")
	if row.status not in ("active", "suspended") or not row.site_id:
		return None, _fail("SITE_NOT_ACTIVE")
	return row, None


def _domain_call(row, fn: str, domain: str) -> dict:
	try:
		out = getattr(client_for(row.product), fn)(row.site_id, domain, frappe.generate_hash(length=32))
	except ProvisioningError as e:
		if e.code in ("NOT_FOUND", "HTTP_404", "HTTP_405"):
			return _fail("DOMAINS_NOT_SUPPORTED")
		if e.code == "NETWORK":
			return _fail("WORKSHOP_UNAVAILABLE")
		return _fail(e.code)
	return {"domains": out.get("domains") or []}


@frappe.whitelist(methods=["POST"])
def add_domain(site: str, domain: str, external_ref: str) -> dict:
	frappe.only_for(ALLOWED_ROLES)
	row, err = _own_site(site, external_ref)
	if err:
		return err
	domain = (domain or "").strip().lower()
	if not domain or "." not in domain or len(domain) > 253:
		return _fail("SITE_DOMAIN_INVALID")
	return _domain_call(row, "add_domain", domain)


@frappe.whitelist(methods=["POST"])
def remove_domain(site: str, domain: str, external_ref: str) -> dict:
	frappe.only_for(ALLOWED_ROLES)
	row, err = _own_site(site, external_ref)
	if err:
		return err
	return _domain_call(row, "remove_domain", (domain or "").strip().lower())
