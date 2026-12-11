# PHASE-004 — Dán một link, có ngay bản web ở `<tên>.bizcity.vn`
<!-- [2026-12-11 05:55 PM Johnny Chu - Chu Hoàng Anh] PHASE-004 — khởi tạo: bốn repo "to anything" nhận một link, chạy ngay không hỏi; trả lời "chạy web" ⇒ tạo luôn bản online dưới *.bizcity.vn -->

> **Trạng thái:** Đề xuất, chưa có mã phía máy chủ · **Ngày:** 2026-12-11 · **Người duyệt:** Johnny Chu (Chu Hoàng Anh)
> **Repo liên quan:** `html-to-anything` (mới), `excel-to-anything`, `screenshot-to-anything`, `clone-everything`, `bizcity-web` (mu-plugin trên bizcity.vn), `bizcity-llm-router`, cell / MCP.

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
                                                              │  sổ app (DB global): tên, chủ, hạn mức, trạng thái
                                                              │  máy chủ gọi máy chủ — khoá ở wp-config, không ra trình duyệt
                                                              ▼
                                         html-host (container Node = html-to-anything chế độ host)
                                         /opt/html-apps/<tên>/{app.html|app.jsx, artifact.json, data.db}
                                                              ▲
 Khách mở https://<tên>.bizcity.vn                            │ proxy của *.<miền-nội-dung>
   └─ WordPress (bizcity-web, hook ms_site_not_found) trả TRANG VỎ:
        thanh tên app · "Ứng dụng do người dùng tạo · Báo vi phạm"
        └─ <iframe src="https://<tên>.<miền-nội-dung>/?k=…"> ─────┘
