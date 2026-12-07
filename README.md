# Bizcity Open Setup

<!-- [2026-11-21 06:33 PM Johnny Chu - Chu Hoàng Anh] INIT — khởi tạo Bizcity Open Setup: cổng tự tạo phần mềm kế toán tại open.bizcity.vn. -->
<!-- [2026-11-21 09:18 PM Johnny Chu - Chu Hoàng Anh] ADR-0001 — vai trò PostgreSQL riêng từng site; luật nâng cấp một bản mã cho mọi site (open-ketoan ADR-0036, R-SITE). -->
<!-- [2026-11-21 07:36 PM Johnny Chu - Chu Hoàng Anh] D001-9 — bizcity-llm-router quản lý API key. -->
<!-- [2026-11-21 07:25 PM Johnny Chu - Chu Hoàng Anh] ADR-0001 — đổi mô hình: Frappe chỉ là Site Manager; Open Kế Toán là ứng dụng dùng chung; mỗi site một database PostgreSQL. -->

<!-- [2026-11-21 07:52 PM Johnny Chu - Chu Hoàng Anh] OKT-P0 — thêm vai trục điều phối chương trình OKT. -->

**Nơi tạo và quản lý các site kế toán**, đồng thời là **trục điều phối chương trình OKT** (open-pos ⇄ open-ketoan, [docs/chuong-trinh/OKT/](docs/chuong-trinh/OKT/README.md)). Người dùng mở **open.bizcity.vn**, điền một form ngắn và nhận một phần mềm kế toán riêng ở tên miền riêng.

> **Frappe** = giao diện điều hành và quản lý site.
> **Open Kế Toán** = ứng dụng kế toán dùng chung, độc lập với Frappe.
> **PostgreSQL** = mỗi site một database và một vai trò PostgreSQL riêng. Một chuỗi có thể có hàng trăm cửa hàng trong một site.

> **Hiện trạng (2026-11-21):** giai đoạn 0. Đã có: Frappe chạy bằng Docker trên VPS ([sổ tay](docs/van-hanh/CAI-FRAPPE-TREN-VPS.md)), tài liệu kiến trúc và phase. **Chưa có** app `bizcity_site_manager`, **chưa có** Provisioning API bên Open Kế Toán (PHASE-039 của repo `open-ketoan`). Lần cài thử ERPNext cho từng khách (`erp.btnet.vn`) là hướng **đã bỏ**, xem [ADR-0001](docs/adr/ADR-0001-frappe-site-manager-open-ketoan-ung-dung-chung.md).

## Mô hình triển khai
<!-- [2026-12-07 09:52 PM Johnny Chu - Chu Hoàng Anh] README — nhận mô hình triển khai nhiều site từ README open-ketoan; nêu rõ việc của open-setup: API cho bizcity-web (multisite) dùng thử miễn phí -->

Việc của repo này: **phục vụ API cho bizcity-web (WordPress multisite)** để mỗi blog bấm **Dùng thử miễn phí** nhận một site kế toán riêng. Mỗi email đã xác nhận và một số điện thoại được một site dùng thử ([R-ABUSE-1](docs/00-CANON.md)). README của `open-ketoan` chỉ nói bản cài một công ty và trỏ về đây.

```text
┌──────────────────────────────────────────────────────────────────┐
│  FRAPPE — SITE MANAGER            (repo này)                     │
│  Một Frappe site quản trị · database MariaDB riêng               │
│  App bizcity_site_manager: khách hàng · danh sách site · việc    │
└──────────────────────────────┬───────────────────────────────────┘
                               │  Provisioning API  bizcity_site_provisioning@1
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  OPEN KẾ TOÁN — ỨNG DỤNG DÙNG CHUNG   (repo open-ketoan)         │
│  Một bản mã · React + Fastify + Accounting Kernel                │
│  Site Registry + Database Router                                 │
└───────────┬──────────────────────┬──────────────────────┬────────┘
            ▼                      ▼                      ▼
     SITE A  a.<miền>       SITE B  b.<miền>       SITE C  c.<miền>
     DB A · vai trò A       DB B · vai trò B       DB C · vai trò C
     chuỗi 500 cửa hàng     chuỗi 20 cửa hàng      1 cửa hàng
```

Tạo một site kế toán **không** tạo thêm Frappe site. Site Manager gọi Provisioning API; Open Kế Toán tạo database và một cặp vai trò PostgreSQL riêng cho site, chạy migration, ghi vào Site Registry và trả kết quả.

## Luật nâng cấp: một bản mã cho mọi site

