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
- Dòng lời mời ủng hộ <!-- [2026-12-07 11:10 AM Johnny Chu - Chu Hoàng Anh] GROW-ADR-001 -->: khi kết quả `PASS` ở terminal, preflight in thêm **một lần** một dòng mời tặng Star / báo lỗi trên GitHub (opensilk-growth ADR-001). Không in khi `--json`, stdout không phải TTY, `CI` được đặt, hoặc **`OPENSILK_NO_SUPPORT=1`**. Không đổi kết quả, mã thoát hay đầu ra `--json`; không gọi mạng. Việc ghi duy nhất là dấu "đã hiện" trong `$XDG_CONFIG_HOME` / `%APPDATA%` / `~/.config` → `opensilk/support-seen.json` (ngoài repo); không ghi được thì bỏ qua.
- Giới hạn hiện tại: sổ chưa có bài học thiết lập thật (`proxy` / `domain` / `bench` / `vps` = 0 ca) nên `fail` chưa xảy ra ở thao tác thật; các ca khớp từ khoá `key` / `site` phần lớn không liên quan thiết lập.
