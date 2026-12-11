# W005-8 — Kế hoạch đưa OpenVibe lên VPS
<!-- [2026-12-11 10:36 PM Johnny Chu - Chu Hoàng Anh] W005-8 — kế hoạch triển khai, chờ chủ duyệt; chưa chạy lệnh nào trên máy thật -->

> **Trạng thái:** bản nháp chờ chủ duyệt. Chưa có lệnh nào chạy trên máy thật.
> **Máy:** VPS aaPanel `root@157.10.53.169`, web server OpenLiteSpeed, mã site ở `/www/wwwroot/<tên>` ([DUA-LEN-VPS.md](../../van-hanh/DUA-LEN-VPS.md) đầu trang). Máy cũ (cPanel, `/opt/...`) đã mất từ 2026-12-04: mọi đường dẫn dưới đây phải được bước 0 xác nhận trước.
> **Mục tiêu:** OpenVibe chạy thật ở `https://<tên>.bizcity.vn`, **chỉ đội nội bộ dùng thử**. Mở cho người ngoài là một bước riêng ở cuối (cổng G).

## Bước nào làm gì

| Bước | Việc | Chạm vào | Ảnh hưởng khách đang dùng | Lùi |
|---|---|---|---|---|
| P | PR nhỏ: công tắc `BIZCITY_VIBE_OPEN` (thẻ + REST chỉ cho quản trị mạng tới khi bật) | bizcity-web | Không | Không cần |
| 0 | Kiểm máy, **chỉ đọc** | Không sửa gì | Không | — |
| 1 | Site Manager lên mã W005-2/3, `migrate` | Cụm Frappe | **Có**: Kế Toán dùng thử tạm dừng vài phút | Bản sao lưu DB + image cũ |
| 2 | Container html-host | Docker (container mới) | Không | `docker rm -f html-host` |
| 3 | Dòng `vibe` trong Bizcity Product + bộ thử hợp đồng | Site Manager | Không | Tắt dòng `vibe` |
| 4 | WordPress: kéo bizcity-web, `wp-config.php`, `sunrise.php`, trang `/dan-link/` | WordPress mạng | Thấp (sunrise chạy mọi request) | Xoá dòng `BIZCITY_VIBE_HOST_URL` |
| 5 | Chạy thử một app thật (nội bộ) | — | Không | — |
| G | Cổng mở cho người ngoài | — | — | — |

## P. Trước khi lên máy: công tắc mở cho người ngoài

Hiện tại, kéo bizcity-web mới về là thẻ "✨ OpenVibe" hiện cho mọi người, và mọi tài khoản đã đăng nhập gọi được `apps/vibe/start`. Điều đó trái cổng W004-12 (chưa thử Safari, Firefox). PR nhỏ trong bizcity-web:

- `BIZCITY_VIBE_OPEN` (wp-config) chưa bật ⇒ thẻ thứ 6 và trang `/dan-link/` chỉ hiện với quản trị mạng; `apps/vibe/*` trả 403 cho người khác.
- Bật ở cổng G.

## 0. Kiểm máy (chỉ đọc)

Chạy từng khối, chép kết quả vào bảng cuối mục này. **Không có lệnh sửa nào ở bước 0.**

```bash
ssh root@157.10.53.169
uname -a; df -h /www /var/lib/docker; free -m
docker ps --format '{{.Names}}\t{{.Image}}\t{{.Ports}}'          # có cụm Frappe (open.bizcity.vn) không? tên project / compose ở đâu?
docker network ls
curl -s -o /dev/null -w '%{http_code}\n' https://open.bizcity.vn/api/method/ping
WP=/www/wwwroot/huongnguyen.vibeyeu.com.vn
ls -la $WP/wp-content/sunrise.php; grep -n "SUNRISE\|BIZCITY_" $WP/wp-config.php | sed 's/TOKEN.*/TOKEN …/'
git -C $WP/wp-content/mu-plugins/bizcity-web log --oneline -1 2>&1   # là bản git? đang ở commit nào?
php -m | grep -i -E '^curl|mysqli'; php -v | head -1
curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n' https://khongcoapp123.bizcity.vn/   # tên con chưa có: TLS phủ *.bizcity.vn? về WordPress?
openssl s_client -connect 157.10.53.169:443 -servername khongcoapp123.bizcity.vn </dev/null 2>/dev/null | openssl x509 -noout -subject -ext subjectAltName
```

