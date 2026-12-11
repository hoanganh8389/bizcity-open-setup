# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:40 PM Johnny Chu - Chu Hoàng Anh] W005-3 — thử nhà máy chung trên một bench thật (không phải bench chạy khách): patch, luật theo sản phẩm, tạo một app OpenVibe qua xưởng html-host
"""Thử trên bench THỬ, sau khi migrate bản có W005-2/3. Không chạy trên open.bizcity.vn.

    bench --site <site thử> execute bizcity_site_manager.thu_nha_may.run \
        --kwargs "{'vibe_url': 'http://<máy html-host>:4401', 'vibe_key': '<H2A_PROVISION_KEY>'}"

(chép tệp này vào apps/bizcity_site_manager/bizcity_site_manager/thu_nha_may.py của bench thử; không đưa vào image chạy khách.)
Lần chạy 2026-12-11 (frappe/erpnext v15.125.0, nâng từ bản main có site kế toán cũ, xưởng html-to-anything 0.3.0): ĐẠT 21/21.
Mỗi điều in ✔ / ✖; cuối cùng ném lỗi nếu có điều không đạt.
"""

import json

import frappe

from bizcity_site_manager import api, site_manager
from bizcity_site_manager.catalog import client_for

SITE = "Bizcity Ketoan Site"
fails = []


def check(name, cond, detail=""):
	print(("  ✔ " if cond else "  ✖ ") + name + ("" if cond else f"\n      {detail}"))
	if not cond:
		fails.append(name)


def body(r):
	return r.get("error", {}).get("code") if isinstance(r, dict) and "error" in r else None


return_slugs = []


