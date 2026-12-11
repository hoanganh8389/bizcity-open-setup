# Kiểm xưởng
<!-- [2026-12-11 08:10 PM Johnny Chu - Chu Hoàng Anh] W005-1 — bộ thử hợp đồng xưởng -->

Một lệnh kiểm một xưởng (Open Kế Toán, OpenVibe, Kiot, Cake…) có làm đúng hợp đồng `bizcity_site_provisioning@1` không, để nhà máy (Site Manager) gọi được. Bản chủ hợp đồng: bizcity-platform `docs/standard/BIZCITY-SITE-PROVISIONING-v1.md` (1.1.0, §9 nhiều xưởng). Thiết kế: [PHASE-005](../../docs/phases/PHASE-005-OPENVIBE-NHA-MAY-CHUNG/README.md).

```bash
# chỉ đọc (an toàn với xưởng thật): health, lỗi xác thực, thiếu Idempotency-Key, danh sách, con trỏ sai, 404
PROVISION_KEY=<khoá> node ops/kiem-xuong/kiem-xuong.mjs --url http://127.0.0.1:4401

# có ghi: tạo MỘT site thử kx<giờ>, gửi lại cùng Idempotency-Key, trùng tên, khoá / mở, sao lưu, export (nếu khai), khoá + xoá
PROVISION_KEY=<khoá> node ops/kiem-xuong/kiem-xuong.mjs --url http://127.0.0.1:4401 --write \
  --root-domain bizcity.vn --input '{"source":{"html":"<title>t</title>"}}'
```

- `--write` chỉ chạy vào xưởng thử. Chạy vào xưởng thật phải có người vận hành đồng ý: site thử bị xoá mềm, bản sao lưu còn lại theo luật của xưởng.
- `--input` là `productInput` của sản phẩm (OpenVibe cần `source`). Open Kế Toán không cần.
- Mã thoát: 0 đạt hết, 1 có điều không đạt, 2 sai cách gọi. Không cần cài gì (Node ≥ 20).

| Xưởng | Lần chạy | Kết quả |
|---|---|---|
| OpenVibe (html-to-anything 0.3.0 `host`, máy dev) | 2026-12-11, có `--write` | ĐẠT 14/14 |
| Open Kế Toán | chưa chạy | — |
