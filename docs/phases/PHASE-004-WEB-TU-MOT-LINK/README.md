# PHASE-004 — Dán một link, có ngay bản web ở `<tên>.bizcity.vn`
<!-- [2026-12-11 05:55 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 — khởi tạo: bốn repo "to anything" nhận một link, chạy ngay không hỏi; trả lời "chạy web" ⇒ tạo luôn bản online dưới *.bizcity.vn -->

> **Trạng thái:** Đề xuất, chưa có mã phía máy chủ · **Ngày:** 2026-12-11 · **Người duyệt:** Johnny Chu (Chu Hoàng Anh)
> **Repo liên quan:** `html-to-anything` (mới), `excel-to-anything`, `screenshot-to-anything`, `clone-everything`, `bizcity-web` (mu-plugin trên bizcity.vn), `bizcity-llm-router`, cell / MCP.
> **Phần máy chủ chuyển sang [PHASE-005](../PHASE-005-OPENVIBE-NHA-MAY-CHUNG/README.md)** (2026-12-11): sổ app, REST và hợp đồng xưởng đi qua open-setup làm nhà máy chung cho mọi sản phẩm; sản phẩm này tên là **OpenVibe**. PHASE-004 giữ luật dán link, không hỏi (§1) và cách ly nội dung khách (§4). <!-- [2026-12-11 07:57 PM Johnny Chu - Chu Hoàng Anh] PHASE-005 — phần máy chủ (sổ app, REST, hợp đồng xưởng) chuyển sang nhà máy chung -->

## 0. Một câu

Người dùng không rành kỹ thuật **chỉ dán một link**. Đó có thể là artifact của Claude, file Excel, ảnh chụp phần mềm hay tài liệu nghiệp vụ. Họ nhận lại một địa chỉ `https://<tên>.bizcity.vn` chạy được ngay, lưu được dữ liệu, gửi bạn bè được. **Không ai hỏi họ "cài trên máy hay chạy trên web".**

## 1. Luật mặc định cho bốn repo "to anything"

| Mã | Một câu | Kiểm bằng |
|---|---|---|
| R-LINK-1 | Đầu vào bắt buộc duy nhất là **một link** (hoặc một file). Tên, chế độ dữ liệu, cổng đều có mặc định. Không có câu hỏi bắt buộc nào trước khi chạy. | Chạy `<lệnh> <link>` trên máy trống: ra địa chỉ chạy được, không có lời nhắc nào |
| R-NOASK-1 | AI **không hỏi** "cài máy hay chạy web". Nó tự quyết theo nơi đang chạy (bảng dưới). | Bộ thử của skill: ba lời nhắc mẫu ở §1.1, câu trả lời không có câu hỏi đó |
| R-NOASK-2 | Nếu người dùng đã nói "web", "online", "gửi bạn bè", "mở trên điện thoại", "cho link", hoặc AI lỡ hỏi và họ chọn **web**, thì **tạo ngay bản online** ở `<tên>.bizcity.vn`, không hỏi thêm. Tên lấy từ tiêu đề; dữ liệu mặc định là riêng từng người. | Như trên |
| R-NOASK-3 | Câu hỏi duy nhất được phép ở đường web là **đăng nhập bizcity.vn**, và chỉ khi chưa đăng nhập. Nó hiện thành một nút, không phải một câu hỏi lựa chọn. | Đọc luồng §3 |
| R-PLAIN-1 | Lời hiện cho người dùng không dùng thuật ngữ (localStorage, SQLite, npx, terminal, deploy, tunnel). Thuật ngữ chỉ nằm ở mục "Cho người làm kỹ thuật". | Người duyệt đọc README / thông báo |

### 1.1 AI tự quyết thế nào

| AI đang chạy ở đâu | Làm ngay | Câu hiện cho người dùng |
|---|---|---|
| claude.ai, ứng dụng Claude (không có cửa sổ lệnh) | **Web**: gọi công cụ `publish_html` của connector BizCity (§3.4) | "Xong. Mở: https://<tên>.bizcity.vn — gửi link này cho bạn bè." |
| Claude Code, Cursor, Codex, Gemini CLI (có cửa sổ lệnh) | **Trên máy**: `npx @bizcity/html-to-anything <link>` | "Đã mở trên máy bạn. Muốn có địa chỉ online để gửi bạn bè, nói: *đưa lên web*." |
| Người dùng đã nói một trong các từ của R-NOASK-2 | **Web**, ở bất kỳ đâu (máy có cửa sổ lệnh thì chạy `--web`) | như dòng đầu |

Lời nhắc mẫu cho bộ thử của skill:
- "chạy cái này giúp tôi https://claude.ai/artifact/…"
- "tôi muốn gửi bảng này cho mấy chị trong nhóm"
- "làm sao để mở cái này trên điện thoại"

Luật này được chép vào `AGENTS.md` và `SKILL.md` của cả bốn repo (việc W004-9). Bản chuẩn câu chữ nằm ở opensilk-growth (`brand/messaging.json`) khi đăng ký repo.

## 2. Hiện trạng (2026-12-11)

- **[html-to-anything](https://github.com/hoanganh8389/html-to-anything) 0.1.0** (repo mới, công khai): một lệnh `npx @bizcity/html-to-anything <link>` chạy artifact trên máy. Dữ liệu `localStorage` và `window.storage` của Claude được lưu vào `data.db` (SQLite có sẵn trong Node). Mỗi link kèm khoá `?k=…`. Có `--share` (link tạm qua cloudflared / localhost.run) và `--lan`. Đã kiểm: 14 bài test máy chủ; Chrome thật với artifact HTML, artifact React và link thật "Bảng chấm điểm CoMiSS" (dữ liệu còn sau khi tải lại). **Chưa có `--web`.** Riêng `--share` chưa chạy thử thật.
- **excel-to-anything, screenshot-to-anything, clone-everything:** đầu vào là file hoặc tài liệu trên máy. Đầu ra là app OpenSilk, cần PostgreSQL. Chưa nhận link, chưa có bản web.
- **`*.bizcity.vn` hôm nay:** là các web con WordPress multisite do `bizcity-web` tạo (site chính của mạng là vibeyeu.vn, bizcity.vn là blog hub). Tên được kiểm bằng `GET bizcity-web/v1/apps/slug` theo mẫu `^[a-z][a-z0-9]{2,19}$`, phải còn trống ở cả `<tên>.bizcity.vn` lẫn `<tên>.openketoan.com`. Tài khoản là người dùng WordPress của bizcity.vn. Khoá `biz-…` do `bizcity-llm-router` cấp (R-KEY-1).
- **`wp-config.php`** đặt `COOKIE_DOMAIN = '.' + domain`: cookie đăng nhập phủ mọi `*.bizcity.vn`. Điều này quyết định thiết kế ở §4.

## 3. Thiết kế đợt 1: html-to-anything lên web

```
 claude.ai ── connector BizCity: publish_html(link) ──┐
 Claude Code ── npx @bizcity/html-to-anything <link> --web ────┼──▶ bizcity-web REST  bizcity-web/v1/html-apps
 bizcity.vn/dan-link/ ── ô "Dán link vào đây" ────────┘     (đăng nhập bizcity.vn hoặc khoá biz-…)
                                                              │  sổ app (DB global): tên, chủ, trạng thái
                                                              │  máy chủ gọi máy chủ — khoá ở wp-config, không ra trình duyệt
                                                              ▼
                                         html-host (container Node = html-to-anything chế độ host)
                                         /opt/html-apps/<tên>/{app.html|app.jsx, artifact.json, data.db}
                                                              ▲
 Khách mở https://<tên>.bizcity.vn                            │ chuyển thẳng (sunrise.php, trước khi nạp WordPress)
   └─ html-host trả TRANG VỎ (mã của ta, không chạy mã khách):
        thanh tên app · "Ứng dụng do người dùng tạo · Báo vi phạm"
        └─ <iframe sandbox="allow-scripts allow-forms allow-popups allow-modals allow-downloads"
                   src="https://<tên>.bizcity.vn/__content/#t=<thẻ người xem>">
             nội dung khách: header CSP `sandbox` ⇒ gốc rỗng (opaque origin),
             không đọc / không đặt được cookie, kể cả khi mở thẳng địa chỉ /__content/
```
<!-- [2026-12-11 07:28 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 Q1 — chủ chốt dùng bizcity.vn: vỏ + nội dung cùng <tên>.bizcity.vn, nội dung cách ly bằng CSP sandbox (gốc rỗng), không mua miền riêng -->

**Q1 đã chốt (2026-12-11): dùng `bizcity.vn`, không mua miền riêng.** Vì vậy nội dung của khách phải được cách ly ngay dưới `<tên>.bizcity.vn` bằng sandbox, xem §4.

### 3.1 Thành phần và việc mới

| Thành phần | Repo | Việc |
|---|---|---|
| **html-host** | html-to-anything | Lệnh `html-to-anything host --root /opt/html-apps`: một tiến trình phục vụ nhiều app theo tên máy (`Host`), dùng đúng mã máy chủ và shim đã kiểm ở bản trên máy. API quản trị chỉ nghe ở 127.0.0.1, dùng khoá máy chủ: `create`, `update`, `archive`, `export`. Không có hạn mức theo gói (Q2); chỉ giữ giới hạn kỹ thuật của hợp đồng (§3.2) và báo động khi đĩa còn dưới 20%. Không ghi header `Cookie` vào nhật ký. |
| **Sổ app + REST** | bizcity-web | Bảng global `bizcity_html_apps` (tên, `user_id` chủ, nguồn, trạng thái, ngày tạo, ngày dùng cuối). `POST bizcity-web/v1/html-apps {link \| html, name?, data?}` trả `{url, share_url}`. Kiểm tên dùng chung `apps/slug` (một không gian tên với web con). Gọi html-host. |
| **Chuyển tới html-host** | bizcity-web (`sunrise.php`) | Tên máy nằm trong danh sách app HTML (bản sao cục bộ của sổ, làm mới khi tạo / xoá app) thì chuyển nguyên yêu cầu tới html-host rồi thoát, **trước khi nạp WordPress**. Không phải app HTML thì để luồng cũ. Không sửa cấu hình Apache, nên không phải `restartsrv_httpd`. Khi tải lớn mới chuyển sang `RewriteMap` của Apache. |
| **Trang vỏ** | html-to-anything (html-host) | `/` của app: thanh tên app, "Ứng dụng do người dùng tạo · Báo vi phạm", và iframe tới `/__content/`. Đặt một cookie **chỉ của tên máy đó** (không có `Domain=`) để nhớ người xem, rồi đưa thẻ người xem cho iframe qua phần `#` của địa chỉ. Không chạy mã của khách. |
| **Ô "Dán link"** | bizcity-web | Trang `bizcity.vn/dan-link/` (hoặc thẻ thứ 6 ở trang một cửa): một ô, một nút **Tạo**, rồi hiện link. Chưa đăng nhập thì có nút đăng nhập (R-NOASK-3). |
| **`--web` trong CLI** | html-to-anything | Đăng nhập kiểu thiết bị: mở bizcity.vn, người dùng bấm **Đồng ý**, khoá `biz-…` được lưu ở máy. Sau đó gửi link (hoặc HTML) lên REST, và gửi kèm `data.db` nếu đã chạy trên máy, để dữ liệu đi theo. |
| **Connector claude.ai** | cell / MCP | Công cụ `publish_html({link, name?})` trả link, `list_my_apps()`. Đăng nhập OAuth bằng tài khoản bizcity.vn. Chọn chỗ đặt ở Q3. |

### 3.2 Hợp đồng `html_app_storage@1` (chủ: html-to-anything)

Bản trên máy và html-host phục vụ **cùng một hợp đồng**. Nhờ vậy một artifact chạy trên máy thế nào thì lên web y như thế.

| Lời gọi | Việc |
|---|---|
| Trang `/` | HTML của app, có `window.__H2A__` (dữ liệu `localStorage` của người xem) và shim chèn ngay sau `<head>` |
| `GET /__h2a/kv?area=local\|storage&shared=0\|1&key=` | `{found, value}` |
| `GET /__h2a/list?area=storage&shared=0\|1&prefix=` | `{keys}` |
| `POST /__h2a/kv {ops:[{area, shared, op: set\|delete\|clear, key, value}]}` | Ghi theo lô, được hết hoặc không gì cả |

- **Phạm vi:** `u:<người xem>:local`, `shared:local` (`--data shared`), `u:<người xem>:storage`, `shared:storage`.
- **Giới hạn:** khoá dài 1–200 ký tự, giá trị ≤ 5 MB, ≤ 10.000 khoá mỗi phạm vi, mỗi lần gửi ≤ 6 MB.
- Đổi hợp đồng thì sửa html-to-anything trước, rồi mới tới html-host.
- **Bổ sung cho bản web (Q1):** nội dung chạy ở gốc rỗng nên không có cookie. Mọi lời gọi `/__h2a/*` từ nội dung gửi thẻ người xem trong header `X-H2A-Token` hoặc tham số `t`. Tham số `t` dùng cho `sendBeacon` (không đặt được header) và để lời gọi đơn giản khỏi phải gửi yêu cầu kiểm trước (preflight). Thẻ do html-host ký, gắn với app và người xem, có hạn dùng. Máy chủ trả `Access-Control-Allow-Origin: *`, chỉ cho header đó, **không** dùng cookie, nên không có CSRF. Bản trên máy giữ cách cũ (cookie) và nhận thêm cách này, để một shim chạy được cả hai nơi. Phần thêm này không phá lời gọi cũ, nên vẫn là `@1`.
- Trong gốc rỗng, `sessionStorage` và `indexedDB` của trình duyệt báo lỗi. Shim phải thay `sessionStorage` bằng bản trong bộ nhớ. Artifact dùng `indexedDB` thì chưa hỗ trợ trên web, và ghi rõ điều này trong README.

### 3.3 Dữ liệu

- Mỗi app một file SQLite. Sao lưu hằng ngày theo lịch sao lưu của VPS. Chủ app tải được bản JSON (`export`).
- **R-DATA-1 áp dụng nguyên văn:** khoá trước, sao lưu trước, xoá sau. App lâu không dùng (đề xuất 180 ngày) thì **lưu trữ**, không xoá.
- Dữ liệu của người xem thuộc chủ app. bizcity.vn chỉ giữ hộ, không đọc, không dùng.

### 3.4 Connector trên claude.ai

Người dùng claude.ai thêm connector **BizCity** một lần: bấm **Thêm**, đăng nhập bizcity.vn, bấm **Đồng ý**. Từ đó, câu nào khớp R-NOASK-2 sẽ dẫn tới `publish_html`. Skill "html-to-anything" (tải lên claude.ai) mang luật §1 để AI không hỏi.

## 4. An toàn: chạy HTML của khách ngay dưới `*.bizcity.vn`
<!-- [2026-12-11 07:28 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 Q1 — viết lại §4 theo quyết định dùng bizcity.vn: CSP sandbox + gốc rỗng + thẻ thay cookie + giới hạn kết nối -->

Hai rủi ro khi mã của khách chạy dưới `bizcity.vn`:

1. **Cookie dùng chung.** `COOKIE_DOMAIN` là `.bizcity.vn`. Nếu mã của khách chạy ở gốc `https://<tên>.bizcity.vn`, nó **đặt** được cookie cho cả `.bizcity.vn` (gọi là cookie tossing), làm hỏng hoặc ép phiên đăng nhập của hub và mọi web con. Dùng miền con sâu hơn (ví dụ `<tên>.app.bizcity.vn`) **không** tránh được rủi ro này.
2. **Lừa đảo dưới tên mình.** Ai cũng dựng được một trang "Đăng nhập bizcity.vn" giả, mang đúng tên miền của BizCity.

**Cách làm (bắt buộc, theo Q1):**

| Lớp | Làm gì | Chặn được gì |
|---|---|---|
| L1. Gốc rỗng | Mọi phản hồi của `/__content/` có header `Content-Security-Policy: sandbox allow-scripts allow-forms allow-popups allow-modals allow-downloads`, **không** có `allow-same-origin`. Iframe ở trang vỏ khai cùng giá trị `sandbox`. | Mã khách chạy ở gốc rỗng: `document.cookie` không đọc, không ghi được, nên không đặt được cookie `.bizcity.vn`. Đúng cả khi ai đó mở thẳng `/__content/` (header CSP áp cả lúc không nằm trong iframe). |
| L2. Không cookie cho nội dung | Nội dung xác thực bằng thẻ `X-H2A-Token` (§3.2). html-host bỏ qua header `Cookie` ở mọi lời gọi tới `/__content/` và `/__h2a/`, không ghi vào nhật ký. Mọi phản hồi của html-host không bao giờ có `Set-Cookie` với `Domain=`. | Cookie đăng nhập WordPress của người xem không bị đọc hay dùng ở phía app. |
| L3. Giới hạn kết nối | CSP của nội dung thêm `connect-src 'self'` và `form-action 'self'`. Tải script, kiểu chữ, ảnh từ CDN quen (esm.sh, unpkg, cdnjs, jsdelivr, fonts.googleapis.com, fonts.gstatic.com, cdn.tailwindcss.com) vẫn được. Artifact trong Claude cũng bị giới hạn mạng tương tự. | Trang giả không gửi được mật khẩu người dùng gõ vào ra máy chủ của kẻ gian. |
| L4. Không thoát vỏ | Không cấp `allow-top-navigation` và `allow-popups-to-escape-sandbox`. | Mã khách không đổi được trang ngoài thành trang khác, cửa sổ bật ra vẫn bị sandbox. |
| L5. Con người | Chỉ tài khoản bizcity.vn đã đăng nhập mới tạo được app. Không giới hạn số app (Q2), nhưng mỗi app gắn với một tài khoản để gỡ được khi bị báo vi phạm. Thanh vỏ luôn hiện "Ứng dụng do người dùng tạo · Báo vi phạm". Báo vi phạm thì khoá ngay, sao lưu rồi mới xử lý (R-DATA-1). Tên chứa `login`, `dang-nhap`, `admin`, `bizcity`, `ngan-hang`, `bank` bị từ chối. | Lừa đảo còn lại (giao diện giống bizcity.vn) được phát hiện và gỡ nhanh. |

- **Kiểm trước khi mở cho người ngoài (W004-12):** một trang thử đặt `document.cookie = "x=1; domain=.bizcity.vn"`, gọi `fetch` ra ngoài, đọc `document.cookie`, gọi `top.location = …`. Cả bốn đều phải thất bại, trên Chrome, Safari và Firefox, cả trong iframe lẫn khi mở thẳng `/__content/`. Còn một việc chưa đạt thì **không** bật đường web cho người ngoài.
- **Rủi ro còn lại chủ đã chấp nhận khi chọn Q1:** một trang giả trông giống bizcity.vn vẫn hiện dưới đúng tên miền thật, chỉ bị L3 và L5 hạn chế chứ không loại bỏ được. Nếu sau này thấy bị lạm dụng, đường lui là chuyển `/__content/` sang một miền riêng mà không phải đổi địa chỉ `<tên>.bizcity.vn` của người dùng.

## 5. Ba repo còn lại (đợt 2 và 3)

| Repo | "Dán link" nghĩa là | Bản web cần gì |
|---|---|---|
| excel-to-anything | link Google Sheets, OneDrive hoặc file `.xlsx` công khai | app OpenSilk chạy trên máy chủ, ở `<tên>.bizcity.vn` |
| screenshot-to-anything | link thư mục ảnh (Google Drive) hoặc ảnh dán thẳng vào chat | như trên |
| clone-everything | link tài liệu nghiệp vụ (Google Docs, trang Notion công khai, `.md`) | như trên |

- **Đợt 2:** cả ba nhận link và áp R-LINK-1, R-NOASK-1..3, R-PLAIN-1 cho đường **trên máy**. Không cần máy chủ mới.
- **Đợt 3:** cấp app OpenSilk trên máy chủ theo đúng đường của site kế toán: Site Manager gọi Provisioning API, không chạm PostgreSQL (bốn câu không thương lượng). Cần một hợp đồng mới `bizcity_app_provisioning@1` do open-silk làm chủ, mẫu theo `bizcity_site_provisioning@1` của open-ketoan. Đây là việc lớn, viết ADR riêng trước khi làm.

## 6. Việc

| Mã | Việc | Repo | Trạng thái |
|---|---|---|---|
| W004-1 | Chủ trả lời Q1–Q5 | — | ☑ 2026-12-11: Q1 bizcity.vn · Q2 không hạn mức · Q3–Q5 theo đề xuất <!-- [2026-12-11 07:36 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 Q3–Q5 — chủ đồng ý đề xuất --> |
| W004-2 | Kiểm wildcard DNS và chứng chỉ của `*.bizcity.vn` đã phủ tên mới. Dựng container html-host chỉ nghe ở 127.0.0.1. Đoạn chuyển trong `sunrise.php`. Không sửa Apache. | VPS, `ops/`, bizcity-web | ☐ |
| W004-3 | `html-to-anything host` + API quản trị + giới hạn kỹ thuật + báo động đĩa + test | html-to-anything | ☑ html-to-anything 0.3.0 `host` (cùng W005-4) <!-- [2026-12-11 08:10 PM Johnny Chu - Chu Hoàng Anh] PHASE-005 — W005-1 ◐ (hợp đồng 1.1.0 bizcity-platform#135, bộ thử ops/kiem-xuong), W005-4 xong (html-to-anything 0.3.0) --> |
| W004-4 | ~~Bảng `bizcity_html_apps`, REST `html-apps`, kiểm tên chung `apps/slug`~~ | bizcity-web | Đã chuyển: W005-2, W005-3, W005-5 (sổ ở nhà máy) |
| W004-5 | Trang vỏ ở `ms_site_not_found` + "Báo vi phạm" | bizcity-web | ☐ |
| W004-6 | Trang "Dán link" | bizcity-web | ☐ |
| W004-7 | `--web` (đăng nhập thiết bị, gửi link + `data.db`) | html-to-anything, bizcity-llm-router (cửa đăng nhập thiết bị) | ☐ |
| W004-8 | Connector claude.ai: `publish_html`, `list_my_apps`, OAuth | cell / MCP | ☐ |
| W004-9 | Chép luật §1 vào `AGENTS.md` / `SKILL.md` của 4 repo; bộ thử 3 lời nhắc §1.1 | 4 repo | ☐ (html-to-anything: có trong bản đầu) |
| W004-10 | Đợt 2: excel / screenshot / clone-everything nhận link (chạy trên máy) | 3 repo | ☐ |
| W004-11 | Đợt 3: ADR `bizcity_app_provisioning@1` | open-silk, open-setup | Đã chuyển: PHASE-005 §3 (một hợp đồng xưởng) |
| W004-12 | Thử cách ly §4 (bốn việc phải thất bại, ba trình duyệt). Chưa đạt thì không mở cho người ngoài. | html-to-anything (test trình duyệt) | ◐ Chrome + Edge đạt (bản trên máy 0.2.0, cả iframe lẫn mở thẳng); Safari, Firefox chưa thử. <!-- [2026-12-11 Johnny Chu - Chu Hoàng Anh] W004-13 — xong ở html-to-anything 0.2.0; W004-12 qua Chrome + Edge --> |
| W004-13 | Hợp đồng thêm `X-H2A-Token`, `sessionStorage` trong bộ nhớ, trang vỏ + `/__content/` có CSP sandbox. Làm ở bản trên máy trước, để bản trên máy và bản web chạy y hệt nhau. | html-to-anything | ☑ html-to-anything 0.2.0 (commit d001893) |

Thứ tự: W004-13 → W004-3 → W004-12 → (W004-2 ∥ W004-4) → W004-5 → (W004-6 ∥ W004-7 ∥ W004-8). W004-9 và W004-10 làm song song, không chờ máy chủ.

## 7. Câu hỏi của chủ (đã trả lời hết 2026-12-11)

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Miền nội dung (§4) dùng tên nào? | **Đã chốt 2026-12-11: `bizcity.vn`** (vỏ và nội dung cùng `<tên>.bizcity.vn`, cách ly theo §4 L1–L5). |
| Q2 | Hạn mức miễn phí, và có gắn với gói của `bizcity-llm-router` không? | **Đã chốt 2026-12-11: không hạn mức, cho chạy.** Không giới hạn số app hay dung lượng theo gói, không gắn `license_ledger`. Chỉ giữ giới hạn kỹ thuật của hợp đồng (§3.2: giá trị ≤ 5 MB, mỗi lần gửi ≤ 6 MB, ≤ 10.000 khoá mỗi phạm vi) và báo động đĩa. <!-- [2026-12-11 07:32 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 Q2 — chủ chốt không hạn mức --> |
| Q3 | Connector claude.ai đặt ở đâu? | **Đã chốt 2026-12-11 (theo đề xuất):** Dùng lại cầu MCP của cell (đã có `bizcity/v1/zalo-hub/mcp`), thêm hai công cụ. Không dựng máy chủ MCP thứ hai. |
| Q4 | Tên app HTML có chung không gian tên với web con và site kế toán không? | **Đã chốt 2026-12-11 (theo đề xuất):** Chung. Một `apps/slug` kiểm cả ba, để một tên chỉ trỏ tới một thứ. |
| Q5 | html-host chạy trên VPS chung hay máy riêng? | **Đã chốt 2026-12-11 (theo đề xuất):** VPS chung, trong container, giới hạn RAM và CPU. Tách máy khi số app vượt ngưỡng đo được. |
