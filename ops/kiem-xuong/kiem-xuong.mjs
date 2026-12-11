#!/usr/bin/env node
// [2026-12-11 08:10 PM Johnny Chu - Chu Hoàng Anh] W005-1 — bộ thử hợp đồng xưởng: một lệnh kiểm mọi xưởng (Open Kế Toán, OpenVibe, Kiot, Cake…) theo bizcity_site_provisioning@1 (1.1.0 §9)
//
// Kiểm một xưởng có làm đúng hợp đồng bizcity_site_provisioning@1 (bản chủ: bizcity-platform
// docs/standard/BIZCITY-SITE-PROVISIONING-v1.md, §9 nhiều xưởng) để nhà máy (Site Manager) gọi được.
//
//   PROVISION_KEY=<khoá> node ops/kiem-xuong/kiem-xuong.mjs --url http://127.0.0.1:4401 \
//       [--write --root-domain bizcity.vn --input '{"source":{"html":"<title>t</title>"}}']
//
// Mặc định chỉ đọc (health, danh sách, lỗi xác thực, thiếu Idempotency-Key, con trỏ sai).
// --write tạo MỘT site thử tên kx<giờ>, rồi khoá, mở, sao lưu, khoá, xoá nó. Chỉ chạy vào xưởng thử,
// hoặc xưởng thật khi người vận hành đồng ý: site thử bị xoá mềm, bản sao lưu còn lại theo luật của xưởng.
// Không cần cài gì (Node ≥ 20). Mã thoát 0 = đạt hết, 1 = có điều không đạt, 2 = sai cách gọi.
import { parseArgs } from 'node:util';

const { values: o } = parseArgs({
  options: {
    url: { type: 'string' }, write: { type: 'boolean' }, 'root-domain': { type: 'string' },
    input: { type: 'string' }, timeout: { type: 'string' }, help: { type: 'boolean', short: 'h' },
  },
});
const KEY = process.env.PROVISION_KEY;
if (o.help || !o.url || !KEY) {
  console.log('Dùng: PROVISION_KEY=<khoá> node ops/kiem-xuong/kiem-xuong.mjs --url <gốc xưởng> [--write --root-domain <miền> --input <productInput JSON>]');
  process.exit(o.help ? 0 : 2);
}
const BASE = o.url.replace(/\/+$/, '') + '/_sites/v1';
const TIMEOUT = Number(o.timeout ?? 120) * 1000;
let input = null;
if (o.input) { try { input = JSON.parse(o.input); } catch { console.error('--input phải là JSON'); process.exit(2); } }

let fails = 0;
const ok = (name) => console.log(`  ✔ ${name}`);
const bad = (name, why) => { fails++; console.log(`  ✖ ${name}\n      ${why}`); };
async function check(name, fn) {
  try { const r = await fn(); if (r === false) return; ok(name); } catch (e) { bad(name, e.message); }
}
function expect(cond, why) { if (!cond) throw new Error(why); }

