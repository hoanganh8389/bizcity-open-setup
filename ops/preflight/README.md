# ops/preflight — preflight thiết lập theo Failure Ledger (FL-06)

Thiết kế và quyết định: [docs/phases/PHASE-003-FL-PREFLIGHT/README.md](../../docs/phases/PHASE-003-FL-PREFLIGHT/README.md).

```bash
ops/preflight/preflight.sh <provision.site|proxy.domain|prov.key|deploy.vps> [--json]
node --test ops/preflight/test/preflight.test.mjs
node ops/preflight/chup-so.mjs --tu <thư-mục-open-silk>   # chụp lại sổ, ghim commit
```

- `pass` · `warn` (suy giảm, **không phải đạt**) · `fail` (thoát 2, thao tác `risky` có ca chặn, không có cờ miễn).
- Chỉ đọc: không sửa cấu hình, không gọi mạng. Chữ lấy từ `so-loi.snapshot.json` là dữ liệu không tin cậy.
- `so-loi.snapshot.json` là bản chụp của sổ open-silk tại một commit; quá 30 ngày ⇒ `warn`. Không sửa tay.
- `thao-tac.json`: đổi / thêm thao tác `risky` cần chủ dự án duyệt.
- Giới hạn hiện tại: sổ chưa có bài học thiết lập thật (`proxy` / `domain` / `bench` / `vps` = 0 ca) nên `fail` chưa xảy ra ở thao tác thật; các ca khớp từ khoá `key` / `site` phần lớn không liên quan thiết lập.