| Câu hỏi | Cần | Kết quả |
|---|---|---|
| Site Manager `open.bizcity.vn` chạy trên máy mới? | `ping` 200 | |
| Compose của cụm Frappe ở đâu, project tên gì? | đường dẫn `.yaml` | |
| DNS + chứng chỉ phủ `*.bizcity.vn` | SAN có `*.bizcity.vn`, hoặc Cloudflare proxied | |
| `<tên lạ>.bizcity.vn` hiện vào WordPress (vhost wildcard của OpenLiteSpeed) | 200/302 từ WordPress | |
| `sunrise.php` có, `SUNRISE` bật | có | |
| bizcity-web trên máy là bản git | commit | |
| PHP có `curl` + `mysqli` | có | |
| Đĩa trống | ≥ 10 GB | |

**Dừng và báo chủ** nếu Site Manager chưa chạy trên máy mới (khi đó phải dựng lại cụm Frappe theo DUA-LEN-VPS.md §2–§3 trước, ngoài phạm vi W005-8), hoặc `*.bizcity.vn` chưa có chứng chỉ.

## 1. Site Manager lên mã W005-2/3

Mã open-setup đã có `Bizcity Product`, cột `product` / `product_input` / `source`, patch `v0_2.product_catalog` (thử trên bench v15.125.0: 21/21). Làm vào giờ vắng; báo trước người đang dùng thử Kế Toán.

```bash
cd <thư mục open-setup trên máy>; git pull; SHA=$(git rev-parse --short HEAD)
TAG=bizcity/site-manager:v15.125.0-$SHA
docker build -f ops/site-manager/Containerfile --build-arg ERPNEXT_VERSION=v15.125.0 -t $TAG .
DC="docker compose -p <project> -f <erp.yaml>"
$DC exec backend bench --site open.bizcity.vn backup --with-files          # sao lưu trước
cp -f <erp.yaml> <erp.yaml>.bak-$(date +%Y%m%d%H%M); sed -i "s#bizcity/site-manager:[^ ]*#$TAG#g" <erp.yaml>
$DC up -d --pull never
$DC exec backend bench --site open.bizcity.vn migrate
```

**Kiểm:** `Bizcity Product` có dòng `ketoan` (URL + khoá chép từ Settings); `sites_of` của một khách Kế Toán cũ vẫn trả site có `product: ketoan`; tạo thử một site Kế Toán ở trang dùng thử (riêng tư) vẫn chạy.
**Lùi:** `cp <erp.yaml>.bak-… <erp.yaml> && $DC up -d --pull never`; DB: `bench --site open.bizcity.vn restore <bản sao lưu>` (patch chỉ thêm cột và dòng, không xoá).
**Không chạy** `ops/site-manager/thu_nha_may.py` trên máy thật.

## 2. Container html-host

Chạy bằng mã đã gắn thẻ ở git (commit `f3ea80b`, 0.3.0), không chờ npm (npm 0.3.0 vẫn chờ OTP của chủ).

```bash
git clone https://github.com/hoanganh8389/html-to-anything /www/html-host-src && git -C /www/html-host-src checkout f3ea80b
mkdir -p /www/html-apps
KEY=$(openssl rand -base64 36); echo "html-host provision key: $KEY" >> /root/frappe-sites.txt   # không dán khoá vào chat
docker run -d --name html-host --restart unless-stopped --memory 512m --cpus 1 \
  -v /www/html-host-src:/app:ro -v /www/html-apps:/data -e H2A_PROVISION_KEY="$KEY" \
  -p 127.0.0.1:4400:4400 node:22-alpine \
  node /app/bin/html-to-anything.mjs host --root /data --domains bizcity.vn --bind 0.0.0.0
docker network connect <mạng của cụm Frappe> html-host     # Site Manager gọi http://html-host:4401, cổng quản trị không ra máy
```

- html-host cần Node ≥ 22.13 (`node:sqlite`): kiểm `docker run --rm node:22-alpine node -v` trước.
- Cổng app `4400` chỉ mở ở `127.0.0.1` (sunrise gọi); cổng quản trị `4401` không mở ra máy, chỉ trong mạng Docker của Site Manager.
- `/www/html-apps` chứa sổ + app + bản sao lưu: đưa vào lịch sao lưu của máy.

**Kiểm:** `curl -s -H 'Host: khongco.bizcity.vn' http://127.0.0.1:4400/` → trang "Không có ứng dụng ở địa chỉ này"; trong container backend của Frappe: `curl -s http://html-host:4401/_sites/v1/health -H "Authorization: Bearer $KEY"` → JSON có `"contract":"bizcity_site_provisioning@1"`, `"appVersion":"0.3.0"`, `"capabilities":["export"]`, `"disk":{… "low":false}`.
**Lùi:** `docker rm -f html-host` (chưa có app nào).

## 3. Dòng `vibe` + bộ thử hợp đồng