let n = 0;
async function call(method, path, { body, key = KEY, idem = method === 'GET' ? null : `kx-${Date.now()}-${++n}` } = {}) {
  const headers = { accept: 'application/json' };
  if (key !== null) headers.authorization = `Bearer ${key}`;
  if (idem) headers['idempotency-key'] = idem;
  if (body !== undefined) headers['content-type'] = 'application/json';
  const res = await fetch(BASE + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
  const text = await res.text();
  let json = null;
  try { json = JSON.parse(text); } catch { /* không phải JSON */ }
  return { status: res.status, json, text };
}
const isError = (r, status, code) => r.status === status && r.json?.ok === false && r.json?.error?.code === code && typeof r.json.error.message === 'string';
async function waitJob(jobId) {
  const end = Date.now() + TIMEOUT;
  while (Date.now() < end) {
    const r = await call('GET', `/jobs/${encodeURIComponent(jobId)}`);
    expect(r.status === 200, `GET /jobs/${jobId} → ${r.status}`);
    expect(['queued', 'running', 'done', 'failed'].includes(r.json.status), `status việc lạ: ${r.json.status}`);
    expect(Array.isArray(r.json.steps), 'Job thiếu steps');
    if (r.json.status === 'done' || r.json.status === 'failed') return r.json;
    await new Promise((x) => setTimeout(x, 500));
  }
  throw new Error(`việc ${jobId} chưa xong sau ${TIMEOUT / 1000} giây`);
}

console.log(`Kiểm xưởng ${BASE}`);
let caps = null;
await check('health: contract bizcity_site_provisioning@1, sites, attention; capabilities là mảng nếu có', async () => {
  const r = await call('GET', '/health');
  expect(r.status === 200, `HTTP ${r.status}`);
  expect(r.json.contract === 'bizcity_site_provisioning@1', `contract = ${r.json.contract}`);
  expect(r.json.sites && typeof r.json.sites === 'object', 'thiếu sites');
  expect(r.json.attention && typeof r.json.attention === 'object', 'thiếu attention');
  expect(r.json.capabilities === undefined || Array.isArray(r.json.capabilities), 'capabilities không phải mảng');
  caps = r.json.capabilities ?? ['owner.reset-password', 'domains', 'restore'];
  console.log(`      appVersion ${r.json.appVersion}; capabilities ${r.json.capabilities ? JSON.stringify(r.json.capabilities) : '(không khai: đủ lệnh 1.0.0)'}`);
});
await check('không khoá / sai khoá → 401 PROVISION_KEY_INVALID, khuôn lỗi { ok:false, error:{ code, message, requestId } }', async () => {
  const a = await call('GET', '/health', { key: null });
  const b = await call('GET', '/health', { key: 'sai-khoa-' + Date.now() });
  expect(isError(a, 401, 'PROVISION_KEY_INVALID'), `không khoá → ${a.status} ${a.text.slice(0, 120)}`);
  expect(isError(b, 401, 'PROVISION_KEY_INVALID'), `sai khoá → ${b.status} ${b.text.slice(0, 120)}`);
  expect(typeof a.json.error.requestId === 'string', 'thiếu requestId');
});
await check('lệnh ghi thiếu Idempotency-Key → 400 IDEMPOTENCY_KEY_REQUIRED', async () => {
  const r = await call('POST', '/sites', { body: {}, idem: null });
  expect(isError(r, 400, 'IDEMPOTENCY_KEY_REQUIRED'), `${r.status} ${r.text.slice(0, 120)}`);
});
await check('GET /sites: { items, next }, Site có siteId, slug, status, domains', async () => {
  const r = await call('GET', '/sites?limit=5');
  expect(r.status === 200 && Array.isArray(r.json.items) && 'next' in r.json, `${r.status} ${r.text.slice(0, 120)}`);
  for (const s of r.json.items) expect(s.siteId && s.slug && s.status && Array.isArray(s.domains), `Site thiếu trường: ${JSON.stringify(s).slice(0, 120)}`);
});
await check('con trỏ sai → 400 CURSOR_INVALID', async () => {
  const r = await call('GET', '/sites?cursor=khong-phai-con-tro');
  expect(isError(r, 400, 'CURSOR_INVALID'), `${r.status} ${r.text.slice(0, 120)}`);
});
await check('site không có → 404 SITE_NOT_FOUND; việc không có → 404 JOB_NOT_FOUND', async () => {
  const a = await call('GET', '/sites/khong-co-site-nay');
  const b = await call('GET', '/jobs/khong-co-viec-nay');
  expect(isError(a, 404, 'SITE_NOT_FOUND'), `site: ${a.status} ${a.text.slice(0, 100)}`);
  expect(isError(b, 404, 'JOB_NOT_FOUND'), `việc: ${b.status} ${b.text.slice(0, 100)}`);
});

if (o.write) {
  const root = o['root-domain'];
  if (!root) { console.error('--write cần --root-domain'); process.exit(2); }
  const slug = `kx${Date.now().toString(36)}`;
  const body = { slug, domain: `${slug}.${root}`, displayName: 'Kiểm xưởng', owner: { email: `kiem-xuong+${slug}@bizcity.vn`, name: 'Kiểm xưởng' }, externalRef: `kiem-xuong:${slug}` };
  if (input) body.productInput = input;
  let siteId = null;
  const idem = `kx-create-${slug}`;
  console.log(`  — ghi: tạo site thử ${body.domain}`);
  await check('POST /sites → 202 { jobId, siteId }; gửi lại cùng Idempotency-Key → đúng việc cũ', async () => {
    const a = await call('POST', '/sites', { body, idem });
    expect(a.status === 202 && a.json.jobId && a.json.siteId, `${a.status} ${a.text.slice(0, 160)}`);
    const b = await call('POST', '/sites', { body, idem });
    expect(b.status === 202 && b.json.jobId === a.json.jobId && b.json.siteId === a.json.siteId, `gửi lại: ${b.status} ${b.text.slice(0, 160)}`);
    siteId = a.json.siteId;
    const c = await call('POST', '/sites', { body: { ...body, displayName: 'Khác' }, idem });
    expect(isError(c, 422, 'IDEMPOTENCY_KEY_REUSED'), `cùng khoá, thân khác: ${c.status} ${c.text.slice(0, 120)}`);
    const j = await waitJob(a.json.jobId);
    expect(j.status === 'done', `việc provision ${j.status}: ${JSON.stringify(j.error)}`);
  });
  if (siteId) {
    await check('trùng tên → 409 SITE_SLUG_TAKEN', async () => {
      const r = await call('POST', '/sites', { body: { ...body, domain: `${slug}x.${root}` } });
      expect(isError(r, 409, 'SITE_SLUG_TAKEN'), `${r.status} ${r.text.slice(0, 120)}`);
    });
    await check('GET /sites/{id}: active, domain chính đúng, externalRef giữ nguyên văn', async () => {
      const r = await call('GET', `/sites/${siteId}`);
      expect(r.status === 200 && r.json.status === 'active', `${r.status} status=${r.json?.status}`);
      expect(r.json.domains.some((d) => d.primary && d.domain === body.domain), `domains ${JSON.stringify(r.json.domains)}`);
      expect(r.json.externalRef === body.externalRef, `externalRef ${r.json.externalRef}`);
    });
    const lifecycle = async (path, method = 'POST', b = {}) => {
      const r = await call(method, path, method === 'DELETE' ? {} : { body: b });
      expect(r.status === 202 && r.json.jobId, `${method} ${path} → ${r.status} ${r.text.slice(0, 160)}`);
      const j = await waitJob(r.json.jobId);
      expect(j.status === 'done', `${method} ${path}: việc ${j.status} ${JSON.stringify(j.error)}`);
    };
    await check('xoá khi chưa khoá → 409 SITE_NOT_SUSPENDED', async () => {
      const r = await call('DELETE', `/sites/${siteId}`);
      expect(isError(r, 409, 'SITE_NOT_SUSPENDED'), `${r.status} ${r.text.slice(0, 120)}`);
    });
    await check('khoá → suspended; mở lại → active', async () => {
      await lifecycle(`/sites/${siteId}/suspend`);
      expect((await call('GET', `/sites/${siteId}`)).json.status === 'suspended', 'không thành suspended');
      await lifecycle(`/sites/${siteId}/resume`);
      expect((await call('GET', `/sites/${siteId}`)).json.status === 'active', 'không về active');
    });
    await check('sao lưu → có trong GET /backups; lastBackupAt được ghi', async () => {
      await lifecycle(`/sites/${siteId}/backups`);
      const b = await call('GET', `/sites/${siteId}/backups`);
      expect(b.status === 200 && b.json.items.length >= 1 && b.json.items[0].backupId, `${b.status} ${b.text.slice(0, 120)}`);
      expect((await call('GET', `/sites/${siteId}`)).json.lastBackupAt, 'thiếu lastBackupAt');
    });
    if (caps?.includes('export')) {
      await check('export (khai trong capabilities) → 200 { siteId, data }', async () => {
        const r = await call('GET', `/sites/${siteId}/export`);
        expect(r.status === 200 && r.json.siteId === siteId && 'data' in r.json, `${r.status} ${r.text.slice(0, 120)}`);
      });
    }
    await check('khoá rồi xoá → deleted (xoá mềm, purgeAfter)', async () => {
      await lifecycle(`/sites/${siteId}/suspend`);
      await lifecycle(`/sites/${siteId}`, 'DELETE');
      const s = (await call('GET', `/sites/${siteId}`)).json;
      expect(s.status === 'deleted', `status ${s.status}`);
    });
  }
}

console.log(fails ? `\nKHÔNG ĐẠT: ${fails} điều` : '\nĐẠT');
process.exit(fails ? 1 : 0);