Open Kế Toán nâng cấp theo đúng thứ tự này ([open-ketoan ADR-0036](https://github.com/hoanganh8389/open-ketoan/blob/main/docs/adr/ADR-0036-mot-ban-ma-moi-site-mot-database.md), luật R-SITE-8..10):

```text
GitHub: open-ketoan
        ↓
Kéo mã · build · test                 (bản đang chạy vẫn phục vụ)
        ↓
Một phiên bản Open Kế Toán mới
        ↓
Migration từng site DB                (kt_template trước; sao lưu trước mỗi site)
        ↓
Chuyển ứng dụng sang phiên bản mới
        ↓
Tất cả site dùng chung mã mới
```

Ứng dụng chỉ phục vụ site có lược đồ đúng bản nó cần. Site nâng lỗi dừng riêng, các site khác chạy tiếp. Site Manager hiện trạng thái `upgrading` / `migration_failed` của từng site và không tự chạy migration. Bản cài một công ty của Open Kế Toán (`SITE_MODE=single`, mặc định) không đổi gì.

## Ai làm việc gì

| Việc | Site Manager (Frappe, repo này) | Open Kế Toán |
|---|---|---|
| Khách hàng, gói, hạn dùng | **chủ** | không biết |
| Danh sách site (bản điều hành) | **chủ** bản điều hành, đồng bộ từ registry | **chủ** Site Registry (domain → database) |
| Tạo / khoá / mở / xoá site | ra lệnh qua API | **thực hiện** |
| Database, migration, sao lưu | không chạm | **chủ** |
| Khoá bản quyền `biz-…` | chuyển tiếp khi tạo site, không lưu | gắn vào site; hết hạn thì hiện dải đỏ, **không chặn** |
| Tên miền gốc | **chủ** cấu hình (động: `btnet.vn`, `bizcity.vn`, `*.<miền>` bất kỳ) | nhận mọi tên miền |
| Sổ sách kế toán | không có | **chủ** |
| Nối WordPress | cửa REST của Frappe cho `bizcity-llm-router` gọi | không biết |

**`bizcity-llm-router` (plugin WordPress) là chủ khoá `biz-…`** và là nơi người dùng bấm "tạo kế toán". Nó giữ người dùng, ví và khoá; Site Manager giữ site; Open Kế Toán giữ sổ.

## Tài liệu

| Tệp | Nội dung |
|---|---|
| [docs/00-CANON.md](docs/00-CANON.md) | Tôn chỉ, bốn câu không thương lượng, danh mục luật |
| [ADR-0001](docs/adr/ADR-0001-frappe-site-manager-open-ketoan-ung-dung-chung.md) | Vì sao Frappe chỉ là Site Manager và mỗi site một database |
| [PHASE-001](docs/phases/PHASE-001-CONG-TU-TAO-KE-TOAN/README.md) | App `bizcity_site_manager`: DocType, luồng, các đợt việc |
| [docs/chuong-trinh/OKT/](docs/chuong-trinh/OKT/README.md) | **Trục điều phối chương trình OKT** (open-pos ⇄ open-ketoan): ADR-OKT-1, roadmap, checklist (nguồn trạng thái duy nhất), phân việc, đánh giá |
| [docs/van-hanh/CAI-FRAPPE-TREN-VPS.md](docs/van-hanh/CAI-FRAPPE-TREN-VPS.md) | Cài Frappe trên VPS cPanel, các lỗi đã gặp |
| `open-ketoan` · `docs/phases/PHASE-039-NHIEU-CSDL-SITE-REGISTRY` | Phần việc bên Open Kế Toán và bản hợp đồng Provisioning |

## Giấy phép và nhãn hiệu

Mã nguồn: **GPL-2.0-or-later** ([LICENSE](LICENSE)). Tên và logo BizCity là nhãn hiệu, không đi kèm GPL ([TRADEMARK.md](TRADEMARK.md)). Kiến trúc do Johnny Chu (Chu Hoàng Anh) thiết kế.

<!-- opensilk:footer:start -->
---

## [Clone Everything](https://github.com/hoanganh8389/clone-everything)

**Start with 90% done.**

One Business Document. One App. 10 Minutes.

- 90% of the foundation is ready.
- Focus on your unique business logic.
- Build with trust.
- Connect applications by design.
- Own your code. Own your data.

**[Powered by OpenSilk](https://github.com/hoanganh8389/open-silk).**

⭐ [Star OpenSilk on GitHub](https://github.com/hoanganh8389/open-silk) · [Report an issue](https://github.com/hoanganh8389/bizcity-open-setup/issues) — Built in the open by the OpenSilk maintainers.

<sub>The 90% figure is a design target, not a measured result.</sub>

## [Clone Everything](https://github.com/hoanganh8389/clone-everything)

**Bắt đầu với 90% đã hoàn tất.**

Một tài liệu nghiệp vụ. Một ứng dụng. 10 phút.

Không cần xây dựng mọi thứ từ đầu. Chỉ cần tập trung vào nghiệp vụ đặc thù của bạn.

Phát triển nhanh. Tin cậy. Kết nối xuyên suốt.

**[Powered by OpenSilk](https://github.com/hoanganh8389/open-silk).**

⭐ [Star OpenSilk trên GitHub](https://github.com/hoanganh8389/open-silk) · [Báo lỗi](https://github.com/hoanganh8389/bizcity-open-setup/issues) — Được xây dựng công khai bởi nhóm OpenSilk.

<sub>Con số 90% là mục tiêu thiết kế, chưa phải kết quả đo.</sub>
<!-- opensilk:footer:end -->

<!-- opensilk:contact:start -->
**Contact · Liên hệ:** Johnny Chu (Chu Hoàng Anh)

📞 0931576886 · ✉️ [hoanganh.itm@gmail.com](mailto:hoanganh.itm@gmail.com) · [x.com/hlvchu](https://x.com/hlvchu) · [x.com/johnnychubiz](https://x.com/johnnychubiz) · [bizcity.vn](https://bizcity.vn)
<!-- opensilk:contact:end -->
