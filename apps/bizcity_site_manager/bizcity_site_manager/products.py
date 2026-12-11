# Copyright (c) 2026 Johnny Chu (Chu Hoàng Anh) / BizCity. GPL-2.0-or-later. See LICENSE.
# [2026-12-11 08:25 PM Johnny Chu - Chu Hoàng Anh] W005-2 — luật tạo app theo từng sản phẩm (nhà máy chung, open-setup PHASE-005 §4): tên, tên miền gốc, trần số app, luật dùng thử, productInput; không import frappe để test bằng Python thuần
"""Danh mục sản phẩm của nhà máy: mỗi sản phẩm (ketoan, vibe, kiot, cake…) là một xưởng làm hợp đồng
`bizcity_site_provisioning@1` (1.1.0, §9), với luật tạo app riêng.

Phần dán vào Frappe (DocType `Bizcity Product`, đọc cấu hình cũ cho `ketoan`) ở `catalog.py`.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from bizcity_site_manager.provisioning import check_slug

DEFAULT_PRODUCT = "ketoan"
TRIAL_RULES = ("one_per_email", "unlimited")
PRODUCT_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{1,19}$")
MAX_PRODUCT_INPUT_BYTES = 6 * 1024 * 1024


@dataclass
class ProductRule:
    """Luật tạo app của một sản phẩm. `max_sites` 0 = không trần."""

    key: str
    enabled: bool = True
    root_domains: list[str] = field(default_factory=list)
    trial_rule: str = "one_per_email"
    max_sites: int = 0
    banned_parts: list[str] = field(default_factory=list)


def lines(text: str | None) -> list[str]:
    """Danh sách từ ô nhiều dòng (mỗi dòng một giá trị, bỏ dòng trống, chữ thường, bỏ `*.` và dấu chấm cuối)."""
    out: list[str] = []
    for raw in (text or "").splitlines():
        v = raw.strip().lower().lstrip("*.").rstrip(".")
        if v and v not in out:
            out.append(v)
    return out


def check_create(
    rule: ProductRule,
    slug: str,
    root_domain: str,
    *,
    reserved: set[str] | frozenset[str] = frozenset(),
    live_sites: int = 0,
    customer_live_sites: int = 0,
) -> str | None:
    """Mã lỗi đầu tiên khi tạo một app của sản phẩm `rule`, hoặc None khi được.

    `live_sites`: số app chưa xoá của sản phẩm này. `customer_live_sites`: số app chưa xoá, chưa hỏng của
    khách này ở sản phẩm này. Trùng tên kiểm ở bên gọi (cả sổ, mọi sản phẩm — PHASE-004 Q4).
    """
    if check_slug(slug, reserved) or any(p and p in slug for p in rule.banned_parts):
        return "SITE_SLUG_INVALID"
    if not rule.enabled:
        return "PRODUCT_NOT_ENABLED"
    if root_domain not in rule.root_domains:
        return "ROOT_DOMAIN_NOT_ALLOWED"
    if rule.max_sites and live_sites >= rule.max_sites:
        return "SITE_LIMIT_REACHED"
    if rule.trial_rule == "one_per_email" and customer_live_sites:
        return "TRIAL_EXISTS"
    return None


def parse_product_input(raw: Any) -> dict[str, Any] | None:
    """`productInput` từ cửa trước: đối tượng JSON (dict, hoặc chuỗi JSON của một đối tượng) hoặc trống.
    Nhà máy không đọc bên trong — xưởng tự kiểm. Sai khuôn / quá lớn → ValueError."""
    if raw is None or raw == "" or raw == {}:
        return None
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8")
    if isinstance(raw, str):
        if len(raw.encode("utf-8")) > MAX_PRODUCT_INPUT_BYTES:
            raise ValueError("productInput quá 6 MB")
        raw = json.loads(raw)
    if not isinstance(raw, dict):
        raise ValueError("productInput phải là một đối tượng JSON")
    if len(json.dumps(raw, ensure_ascii=False).encode("utf-8")) > MAX_PRODUCT_INPUT_BYTES:
        raise ValueError("productInput quá 6 MB")
    return raw


def source_label(product_input: dict[str, Any] | None) -> str | None:
    """Một dòng ngắn để tra cứu: link nguồn của OpenVibe, hoặc 'html'. Không lưu nội dung trang ở cột này."""
    src = (product_input or {}).get("source")
    if isinstance(src, dict):
        if isinstance(src.get("link"), str):
            return src["link"][:500]
        if src.get("html"):
            return "html"
    return None