```

### 3.1 Thành phần và việc mới

| Thành phần | Repo | Việc |
|---|---|---|
| **html-host** | html-to-anything | Lệnh `html-to-anything host --root /opt/html-apps`: một tiến trình phục vụ nhiều app theo tên máy (`Host`), dùng đúng mã máy chủ và shim đã kiểm ở bản trên máy. API quản trị chỉ nghe ở 127.0.0.1, dùng khoá máy chủ: `create`, `update`, `archive`, `export`. Có hạn mức trang / dữ liệu. Không ghi header `Cookie` vào nhật ký. |
| **Sổ app + REST** | bizcity-web | Bảng global `bizcity_html_apps` (tên, `user_id` chủ, nguồn, trạng thái, ngày tạo, ngày dùng cuối). `POST bizcity-web/v1/html-apps {link \| html, name?, data?}` trả `{url, share_url}`. Kiểm tên dùng chung `apps/slug` (một không gian tên với web con). Gọi html-host. |
| **Trang vỏ** | bizcity-web | Ở hook `ms_site_not_found`: tên máy là app HTML đã đăng ký thì in trang vỏ (không nạp theme, không nạp WordPress đầy đủ), ngược lại để luồng cũ. Trang vỏ không đặt cookie. |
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

### 3.3 Dữ liệu

- Mỗi app một file SQLite. Sao lưu hằng ngày theo lịch sao lưu của VPS. Chủ app tải được bản JSON (`export`).
- **R-DATA-1 áp dụng nguyên văn:** khoá trước, sao lưu trước, xoá sau. App lâu không dùng (đề xuất 180 ngày) thì **lưu trữ**, không xoá.
- Dữ liệu của người xem thuộc chủ app. bizcity.vn chỉ giữ hộ, không đọc, không dùng.

### 3.4 Connector trên claude.ai

Người dùng claude.ai thêm connector **BizCity** một lần: bấm **Thêm**, đăng nhập bizcity.vn, bấm **Đồng ý**. Từ đó, câu nào khớp R-NOASK-2 sẽ dẫn tới `publish_html`. Skill "html-to-anything" (tải lên claude.ai) mang luật §1 để AI không hỏi.

## 4. An toàn: vì sao không chạy HTML của khách thẳng trên `*.bizcity.vn`

1. **Cookie dùng chung.** `COOKIE_DOMAIN` là `.bizcity.vn`. Script của khách chạy ở `<tên>.bizcity.vn` có thể **đặt** cookie cho cả `.bizcity.vn` (gọi là cookie tossing), làm hỏng hoặc ép phiên đăng nhập của hub và mọi web con. Trình duyệt cũng gửi cookie đăng nhập WordPress của người xem tới máy chủ của app.
2. **Lừa đảo dưới tên mình.** Ai cũng tạo được một trang "Đăng nhập bizcity.vn" giả mang đúng tên miền của BizCity.

**Cách làm** giống claude.ai ↔ claudeusercontent.com, GitHub ↔ githubusercontent.com:

- Địa chỉ người dùng thấy và gửi đi vẫn là **`<tên>.bizcity.vn`**. Đó là trang vỏ do ta viết, không chạy mã của khách.
- Mã của khách chạy trong `<iframe sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-modals allow-downloads">` từ **một tên miền đăng ký riêng** `*.<miền-nội-dung>`. `allow-same-origin` an toàn vì đó là tên miền khác hẳn: không chung cookie, không chung `localStorage` với bizcity.vn.
- Chỉ tài khoản bizcity.vn đã đăng nhập mới tạo được app. Có hạn mức (Q2). Trang vỏ luôn có dòng "Ứng dụng do người dùng tạo · Báo vi phạm". Báo vi phạm thì khoá ngay, sao lưu rồi mới xử lý (R-DATA-1).
- Chừng nào chưa có miền nội dung, **không** bật đường web cho người ngoài. Chỉ thử nội bộ.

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
| W004-1 | Chủ trả lời Q1–Q5 | — | ☐ |
| W004-2 | Mua và trỏ `*.<miền-nội-dung>` (wildcard DNS + chứng chỉ wildcard) tới VPS; proxy tới html-host. Không `restartsrv_httpd` khi `httpd -t` chưa đạt | VPS, `ops/` | ☐ |
| W004-3 | `html-to-anything host` + API quản trị + hạn mức + test | html-to-anything | ☐ |
| W004-4 | Bảng `bizcity_html_apps`, REST `html-apps`, kiểm tên chung `apps/slug` | bizcity-web | ☐ |
| W004-5 | Trang vỏ ở `ms_site_not_found` + "Báo vi phạm" | bizcity-web | ☐ |
| W004-6 | Trang "Dán link" | bizcity-web | ☐ |
| W004-7 | `--web` (đăng nhập thiết bị, gửi link + `data.db`) | html-to-anything, bizcity-llm-router (cửa đăng nhập thiết bị) | ☐ |
| W004-8 | Connector claude.ai: `publish_html`, `list_my_apps`, OAuth | cell / MCP | ☐ |
| W004-9 | Chép luật §1 vào `AGENTS.md` / `SKILL.md` của 4 repo; bộ thử 3 lời nhắc §1.1 | 4 repo | ☐ (html-to-anything: có trong bản đầu) |
| W004-10 | Đợt 2: excel / screenshot / clone-everything nhận link (chạy trên máy) | 3 repo | ☐ |
| W004-11 | Đợt 3: ADR `bizcity_app_provisioning@1` | open-silk, open-setup | ☐ |

Thứ tự: W004-1 → (W004-2 ∥ W004-3) → W004-4 → W004-5 → (W004-6 ∥ W004-7 ∥ W004-8). W004-9 và W004-10 làm song song, không chờ máy chủ.

## 7. Câu hỏi chờ chủ

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Miền nội dung (§4) dùng tên nào? | Mua một tên riêng, chỉ dùng cho nội dung của khách. Không dùng miền con của bizcity.vn. |
| Q2 | Hạn mức miễn phí, và có gắn với gói của `bizcity-llm-router` không? | Miễn phí: 3 app, trang ≤ 2 MB, dữ liệu ≤ 50 MB mỗi app. Gói trả phí nâng hạn mức theo sổ `license_ledger`. |
| Q3 | Connector claude.ai đặt ở đâu? | Dùng lại cầu MCP của cell (đã có `bizcity/v1/zalo-hub/mcp`), thêm hai công cụ. Không dựng máy chủ MCP thứ hai. |
| Q4 | Tên app HTML có chung không gian tên với web con và site kế toán không? | Chung. Một `apps/slug` kiểm cả ba, để một tên chỉ trỏ tới một thứ. |
| Q5 | html-host chạy trên VPS chung hay máy riêng? | VPS chung, trong container, giới hạn RAM và CPU. Tách máy khi số app vượt ngưỡng đo được. |
