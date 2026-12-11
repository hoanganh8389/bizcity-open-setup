# PHASE-005 — OpenVibe và nhà máy tạo app chung
<!-- [2026-12-11 07:57 PM Johnny Chu - Chu Hoàng Anh] PHASE-005 — khởi tạo: open-setup là nhà máy tạo app chung cho openketoan, openkiot, opencake, openvibe; bizcity-web là cửa trước chung; openvibe (app HTML ở <tên>.bizcity.vn) là sản phẩm đầu tiên đi theo khuôn mới -->

> **Trạng thái:** Đang làm: W005-2…W005-7 xong (W005-7 chờ gộp bizcity-web#7); W005-1 chờ gộp bizcity-platform#135; tiếp theo W005-8 (lên VPS, hỏi chủ trước) (2026-12-11) <!-- [2026-12-11 10:10 PM Johnny Chu - Chu Hoàng Anh] PHASE-005 — W005-7 code xong, thử Edge + Chrome 10/10 -->
> **Duyệt hướng:** chủ đồng ý 2026-12-11 · **Người duyệt:** Johnny Chu (Chu Hoàng Anh)
> **Repo liên quan:** `open-setup` (Site Manager), `bizcity-web` (mu-plugin trên bizcity.vn), `html-to-anything` (xưởng của OpenVibe), `open-ketoan`, `open-kiot`, `open-cake`.
> **Nền:** [PHASE-001](../PHASE-001-CONG-TU-TAO-KE-TOAN/README.md) (Site Manager, hợp đồng `bizcity_site_provisioning@1`), [PHASE-004](../PHASE-004-WEB-TU-MOT-LINK/README.md) (dán link, không hỏi; cách ly nội dung khách §4).

## 0. Một câu

Khách đăng nhập bizcity.vn, chọn sản phẩm (Kế Toán, Kiot, Cake, **OpenVibe**), bấm **Tạo** và nhận lại một link chạy được ngay. Mọi sản phẩm đi **cùng một đường**: bizcity-web nhận yêu cầu, open-setup tạo, xưởng của sản phẩm dựng app.

## 1. Vì sao

Hôm nay chỉ Open Kế Toán có đường tạo tự động:

```
trình duyệt (đã đăng nhập bizcity.vn)
  → bizcity-web  REST bizcity-web/v1/ketoan/*   (đăng nhập + nonce; mã khách lấy ở máy chủ)
  → open-setup   bizcity_site_manager.api.create_site / job_status   (máy chủ gọi máy chủ, khoá ở wp-config)
  → open-ketoan  Provisioning API /_sites/v1   (bizcity_site_provisioning@1)
  → <tên>.openketoan.com
```

openkiot, opencake và OpenVibe cần đúng đường này. Nếu mỗi sản phẩm tự mở REST riêng trong bizcity-web và gọi thẳng xưởng của mình, mã sẽ bị chép bốn lần, luật đăng nhập, chống lạm dụng và báo lỗi phải sửa bốn chỗ, và không có một nơi nào biết khách đang có những gì.

## 2. Ba lớp

| Lớp | Repo | Giữ | Không giữ |
|---|---|---|---|
| **Cửa trước** | bizcity-web | Đăng nhập bizcity.vn, trang một cửa, ô "Dán link", REST chung `bizcity-web/v1/apps/{sản phẩm}/*`, chuyển tên máy `*.bizcity.vn` (sunrise) | Không biết xưởng nào dựng app, không giữ khoá xưởng |
| **Nhà máy** | open-setup (Site Manager) | Danh mục sản phẩm, **một sổ** cho mọi app khách tạo, việc nền, tiến độ, khoá, sao lưu, xuất, lưu trữ, luật riêng từng sản phẩm | Không giữ dữ liệu nghiệp vụ, không chạm database của app (bốn câu không thương lượng) |
| **Xưởng** | open-ketoan, open-kiot, open-cake, html-to-anything (html-host) | Dựng, khoá, sao lưu, xoá app của mình theo **một hợp đồng chung** | Không biết người dùng WordPress, không biết bizcity-web |

Mũi tên chỉ đi một chiều: cửa trước → nhà máy → xưởng. Xưởng không gọi ngược.

## 3. Hợp đồng xưởng: dùng lại `bizcity_site_provisioning@1`

Không viết hợp đồng mới. Hợp đồng của open-ketoan (`/_sites/v1`) đã đủ cho mọi xưởng:

| Lời gọi | Bắt buộc | Ghi chú |
|---|---|---|
| `GET /health` | có | Thêm trường `capabilities` (xem dưới). Thiếu trường này thì hiểu là đủ mọi lệnh, để open-ketoan không phải đổi gì. |
| `POST /sites`, `GET /sites/{id}`, `GET /sites`, `GET /jobs/{id}` | có | Mọi lệnh ghi có `Idempotency-Key` (R-IDEM-1). |
| `POST /sites/{id}/suspend`, `/resume`, `/backups`, `DELETE /sites/{id}` | có | R-DATA-1: khoá trước, sao lưu trước, xoá sau. |
| `POST /sites/{id}/owner/reset-password` | tuỳ | OpenVibe không có tài khoản chủ trong app (chủ là tài khoản bizcity.vn), nên không có lệnh này. |
| `POST /sites/{id}/export` | tuỳ | Mới. OpenVibe dùng để chủ app tải dữ liệu. |

- `capabilities`: danh sách tên lệnh tuỳ chọn mà xưởng có, ví dụ `["export"]` với OpenVibe, `["owner.reset-password", "license"]` với open-ketoan. Nhà máy chỉ hiện nút cho lệnh có trong danh sách.
- **Trường riêng của sản phẩm** gửi trong `POST /sites` ở khoá `productInput` (API Frappe của nhà máy nhận `product_input` rồi chuyển nguyên văn) (đối tượng tự do, mỗi xưởng tự kiểm). OpenVibe: `{"source": {"link": "…"} | {"html": "…"}, "data": "per-user" | "shared"}`. open-ketoan: `sample`, `company_name` như hôm nay.
- Phần thêm này không phá lời gọi cũ, nên vẫn là `@1`. Câu chữ hợp đồng vẫn do open-ketoan giữ (PHASE-039); open-setup giữ bản tóm tắt này và bộ thử hợp đồng chạy được với mọi xưởng.
- Thay cho việc W004-11 của PHASE-004 (ADR `bizcity_app_provisioning@1`): app OpenSilk của excel / screenshot / clone-everything sau này cũng là một xưởng theo hợp đồng này.

## 4. Nhà máy: một sổ, danh mục sản phẩm

Hôm nay Site Manager có **một** địa chỉ xưởng (`provisioning_url`, `provisioning_key` trong Settings) và sổ `Bizcity Ketoan Site`. Đổi thành:

| DocType | Việc |
|---|---|
| **Bizcity Product** (mới) | Một dòng một sản phẩm: mã (`ketoan`, `kiot`, `cake`, `vibe`), tên hiện, địa chỉ xưởng, khoá xưởng (Password), tên miền gốc được phép, luật dùng thử (`one_per_email` hoặc `unlimited`), trần số app (trống = không trần), bật / tắt. |
| **Bizcity Site** (đổi tên từ `Bizcity Ketoan Site`) | Thêm cột `product` (bắt buộc, mặc định `ketoan`), `source` (ngắn, chỉ để tra), `last_used_at`. Đổi tên bằng patch `frappe.rename_doc`, giữ nguyên dữ liệu. |
| Settings | Giữ `poll_seconds`, `reserved_slugs`, `root_domains`. `provisioning_url` / `provisioning_key` chuyển thành dòng `ketoan` của Bizcity Product (patch tự chép). |

API của nhà máy (cửa REST của Frappe, chỉ vai `Bizcity Site Operator` gọi):

- `create_site(product="ketoan", …, product_input=None)`: thêm `product` và `product_input`. Thiếu `product` thì là `ketoan`, nên bizcity-web bản cũ vẫn chạy.
- `slug_available(slug)`: kiểm trong **cả sổ**, mọi sản phẩm (PHASE-004 Q4: một tên chỉ trỏ tới một thứ). bizcity-web còn kiểm thêm web con WordPress như hôm nay.
- `job_status`, `sites_of(external_ref)`: trả thêm `product`. `sites_of` là nguồn cho trang "App của tôi".
- Luật `TRIAL_EXISTS` và `SITE_LIMIT_REACHED` đọc từ dòng Bizcity Product, không còn cứng cho kế toán. OpenVibe: `unlimited`, không trần (PHASE-004 Q2).
- Khách không có tên công ty (người tạo app OpenVibe): sổ khách lấy họ tên, rồi email. Tên hiện gửi cho xưởng: Kế Toán = tên công ty như cũ; sản phẩm khác = `productInput.title`, không có thì xưởng tự đặt (OpenVibe lấy tiêu đề trang). Thấy khi thử trên bench.
- Dòng `ketoan` để trống địa chỉ xưởng, tên miền gốc hay trần số app thì dùng giá trị trong Settings, nên nâng cấp không đổi gì với Kế Toán và không chép khoá.

## 5. Cửa trước: REST chung trong bizcity-web

| Route | Việc |
|---|---|
| `GET bizcity-web/v1/apps/{sản phẩm}/me` | Trạng thái của người đang đăng nhập với sản phẩm đó |
| `GET bizcity-web/v1/apps/slug?name=` | Đã có; giữ nguyên, thêm hỏi nhà máy |
| `POST bizcity-web/v1/apps/{sản phẩm}/start` | Tạo. Thân yêu cầu: tên, và trường riêng của sản phẩm (OpenVibe: `link` hoặc `html`) |
| `GET bizcity-web/v1/apps/{sản phẩm}/job` | Tiến độ |
| `GET bizcity-web/v1/apps/mine` | Mọi app của tôi (từ `sites_of`) |

- **Luật giữ nguyên từ `ketoan/*`:** đăng nhập WordPress + nonce `wp_rest`; `external_ref` = user id lấy ở máy chủ; khoá nhà máy chỉ ở wp-config; giới hạn tốc độ; mật khẩu ban đầu chỉ trả một lần.
- `ketoan/*` giữ làm **bí danh** gọi sang `apps/ketoan/*` cho tới khi trang dùng thử đổi xong, rồi mới bỏ.
- Lớp `BizCity_Ketoan_Driver_Open_Setup` thành `BizCity_Apps_Driver_Open_Setup` nhận thêm `product`; bản giả (`driver-fake`) giữ cho chạy trên máy.
- **Ngoài trình duyệt** (lệnh `--web`, connector claude.ai) không có cookie đăng nhập: dùng khoá `biz-…` của bizcity-llm-router hoặc OAuth, theo PHASE-004 W004-7, W004-8. Làm sau đợt 1.

## 6. OpenVibe — sản phẩm đầu tiên theo khuôn mới

**OpenVibe** = dán link artifact (Claude, hoặc trang HTML / `.jsx` bất kỳ), nhận `https://<tên>.bizcity.vn` chạy được, lưu được dữ liệu, gửi bạn bè được. Người mở link **không cần đăng nhập**; chỉ người tạo phải đăng nhập bizcity.vn.

| Phần | Ở đâu |
|---|---|
| Xưởng | `html-to-anything host` (html-host): container Node trên VPS chung (PHASE-004 Q5), nghe ở 127.0.0.1, làm hợp đồng §3. Không lập repo riêng: html-to-anything vừa là bản chạy trên máy vừa là xưởng, để hai nơi chạy y hệt nhau. |
| Tên miền | `<tên>.bizcity.vn` (PHASE-004 Q1). bizcity-web chuyển tên máy của app OpenVibe tới html-host trong `sunrise.php`, trước khi nạp WordPress. |
| An toàn | PHASE-004 §4 L1–L5, đã làm ở html-to-anything 0.2.0 (W004-13). Mở cho người ngoài chỉ khi W004-12 đạt trên Chrome, Safari, Firefox. |
| Hạn mức | Không (PHASE-004 Q2). Chỉ giới hạn kỹ thuật của hợp đồng lưu trữ và báo động đĩa. |
| Tên sản phẩm | "OpenVibe" trên trang một cửa (thẻ thứ 5 cạnh Agent Zalo / Kế Toán / POS / CRM) và trang "Dán link". |

Vì sao làm OpenVibe trước: mới hoàn toàn, không có khách cũ, nên dựng khuôn chung trên nó không làm hỏng đường Kế Toán đang chạy. Kế Toán chuyển sang khuôn chung sau, khi khuôn đã chạy thật.

## 7. Việc

| Mã | Việc | Repo | Trạng thái |
|---|---|---|---|
| W005-1 | Hợp đồng: `capabilities`, `product_input`, `export` vào bản tóm tắt §3; bộ thử hợp đồng chạy được với mọi xưởng (gọi `/health`, tạo, hỏi việc, khoá, sao lưu, xoá trên xưởng thử) | open-setup | ◐ Hợp đồng 1.1.0 (§9 nhiều xưởng) ở bizcity-platform PR #135, chờ gộp. Bộ thử [ops/kiem-xuong](../../../ops/kiem-xuong/README.md): ĐẠT 14/14 với html-host; chưa chạy với Open Kế Toán |
| W005-2 | DocType `Bizcity Product`; đổi tên sổ thành `Bizcity Site` + cột `product`; patch chép `provisioning_url/key` sang dòng `ketoan`; luật dùng thử và trần theo sản phẩm; test | open-setup | ☑ trừ phần đổi tên sổ (xem D005-3). `Bizcity Product`, cột `product` / `product_input` / `source`, patch `v0_2.product_catalog`, luật trong `products.py` (14 test Python thuần) <!-- [2026-12-11 08:55 PM Johnny Chu - Chu Hoàng Anh] W005-2/3 — danh mục sản phẩm + luật theo sản phẩm; thử trên bench Frappe v15.125.0 nâng từ main: ĐẠT 21/21 --> |
| W005-3 | API nhà máy nhận `product`, `product_input`; `slug_available` kiểm cả sổ; `sites_of` trả `product` | open-setup | ☑ `create_site(product, product_input)`, `sites_of(product)`, `sync_all` theo từng xưởng. Thử trên bench: [ops/site-manager/thu_nha_may.py](../../../ops/site-manager/thu_nha_may.py) ĐẠT 21/21 (tạo hai app OpenVibe thật qua html-host; luồng Kế Toán giữ nguyên) |
| W005-4 | html-host làm xưởng: `/_sites/v1` (health, sites, jobs, suspend, resume, backups, delete, export) trên nền `html-to-anything host` (W004-3) | html-to-anything | ☑ html-to-anything 0.3.0 (commit f3ea80b): `host` + `/_sites/v1`, 30 test máy chủ, thử trình duyệt Chrome + Edge ở `<tên>.localhost` |
| W005-5 | REST chung `apps/{sản phẩm}/*` + `apps/mine`; driver nhận `product`; `ketoan/*` thành bí danh | bizcity-web | ☑ bizcity-web#5 (00e98ed): `apps/{sản phẩm}/me\|slug\|start\|job` + `apps/mine`, sản phẩm khai qua filter `bizcity_apps_factory_products` (mặc định `vibe`), driver open-setup gửi `product` + `product_input`, driver giả cho máy dev. Thử cả chuỗi WordPress (wp-cli) → Site Manager bench → html-host 0.3.0: ĐẠT 14/14, app mở được theo Host `<tên>.bizcity.vn`. Phần `ketoan/*` thành bí danh dời sang W005-9: tới lúc đó `apps/ketoan/*` trả 404 `PRODUCT_NOT_HERE` để luồng Kế Toán đang chạy không đổi. <!-- [2026-12-11 08:35 PM Johnny Chu - Chu Hoàng Anh] W005-5 — REST chung xong, bí danh ketoan dời W005-9 --> |
| W005-6 | Chuyển tên máy OpenVibe tới html-host ở `sunrise.php` (thay W004-2 phần sunrise) | bizcity-web | ☑ bizcity-web#6 (e0aaf67): `BizCity_Vibe_Passthrough::maybe_pass()` gọi từ sunrise, công tắc `BIZCITY_VIBE_HOST_URL`; chỉ chuyển `<tên>.bizcity.vn` đúng luật, không dành riêng, không phải blog hay tên miền ánh xạ; giữ Host; chỉ cookie `h2a_*`. Thử sunrise thật 18/18, Chrome + Edge qua sunrise đạt. `sunrise.php` không nằm trong repo: đoạn dán ở `include/apps-factory/README.md`, bật trên VPS ở W005-8. <!-- [2026-12-11 09:32 PM Johnny Chu - Chu Hoàng Anh] W005-6 — xong --> |
| W005-7 | Thẻ OpenVibe ở trang một cửa + trang "Dán link" (thay W004-6) | bizcity-web | ☑ bizcity-web#7: `[bizcity_dan_link]` (`/dan-link/`) + thẻ thứ 6 "✨ OpenVibe", theo [mockup đã duyệt](evidence/build-shots/) (`mockup-w005-7-*.png`); ảnh bản đã code `build-w005-7-*.png`. Thử trình duyệt Edge + Chrome trên WordPress → Site Manager bench → html-host: 10/10 mỗi trình duyệt. Lệch mockup: danh sách app không có cột thời gian (nhà máy chưa trả ngày tạo). <!-- [2026-12-11 10:10 PM Johnny Chu - Chu Hoàng Anh] W005-7 — xong --> |
| W005-8 | Đưa lên VPS: container html-host, dòng `vibe` trong Bizcity Product, chạy thử một app thật | VPS, `ops/` | ◐ Kế hoạch chờ chủ duyệt: [W005-8-KE-HOACH-TRIEN-KHAI.md](W005-8-KE-HOACH-TRIEN-KHAI.md) (bước 0 chỉ đọc; cổng G mở cho người ngoài). <!-- [2026-12-11 10:37 PM Johnny Chu - Chu Hoàng Anh] W005-8 — kế hoạch --> |
| W005-9 | Trang dùng thử Kế Toán chuyển sang `apps/ketoan/*`; bỏ bí danh sau một bản phát hành | bizcity-web | ☐ |
| W005-10 | openkiot, opencake làm hợp đồng §3 và có dòng trong Bizcity Product | open-kiot, open-cake | ☐ |

Thứ tự: W005-1 → (W005-2 ∥ W005-4) → W005-3 → W005-5 → (W005-6 ∥ W005-7) → W005-8 → W005-9 → W005-10. W004-12 (thử cách ly ba trình duyệt) phải đạt trước W005-8 mở cho người ngoài.

**Việc của PHASE-004 đổi chỗ:** W004-4 (sổ `bizcity_html_apps` trong bizcity-web) bỏ, thay bằng W005-2, W005-3, W005-5: sổ nằm ở nhà máy, không ở bizcity-web. W004-11 thay bằng §3. W004-3, W004-7, W004-8, W004-12 giữ nguyên.

## 8. Quyết định đề nghị

| Mã | Đề nghị |
|---|---|
| D005-1 | Không lập repo `openvibe` riêng; html-to-anything là xưởng của OpenVibe. **Chủ đã đồng ý 2026-12-11.** |
| D005-2 | Một hợp đồng xưởng (`bizcity_site_provisioning@1` + `capabilities`, `product_input`), không viết hợp đồng thứ hai. |
| D005-3 | Đổi tên `Bizcity Ketoan Site` thành `Bizcity Site` bằng patch, không tạo sổ thứ hai song song. **Hoãn (2026-12-11):** W005-2 giữ tên cũ, chỉ thêm cột `product`, vì đổi tên DocType chạm mọi chỗ gọi và luồng Kế Toán đang chạy; làm riêng một bước, thử trên bench trước. Sổ đã dùng chung cho mọi sản phẩm, chỉ có tên là cũ. <!-- [2026-12-11 08:55 PM Johnny Chu - Chu Hoàng Anh] W005-2/3 — danh mục sản phẩm + luật theo sản phẩm; thử trên bench Frappe v15.125.0 nâng từ main: ĐẠT 21/21 --> |
| D005-4 | OpenVibe dùng `<tên>.bizcity.vn` (giữ Q1 của PHASE-004). Nếu sau này có tên miền riêng cho OpenVibe, chỉ thêm một tên miền gốc vào dòng `vibe` của Bizcity Product. |

**Đính chính dấu giờ (open-setup#98):** các dấu `[2026-12-11 08:40 PM …] W005-3`, `[2026-12-11 08:50 PM …] W005-3` và `[2026-12-11 08:55 PM …] W005-2/3` trong #98 là giờ đoán, muộn hơn giờ commit thật (08:25 PM, commit 68f0ce6). Giờ đúng của các thay đổi đó là trước hoặc bằng 08:25 PM 2026-12-11. Giữ nguyên dấu cũ để không viết lại lịch sử; từ nay giờ lấy bằng `date` hoặc `node tools/ky-dau.mjs`. <!-- [2026-12-11 08:35 PM Johnny Chu - Chu Hoàng Anh] R-SIG — đính chính giờ đoán trong #98 -->
