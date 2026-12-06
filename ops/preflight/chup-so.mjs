#!/usr/bin/env node
// [2026-12-07 10:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 — chụp sổ lỗi (open-silk) cho từng truy vấn của bản đồ thao tác, ghim commit nguồn. Chỉ đọc open-silk, chỉ ghi so-loi.snapshot.json.
/** Dùng: node ops/preflight/chup-so.mjs --tu <thư-mục-open-silk> */
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const i = argv.indexOf('--tu');
if (i < 0 || !argv[i + 1]) { console.error('thiếu --tu <thư-mục-open-silk>'); process.exit(2); }
const src = path.resolve(argv[i + 1]);
const map = JSON.parse(readFileSync(path.join(HERE, 'thao-tac.json'), 'utf8'));
const git = (...a) => execFileSync('git', ['-C', src, ...a], { encoding: 'utf8' }).trim();
if (git('status', '--porcelain', '--', 'docs/LOI-DA-GAP.md', 'tools', 'docs/trust')) { console.error('open-silk có thay đổi chưa commit ở sổ / công cụ — không ghim được commit; dừng'); process.exit(2); }

const risk = new Map(); const queries = new Set();
for (const d of Object.values(map.operations)) for (const q of d.queries) { queries.add(q); if (d.risk === 'risky') risk.set(q, true); }
const out = { schema: 'opensetup_fl_preflight_snapshot@1', source_repo: 'open-silk', source_commit: git('rev-parse', 'HEAD'), captured_at: new Date().toISOString(), queries: {} };
for (const q of [...queries].sort()) {
  const args = ['tools/kiem-loi-da-gap.mjs', '--tra', q, ...(risk.get(q) ? ['--rui-ro'] : [])];
  let raw;
  try { raw = execFileSync('node', args, { cwd: src, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }); }
  catch (e) { raw = e.stdout; if (!raw) { console.error(`tra "${q}" lỗi — dừng, không ghi bản chụp một phần`); process.exit(2); } } // thoát 2 = bị chặn nhưng vẫn có JSON
  const j = JSON.parse(raw);
  if (j.search_status === 'unavailable' || (j.unresolved_blockers ?? []).some((b) => b.code === 'LEDGER_UNAVAILABLE')) { console.error(`sổ không đọc được khi tra "${q}" — dừng, không ghi bản chụp`); process.exit(2); }
  const blockers = new Set((j.unresolved_blockers ?? []).filter((b) => b.blocking && b.failureId).map((b) => b.failureId));
  out.queries[q] = {
    status: j.search_status, blocked: !!(j.gate && j.gate.blocked),
    cases: (j.matched_cases ?? []).map((c) => ({ failureId: c.failureId, evidenceState: c.evidenceState, blocking: blockers.has(c.failureId), summary: String(c.summary ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').slice(0, 160) })),
  };
}
writeFileSync(path.join(HERE, 'so-loi.snapshot.json'), JSON.stringify(out, null, 2) + '\n');
console.log(`đã chụp ${Object.keys(out.queries).length} truy vấn từ open-silk ${out.source_commit.slice(0, 8)}`);
