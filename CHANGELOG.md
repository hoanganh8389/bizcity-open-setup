# Nhật ký thay đổi
<!-- [2026-11-21 07:25 PM Johnny Chu - Chu Hoàng Anh] INIT — mở nhật ký thay đổi. -->

Theo [Keep a Changelog](https://keepachangelog.com/); phiên bản theo SemVer khi có mã.

## [Chưa phát hành]

### Thêm (bizcity-web W05-4 — tên miền riêng cho app)
<!-- [2026-12-12 12:00 AM Johnny Chu - Chu Hoàng Anh] W05-4 — add_domain / remove_domain -->

- Site Manager: API `add_domain` / `remove_domain` (site, domain, external_ref). Chỉ chủ của site gọi được, và site phải đang chạy hoặc tạm khoá. Gọi xưởng `POST` / `DELETE /sites/{id}/domains` theo hợp đồng `bizcity_site_provisioning@1`.
- Lỗi mới: `SITE_DOMAIN_INVALID`, `SITE_DOMAIN_UNKNOWN`, `SITE_DOMAIN_PRIMARY`, `DOMAINS_NOT_SUPPORTED` (xưởng chưa có lệnh tên miền) và `WORKSHOP_UNAVAILABLE` (không gọi được xưởng).

### Thêm (GROW-ADR-001 bước 2 — dòng lời mời ủng hộ ở preflight)
- 2026-12-07 — <!-- [2026-12-07 08:28 PM Johnny Chu - Chu Hoàng Anh] GROW-ADR-001 --> Chủ chốt: mọi lời mời Star dẫn về **open-silk**. Dòng preflight: "tặng Star: github.com/hoanganh8389/open-silk · báo lỗi: …/bizcity-open-setup/issues". README thêm dòng footer sinh từ opensilk-growth (ADR-001 đã duyệt).
- 2026-12-07 — <!-- [2026-12-07 11:10 AM Johnny Chu - Chu Hoàng Anh] GROW-ADR-001 --> `ops/preflight`: khi `PASS` ở terminal, in một lần dòng "tặng Star hoặc báo lỗi" trỏ về repo này (opensilk-growth ADR-001, chỉ màn của IT). Tắt bằng `OPENSILK_NO_SUPPORT=1`; im khi `--json`, `CI`, không phải TTY. Kết quả, mã thoát, `--json` không đổi; không mạng, không đăng nhập, không kiểm Star. 3 test mới (GROW-01…03).

### Thêm (FL-06c — chép lại khối agent)
- 2026-12-07 — <!-- [2026-12-07 02:00 PM Johnny Chu - Chu Hoàng Anh] FL-06c --> `AGENTS.md`: khối `bizcity:failure-ledger@1` chép lại nguyên từ bizcity-platform `main` (mẫu đã làm rõ ở #83: không có công cụ tra = `unavailable`; giữ `@1`; khớp mẫu từng byte); thêm dòng khai `ops/preflight/` NGOÀI marker. `skills/failure-ledger/{SKILL,EVAL}.md` đồng bộ (thêm ca E7).

### Thêm (FL-06b — khối agent Failure Ledger)
- 2026-12-07 — <!-- [2026-12-07 11:30 AM Johnny Chu - Chu Hoàng Anh] FL-06b --> `AGENTS.md`: khối `bizcity:failure-ledger@1` (chép nguyên từ bizcity-platform, không sửa chữ); `skills/failure-ledger/{SKILL,EVAL}.md` chép từ bizcity-platform `main`. Preflight (`ops/preflight`) hết cảnh báo thiếu khối agent; các cảnh báo khác (bản chụp cũ / vắng) không đổi.

### Thêm (FL-06 — preflight thiết lập theo Failure Ledger)
- 2026-12-07 — <!-- [2026-12-07 10:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 --> `ops/preflight/`: `preflight.sh <thao-tác>` tra bản chụp sổ lỗi open-silk (ghim commit) + kiểm khối `bizcity:failure-ledger@1`; `pass` / `warn` (suy giảm, không phải đạt) / `fail` (thoát 2, không cờ miễn). Chỉ đọc, không mạng. 13 test + 8 đối chứng đỏ (LOCAL; Actions đang khoá billing). Chưa có bài học thiết lập thật trong sổ nên `fail` chưa chặn thao tác thật.

### Thêm (Lõi trước — bánh xe đóng góp)
- 2026-11-29 — <!-- [2026-11-29 01:19 AM Johnny Chu - Chu Hoàng Anh] Lõi trước --> khối chung "Lõi trước — bánh xe đóng góp" (`bizcity:loi-truoc@1`, chuẩn `bizcity_core_first@1`) trong AGENTS.md + mẫu PR có ô "Lõi hay app?".

### 2026-11-27 — ba vai nền (canon R-CANON-17)
- <!-- [2026-11-27 11:08 PM Johnny Chu - Chu Hoàng Anh] NC-003 — chủ chốt Q-CORE-1…4 --> AGENTS và `docs/canon/README`: open-setup cấp instance cho **mọi app trên open-core**; registry sẽ ghi `product`, `core_version`, `app_version` (bizcity-platform NC-003 C7).

### 2026-11-21 (khuya) — W1: khung app Frappe `bizcity_site_manager`
<!-- [2026-11-21 10:48 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 — W1 -->

- `apps/bizcity_site_manager/`: lớp gọi `bizcity_site_provisioning@1` (Idempotency-Key bắt buộc, kiểm slug, lỗi có mã + câu dễ hiểu), máy chủ Provisioning giả, 13 ca kiểm Python thuần.
- DocType `Bizcity Site Customer`, `Bizcity Ketoan Site`, `Bizcity Provision Job`, `Bizcity Site Manager Settings` + bảng con `Bizcity Site Root Domain`; việc nền gửi lệnh / hỏi trạng thái / đồng bộ mỗi giờ; REST `create_site`, `sites_of`, `job_status` cho `bizcity-llm-router`. Chưa thử trên bench.

### 2026-11-21 (tối) — vai trò PostgreSQL riêng từng site, luật nâng cấp

- Chủ dự án chốt: mỗi site một database **và một vai trò PostgreSQL riêng**, chung mã open-ketoan. Luật nâng cấp một bản mã cho mọi site ghi vào README, CANON, ADR-0001 (điểm 8). Bên open-ketoan: ADR-0036, luật R-SITE.

### 2026-11-21 (tối) — tên miền gốc động, khoá `biz-…` là khoá mềm

- Chủ dự án chốt Q001-1: tên miền gốc là cấu hình động (`btnet.vn`, `bizcity.vn`, `*.<miền>` bất kỳ), mỗi miền khai cách nối `wildcard` hoặc `cpanel` (D001-2, R-DOMAIN-1).
- Chủ dự án chốt: khoá `biz-…` chỉ để cảnh báo hết hạn. Hết hạn thì site vẫn dùng, có dải đỏ; không tự khoá, không tự xoá (D001-7, D001-9, câu 4 của CANON).

### 2026-11-21 (tối) — bizcity-llm-router quản lý API key

- Chủ dự án chốt Q001-2: `bizcity-llm-router` cấp, thu hồi và kiểm API key (`biz-…`). Bỏ DocType `Bizcity Site Api Key`; D001-9, D001-11, R-KEY-1 viết lại.

### 2026-11-21 (tối) — ADR-0001: Frappe là Site Manager, Open Kế Toán dùng chung, mỗi site một database

- Chủ dự án chốt mô hình: Frappe = giao diện điều hành và quản lý site; Open Kế Toán = ứng dụng kế toán dùng chung, độc lập với Frappe; PostgreSQL = mỗi site một database.
- Bỏ hướng "mỗi khách một Frappe site chạy ERPNext" và hướng "cổng Node + SQLite".
- Viết lại README, CANON (bốn câu mới, R-ROLE-1..3, R-KEY-1, R-IDEM-1), PHASE-001 (app `bizcity_site_manager`: 5 DocType, luồng tạo site, D001-1..11, Q001-1..2).
- Thêm LICENSE (GPL-2.0-or-later), TRADEMARK, SECURITY, CONTRIBUTING, AGENTS, CLAUDE.
- Phần việc bên Open Kế Toán: PHASE-039 của repo `open-ketoan`.

### 2026-11-21 (chiều) — khởi tạo, cài thử Frappe trên VPS

- Cài `frappe_docker` (ERPNext v15.125.0) trên VPS cPanel, tạo site thử `erp.btnet.vn`.
- Tìm ra nguyên nhân 502: Imunify360 chặn cổng đi ra 8080 (`port_blocking_mode: DENY`). Ghi ở sổ tay vận hành §6.
