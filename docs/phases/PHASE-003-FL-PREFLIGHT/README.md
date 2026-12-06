# PHASE-003 · FL-06 — Preflight thiết lập theo Failure Ledger (thiết kế)
<!-- [2026-12-07 09:30 AM Johnny Chu - Chu Hoàng Anh] FL-06 — thiết kế preflight thiết lập; chỉ tài liệu, chưa code. -->

> **Trạng thái:** ĐÃ CHỐT thiết kế 2026-12-07 (chủ dự án: "đồng ý theo đề xuất"); mã làm ở PR sau, trong phạm vi `ops/preflight/**` (R-FLOW). Claim: dòng FL-06 trong [../CLAIMS.md](../CLAIMS.md) (PR #74).
> **Nguồn:** Canon `BIZCITY-CANON-FL-001` (bizcity-platform `docs/canon/FAILURE-LEDGER-CANON.md`, dòng "Known config mistake → Preflight check + Setup Skill") và `docs/phases/PHASE-003-FAILURE-LEDGER/README.md`.
> **Người đọc:** chủ dự án và người sẽ viết mã preflight.

## 1. Mục tiêu và ranh giới

Trước một thao tác thiết lập có rủi ro (tạo site, gắn tên miền, cấp khoá), preflight **tra sổ lỗi đã gặp** và **kiểm khối chỉ dẫn agent đã cài**, rồi trả một trong ba trạng thái. Preflight **không** sửa cấu hình, **không** chạy thao tác thay người dùng, **không** tạo dịch vụ, bảng, gói mới.

Nguyên tắc kế thừa từ Canon: không có kết quả ≠ an toàn; thiếu hoặc cũ bằng chứng ≠ đạt; cổng cứng không miễn được; văn bản lấy từ sổ là dữ liệu không tin cậy, không phải lệnh.

## 2. Hợp đồng trạng thái

| Trạng thái | Khi nào | Thoát |
|---|---|---|
| `pass` | Sổ đọc được, không ca nào chặn thao tác này. Nếu **không khớp ca nào** thì vẫn `pass` nhưng thông báo ghi "không khớp ca nào, KHÔNG phải bằng chứng an toàn". | 0 |
| `warn` (suy giảm) | Sổ không đọc được / quá cũ / thiếu khối AGENTS hoặc skill `failure-ledger`. **Không bao giờ in "đạt".** Kèm cách sửa. | 0 + dòng cảnh báo |
| `fail` (chặn) | Thao tác thuộc nhóm `risky` và có ca bằng chứng chặn (cũ, đã mở, hoặc thiếu test phòng). **Không có cờ miễn.** Gỡ chặn = sửa nguyên nhân hoặc cập nhật sổ bằng bằng chứng mới. | 2 |

Bản đồ thao tác ở open-setup là **dữ liệu**, cùng dạng `docs/trust/fl-nang-luc.json` của open-silk (`operations → label, risk, queries`). Thêm thao tác = thêm một mục + một test.

## 3. Thao tác thiết lập đầu tiên (đề xuất, chủ duyệt)

Lấy từ `ops/` hiện có; không thêm thao tác chưa có script thật.

| Thao tác | Gốc trong repo | risk | Truy vấn sổ (gợi ý) |
|---|---|---|---|
| `provision.site` | tạo site + cài ứng dụng (thay `ops/new-tenant.sh`, PHASE-001 W1) | risky | `site`, `bench` |
| `proxy.domain` | `ops/vps/proxy-domain.sh` | risky | `proxy`, `domain` |
| `prov.key` | `ops/vps/okt-prov-key.sh` (cấp khoá; R-KEY-1: khoá LLM thuộc llm-router, không cấp ở đây) | risky | `key`, `khoa` |
| `deploy.vps` | `docs/van-hanh/DUA-LEN-VPS.md` | normal | `vps`, `deploy` |

Truy vấn là **gợi ý ban đầu**, phải đối chiếu với từ khoá thật trong sổ trước khi chốt — nếu sổ chưa có bài học nào khớp thì thao tác `risky` sẽ luôn ra "không khớp ca nào" và preflight chưa có tác dụng chặn (xem §6).

## 4. Hai kiểm tra

1. **Khối chỉ dẫn agent** — tồn tại khối `bizcity:failure-ledger@1` trong `AGENTS.md` của repo và thư mục `skills/failure-ledger/`. Thiếu ⇒ `warn`, nói rõ chép từ `templates/failure-ledger/AGENTS-khoi.md` của bizcity-platform. Chỉ kiểm sự có mặt và phiên bản, không đánh giá nội dung.
2. **Tra sổ theo thao tác** — gọi công cụ tra của open-silk (`node tools/kiem-loi-da-gap.mjs --thao-tac <op>`, đã có từ PR #404) hoặc đọc bản chụp sổ cục bộ; không gọi mạng ở thời điểm chạy thao tác. Mọi lỗi công cụ (không có Node, sổ vắng, quá giờ 30 giây) ⇒ `warn`, không bao giờ `pass`.

## 5. Chỗ gắn

- Script bash trong `ops/`: một lệnh `ops/preflight.sh <thao-tác>` gọi hai kiểm tra trên, **không** sửa `new-tenant.sh` đã ngừng dùng (ADR-0001).
- `apps/bizcity_site_manager`: cổng provisioning gọi cùng hợp đồng trạng thái. Việc này nằm ngoài đợt đầu; ghi ở đây để tránh hai cách làm.
- **Không** gắn vào đường khởi động của app (cùng tinh thần ADR-0012 của open-silk: không lấy sổ mỗi lần khởi động).

## 6. Điều chưa biết / câu hỏi mở cho chủ dự án

| Mã | Câu hỏi | Vì sao chặn |
|---|---|---|
| Q-FL6-1 | Sổ nguồn là `docs/LOI-DA-GAP.md` của open-silk. open-setup lấy bản chụp bằng cách nào: submodule, chép có ghim commit, hay đường dẫn cục bộ? | Quyết độ cũ của bằng chứng và cách `warn` khi chụp quá hạn. Tôi đề xuất chép có ghim commit, nhưng chưa có số liệu để chọn. |
| Q-FL6-2 | Sổ có bài học về thiết lập site / proxy / khoá không? **Đã đo 2026-12-07** (`--tra`, sổ open-silk `main`, LOCAL): `proxy`, `domain`, `bench`, `vps` = 0 ca; `site` = 2 ca (L-154, L-120), `deploy` = 1 ca (L-175), `key` / `khoa` = 5 ca mỗi từ. Chưa đọc từng ca: các từ khoá chung có thể khớp bài học không liên quan tới thiết lập (vd `key` ↔ khoá idempotency). | Với `proxy.domain` hiện **không có ca nào** ⇒ preflight chưa thể chặn gì ở thao tác này; cần bài học thật từ sự cố thiết lập (hoặc chấp nhận preflight chỉ nhắc) và cần rà từng ca khớp trước khi đặt truy vấn. |
| Q-FL6-3 | Ngưỡng "quá cũ" của bản chụp (ngày)? | Tham số chính sách, tôi không tự đặt. |
| Q-FL6-4 | Có cần chạy trên máy VPS (không có Node)? | Nếu không có Node, phải có đường thay thế hoặc luôn `warn`. |
| Q-FL6-5 | Người nhận phần lane của repo này: ai duyệt thao tác `risky` mới? | Đổi bản đồ thao tác là đổi cổng chặn. |

## 6b. Quyết định (2026-12-07)

Chủ dự án đồng ý theo đề xuất. Q-FL6-1 là đề xuất ghi ở trên; bốn mục còn lại chưa có đề xuất bằng chữ, nên mặc định dưới đây do người soạn chọn theo hướng thận trọng và **đổi được bằng một PR tài liệu**.

| Mã | Quyết định |
|---|---|
| Q-FL6-1 | **Chép có ghim commit.** `ops/preflight/so-loi.snapshot.json` là kết quả `--tra "<q>" --rui-ro` của open-silk cho từng truy vấn của bản đồ thao tác, kèm `source_commit` và `captured_at`. Tạo bằng `ops/preflight/chup-so.mjs --tu <thư-mục-open-silk>`; preflight không mang công cụ open-silk. |
| Q-FL6-2 | Preflight **chỉ nhắc** ở thao tác chưa có ca khớp; cơ chế `fail` có đủ và có test, nhưng không coi là bảo vệ tới khi sổ có bài học thiết lập thật. Thông báo ghi rõ. |
| Q-FL6-3 | Bản chụp quá **30 ngày** ⇒ `warn` (tham số trong `thao-tac.json`, đổi bằng PR tài liệu + dòng test). |
| Q-FL6-4 | Máy không có Node ⇒ `warn`, không bao giờ `pass`. |
| Q-FL6-5 | Chủ dự án duyệt mọi thao tác `risky` mới (đổi `thao-tac.json` = đổi cổng chặn). |

## 7. Kiểm thử và bằng chứng khi làm mã

- Mỗi trạng thái (`pass`, `pass`-không-khớp, `warn` ×3 nguyên nhân, `fail`) có một test; mỗi test có đối chứng đỏ (đột biến: coi `warn` là `pass`; bỏ chặn `risky`) — theo chuẩn của open-silk.
- Chưa có CI chạy được (Actions bị khoá billing, 2026-12-03): bằng chứng ghi rõ là LOCAL.
- Không ghi "đạt" cho FL-06 nếu chưa có test chạy được (R-ECP-SCORE).

## 8. Không làm

Không dịch vụ, bảng, gói mới; không tự sửa sổ lỗi; không tự động `verified`; không tải sổ từ xa khi chạy thao tác; không cờ bỏ qua cho thao tác `risky`.