def run(vibe_url: str, vibe_key: str, old_slug: str = "cucu"):
	frappe.set_user("Administrator")
	print("Nhà máy chung (W005-2/3) trên bench thử")

	# 1. Patch: site cũ thuộc ketoan, có dòng sản phẩm ketoan.
	check("có dòng Bizcity Product ketoan", bool(frappe.db.exists("Bizcity Product", "ketoan")))
	if frappe.db.exists(SITE, old_slug):
		check("site cũ (tạo trước khi nâng) có product = ketoan", frappe.db.get_value(SITE, old_slug, "product") == "ketoan", frappe.db.get_value(SITE, old_slug, "product"))

	# 2. Dòng sản phẩm vibe trỏ tới html-host.
	if frappe.db.exists("Bizcity Product", "vibe"):
		frappe.delete_doc("Bizcity Product", "vibe", force=True)
	frappe.get_doc({
		"doctype": "Bizcity Product", "product": "vibe", "title": "OpenVibe", "enabled": 1,
		"provisioning_url": vibe_url, "provisioning_key": vibe_key, "trial_rule": "unlimited", "max_sites": 0,
		"root_domains": "bizcity.vn", "banned_parts": "login\ndang-nhap\nadmin\nbizcity\nngan-hang\nbank",
	}).insert(ignore_permissions=True)
	frappe.db.commit()

	slug = "vibe" + frappe.generate_hash(length=6).lower()
	who = dict(full_name="Khách thử", company_name="", email="khach-thu@bizcity.vn", external_ref="wp:999")
	page = {"source": {"html": "<!DOCTYPE html><title>Sổ thử</title><p>xin chào"}}

	# 3. Luật theo sản phẩm.
	check("vibe: tên giống trang ngân hàng bị từ chối", body(api.create_site(slug="mybank1", root_domain="bizcity.vn", product="vibe", product_input=page, **who)) == "SITE_SLUG_INVALID")
	check("vibe: tên miền gốc khác bị từ chối", body(api.create_site(slug=slug, root_domain="openketoan.com", product="vibe", product_input=page, **who)) == "ROOT_DOMAIN_NOT_ALLOWED")
	check("sản phẩm lạ → PRODUCT_NOT_FOUND", body(api.create_site(slug=slug, root_domain="bizcity.vn", product="khongco", **who)) == "PRODUCT_NOT_FOUND")
	check("product_input sai khuôn → PRODUCT_INPUT_INVALID", body(api.create_site(slug=slug, root_domain="bizcity.vn", product="vibe", product_input="[1]", **who)) == "PRODUCT_INPUT_INVALID")
	if frappe.db.exists(SITE, old_slug):
		check("tên đã có ở sản phẩm khác → SITE_SLUG_TAKEN (một không gian tên)", body(api.create_site(slug=old_slug, root_domain="bizcity.vn", product="vibe", product_input=page, **who)) == "SITE_SLUG_TAKEN")

	# 4. Tạo hai app OpenVibe cho cùng một email (unlimited), chạy việc ngay (không chờ worker).
	made = []
	for i in range(2):
		s = f"{slug}{i}"
		r = api.create_site(slug=s, root_domain="bizcity.vn", product="vibe", product_input=json.dumps(page), **who)
		check(f"tạo {s}.bizcity.vn → có job", isinstance(r, dict) and r.get("job") and r.get("product") == "vibe", r)
		if r.get("job"):
			frappe.db.commit()
			site_manager.run(r["job"])
			made.append((s, r["job"]))
	for s, job in made:
		st = api.job_status(job, "wp:999")
		check(f"{s}: việc xong, bước của xưởng html-host", st.get("status") == "done" and [x["key"] for x in st["steps"]] == ["validate", "fetch_source", "write_files", "activate"], st)
		row = frappe.db.get_value(SITE, s, ["status", "site_id", "source", "product"], as_dict=True)
		check(f"{s}: active, có site_id của xưởng, source = html", row.status == "active" and row.site_id and row.source == "html" and row.product == "vibe", row)
		remote = client_for("vibe").get_site(row.site_id)
		check(f"{s}: tên app ở xưởng là tiêu đề trang, không phải tên người tạo", remote.get("displayName") == "Sổ thử", remote.get("displayName"))

	mine = api.sites_of("wp:999", product="vibe")
	check("sites_of(product=vibe) trả đủ app của khách, có cột product", len([x for x in mine if x["slug"].startswith(slug)]) == 2 and all(x["product"] == "vibe" for x in mine), mine)

	# 5. Đồng bộ mỗi giờ chạy qua xưởng vibe không lỗi.
	n_err = frappe.db.count("Error Log")
	site_manager.sync_all()
	check("sync_all qua xưởng vibe không ghi lỗi mới", frappe.db.count("Error Log") == n_err, frappe.get_all("Error Log", fields=["method"], order_by="creation desc", limit=3))

	# 6. Kế toán: bizcity-web bản cũ (không gửi product) vẫn đi đường cũ.
	r = api.create_site(slug="kt" + frappe.generate_hash(length=6).lower(), root_domain="khong-bat.vn", **who)
	check("ketoan (không gửi product): tên miền gốc chưa bật → ROOT_DOMAIN_NOT_ALLOWED như cũ", body(r) == "ROOT_DOMAIN_NOT_ALLOWED", r)

	if frappe.db.exists(SITE, old_slug):
		old = frappe.db.get_value(SITE, old_slug, "customer")
		r = api.create_site(slug="kt" + frappe.generate_hash(length=6).lower(), root_domain="openketoan.com", full_name="Khách cũ", company_name="Cũ", email=old, external_ref="wp:1")
		check("ketoan: email đã có một bản dùng thử → TRIAL_EXISTS như cũ", body(r) == "TRIAL_EXISTS", r)
	r = api.create_site(slug="kt" + frappe.generate_hash(length=6).lower(), root_domain="openketoan.com", full_name="Khách mới", company_name="Công ty Mới", email="moi-" + frappe.generate_hash(length=6).lower() + "@example.vn", external_ref="wp:2")
	check("ketoan: khách mới tạo được như cũ (product = ketoan)", isinstance(r, dict) and r.get("job") and r.get("product") == "ketoan", r)
	if isinstance(r, dict) and r.get("site"):
		frappe.db.set_value(SITE, r["site"], "status", "deleted")
	return_slugs.extend(s for s, _ in made)

	frappe.db.commit()
	print("ĐẠT" if not fails else f"KHÔNG ĐẠT: {len(fails)}")
	print("app OpenVibe vừa tạo:", " ".join(f"{x}.bizcity.vn" for x in return_slugs))
	if fails:
		raise Exception("; ".join(fails))
