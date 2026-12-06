# Bảng giữ chỗ (R-FLOW)
<!-- [2026-11-21 06:33 PM Johnny Chu - Chu Hoàng Anh] INIT — khởi tạo bảng giữ chỗ Open Setup. -->

Nhiều phiên (người và AI) làm cùng một kho. Trước khi bắt đầu một đợt việc, thêm một dòng vào đây. Nếu phạm vi chồng lên dòng "đang làm" của người khác thì dừng và hỏi chủ dự án. Xong việc thì nhả dòng.

| Đợt việc | Phase | Phạm vi tệp | Người nhận | Từ ngày | Trạng thái |
|---|---|---|---|---|---|
| W1 — khung app Frappe `bizcity_site_manager` <!-- [2026-11-21 10:48 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 — giữ chỗ W1 --> | PHASE-001 | `apps/bizcity_site_manager/**`; `docs/phases/PHASE-001-CONG-TU-TAO-KE-TOAN/**` | hoanganh8389 (phiên Claude, PHASE-039 / Site Manager) | 2026-11-21 | đang làm — chờ thử trên bench (W0-2); thêm W1b chuyển tiếp cho bizcity-web <!-- [2026-11-22 08:05 PM Johnny Chu - Chu Hoàng Anh] PHASE-001 B2 --> |
| Nghiên cứu nơi lưu tệp của app theo R2 của WP <!-- [2026-11-26 11:30 PM Johnny Chu - Chu Hoàng Anh] PHASE-002 — giữ chỗ --> | PHASE-002 | `docs/phases/PHASE-002-LUU-TEP-R2-THEO-WP/**` | hoanganh8389 | 2026-11-26 | đang làm — tài liệu nghiên cứu |
| FL-06 (phần preflight) — Failure Ledger PHASE-003: kiểm tra trước khi thiết lập site có khối AGENTS `bizcity:failure-ledger@1` / skill `failure-ledger` và tra sổ lỗi theo thao tác thiết lập; thiếu hoặc sổ không đọc được = cảnh báo suy giảm, không phải đạt; thao tác rủi ro có bằng chứng chặn = không miễn được. CHỈ giữ chỗ + thiết kế, chưa code, không thêm dịch vụ / bảng mới <!-- [2026-12-07 09:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 — giữ chỗ preflight --> | PHASE-003 của bizcity-platform | `docs/phases/PHASE-003-FL-PREFLIGHT/**` (mới, tài liệu); `ops/preflight/**` (mới: bản đồ thao tác, bản chụp sổ, script, test) — phạm vi mã mở rộng 2026-12-07 sau chữ chốt thiết kế | hoanganh8389 (phiên Claude) | 2026-12-07 | đang làm — PR tài liệu chốt thiết kế trước, code sau chữ chốt (R-FLOW) |