`https://open.bizcity.vn/app/bizcity-product/new`: khoá `vibe`, tên `OpenVibe`, `provisioning_url` = `http://html-host:4401`, khoá = `$KEY`, tên miền gốc `bizcity.vn`, bật.

Bộ thử hợp đồng ([ops/kiem-xuong](../../../ops/kiem-xuong/README.md)) chạy **trong mạng Docker** của Site Manager:
- không `--write`: `/health` và đọc — chạy ngay;
- có `--write` (tạo, khoá, sao lưu, xoá một site thử): **cần chủ đồng ý**. html-host lúc này còn rỗng, chưa có app của ai, nên đây là lúc an toàn nhất để chạy.

**Lùi:** bỏ tick "bật" ở dòng `vibe` ⇒ `apps/vibe/start` trả `NOT_READY`.

## 4. WordPress

```bash
WP=/www/wwwroot/huongnguyen.vibeyeu.com.vn
git -C $WP/wp-content/mu-plugins/bizcity-web pull                  # main ≥ b7e372d + PR P
cp -a $WP/wp-content/sunrise.php $WP/wp-content/sunrise.php.bak-$(date +%Y%m%d%H%M)
cp -a $WP/wp-config.php $WP/wp-config.php.bak-$(date +%Y%m%d%H%M)
```

`wp-config.php` (thêm; `BIZCITY_OPEN_SETUP_*` đã có từ luồng Kế Toán):

```php
define( 'BIZCITY_APPS_DRIVER', 'open-setup' );
define( 'BIZCITY_VIBE_ROOT', 'bizcity.vn' );
define( 'BIZCITY_VIBE_HOST_URL', 'http://127.0.0.1:4400' );   // công tắc chuyển; xoá dòng này = tắt ngay
// BIZCITY_VIBE_OPEN: chưa đặt (cổng G)
```

`sunrise.php`: dán đoạn trong bizcity-web `include/apps-factory/README.md` ngay sau `@mysqli_set_charset(...)`, rồi `php -l $WP/wp-content/sunrise.php`.

Trang: trên blog `bizcity.vn`, tạo trang `dan-link` chứa `[bizcity_dan_link]` (wp-admin, hoặc `wp post create --url=bizcity.vn ...`).

**Kiểm ngay sau khi dán sunrise:** `https://bizcity.vn/`, `https://vibeyeu.vn/`, một blog con có thật, một tên miền ánh xạ có thật vẫn mở như cũ; `https://khongcoapp123.bizcity.vn/` ra trang 404 của html-host.
**Lùi:** xoá dòng `BIZCITY_VIBE_HOST_URL` (tắt chuyển, không cần sửa sunrise), hoặc chép lại `sunrise.php.bak-…`.

## 5. Chạy thử một app thật (nội bộ)

Bằng tài khoản quản trị mạng:

1. Mở `https://bizcity.vn/dan-link/`, dán link một artifact công khai trên claude.ai, bấm **Tạo** ⇒ màn xong, link `https://<tên>.bizcity.vn`.
2. Mở link trên điện thoại (4G, không đăng nhập): app chạy, ghi dữ liệu, tải lại còn.
3. Gửi link cho người thứ hai: thấy dữ liệu chung, không thấy dữ liệu riêng.
4. Trang một cửa `?sp=vibe`: thẻ thứ 6 hiện với quản trị mạng, **không hiện** với tài khoản thường (công tắc P).
5. Theo dõi 24 giờ: `docker logs html-host`, nhật ký PHP (`[bizcity-web][vibe]`, `[bizcity-web][apps]`), đĩa `/www/html-apps`.

Ghi kết quả vào W005-8 trong README PHASE-005.

## G. Cổng mở cho người ngoài

Bật `BIZCITY_VIBE_OPEN` chỉ khi đủ:

- [ ] W004-12: thử cách ly đạt trên Safari và Firefox (Chrome, Edge đã đạt)
- [ ] Bước 5 chạy 24 giờ không lỗi
- [ ] `/www/html-apps` nằm trong lịch sao lưu; có báo động đĩa
- [ ] Trang "Báo vi phạm" (`https://bizcity.vn/bao-vi-pham/`, liên kết trên mọi app) có thật
- [ ] Chủ đồng ý

## Chủ cần quyết

1. Duyệt kế hoạch này, và cho làm PR P (công tắc `BIZCITY_VIBE_OPEN`).
2. Ai chạy lệnh trên máy: chủ chạy theo sổ này, hay cho phép truy cập SSH.
3. Giờ làm bước 1 (Kế Toán dùng thử tạm dừng vài phút).
4. Chạy bộ thử hợp đồng có `--write` vào html-host thật ở bước 3 (lúc còn rỗng).
