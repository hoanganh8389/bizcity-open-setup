#!/usr/bin/env node
// [2026-12-07 10:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 — preflight thiết lập: tra bản chụp sổ lỗi theo thao tác + kiểm khối AGENTS failure-ledger. Không sửa gì, không gọi mạng.
/**
 * Dùng: node ops/preflight/preflight.mjs <thao-tac> [--goc <thư-mục-repo>] [--json]
 * Thoát: 0 = pass / warn (warn in cảnh báo, KHÔNG phải đạt) · 2 = fail (chặn, không có cờ miễn) hoặc thao tác lạ.
 * Chữ lấy từ bản chụp là dữ liệu không tin cậy: chỉ in sau khi làm sạch, không chạy, không theo lệnh trong đó.
 */
import { existsSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DAY = 86_400_000;
const clean = (t, n = 160) => String(t ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);

/** Kiểm sự có mặt của khối chỉ dẫn agent (không đánh giá nội dung). */
export function checkAgents(root, fs = { existsSync, readFileSync }) {
  const problems = [];
  const agents = path.join(root, 'AGENTS.md');
  if (!fs.existsSync(agents) || !/bizcity:failure-ledger@1/.test(String(fs.readFileSync(agents, 'utf8')))) problems.push('AGENTS.md thiếu khối bizcity:failure-ledger@1');
  if (!fs.existsSync(path.join(root, 'skills', 'failure-ledger', 'SKILL.md'))) problems.push('thiếu skills/failure-ledger/SKILL.md');
  return problems;
}

/**
 * Hàm thuần. Trả { status: pass|warn|fail, op, risk, reasons[], cases[] }.
 * Thứ tự: bản đồ/bản chụp hỏng ⇒ warn · risky có ca chặn ⇒ fail · quá cũ / thiếu khối agent ⇒ warn · còn lại pass.
 */
export function evaluate({ op, map, snapshot, agentProblems = [], now = Date.now() }) {
  const def = map?.operations?.[op];
  if (!def) return { status: 'fail', op, risk: 'unknown', reasons: [`thao tác lạ: ${clean(op, 60)} (có: ${Object.keys(map?.operations ?? {}).join(', ')})`], cases: [], unknown: true };
  const risky = def.risk === 'risky';
  const warn = [];
  const out = { op, risk: def.risk, reasons: [], cases: [] };
  if (!snapshot || typeof snapshot !== 'object' || !snapshot.queries || !snapshot.source_commit || !snapshot.captured_at) {
    return { ...out, status: 'warn', reasons: ['bản chụp sổ vắng hoặc hỏng — suy giảm, KHÔNG phải đạt; tạo lại bằng ops/preflight/chup-so.mjs'] };
  }
  const missing = def.queries.filter((q) => !snapshot.queries[q]);
  if (missing.length) warn.push(`bản chụp thiếu truy vấn: ${missing.join(', ')} — chụp lại`);
  let blocked = false; const seen = new Set();
  for (const q of def.queries) {
    const e = snapshot.queries[q]; if (!e) continue;
    if (risky && e.blocked) blocked = true;
    for (const c of e.cases ?? []) if (!seen.has(c.failureId)) { seen.add(c.failureId); out.cases.push({ failureId: clean(c.failureId, 60), evidenceState: clean(c.evidenceState, 30), blocking: !!c.blocking, summary: clean(c.summary) }); }
  }
  if (blocked) return { ...out, status: 'fail', reasons: ['thao tác rủi ro có ca bằng chứng chặn — không có cờ miễn; sửa nguyên nhân hoặc cập nhật sổ bằng bằng chứng mới', ...warn] };
  const age = (now - Date.parse(snapshot.captured_at)) / DAY;
  const limit = Number(map.stale_days ?? 30);
  if (!Number.isFinite(age)) warn.push('captured_at không hợp lệ');
  else if (age > limit) warn.push(`bản chụp quá cũ (${Math.floor(age)} ngày > ${limit}) — chụp lại`);
  for (const p of agentProblems) warn.push(p);
  if (warn.length) return { ...out, status: 'warn', reasons: warn };
  out.reasons.push(out.cases.length ? `${out.cases.length} ca khớp, không ca nào chặn` : 'không khớp ca nào — KHÔNG phải bằng chứng an toàn');
  return { ...out, status: 'pass' };
}

function main(argv) {
  const op = argv[0]; const json = argv.includes('--json');
  const gi = argv.indexOf('--goc'); const root = gi >= 0 ? path.resolve(argv[gi + 1]) : path.resolve(HERE, '..', '..');
  const log = json ? console.error : console.log;
  let map = null; let snapshot = null; const pre = [];
  try { map = JSON.parse(readFileSync(path.join(HERE, 'thao-tac.json'), 'utf8')); } catch { /* map hỏng ⇒ thao tác lạ ⇒ fail */ }
  try { snapshot = JSON.parse(readFileSync(path.join(HERE, 'so-loi.snapshot.json'), 'utf8')); } catch { /* evaluate báo warn */ }
  const r = evaluate({ op, map, snapshot, agentProblems: checkAgents(root) });
  if (pre.length) r.reasons.push(...pre);
  if (json) console.log(JSON.stringify(r, null, 2));
  else {
    log(`preflight ${op ?? ''}: ${r.status.toUpperCase()}${r.status === 'warn' ? ' (suy giảm, không phải đạt)' : ''}`);
    for (const x of r.reasons) log(`  - ${x}`);
    for (const c of r.cases.slice(0, 5)) log(`  · ${c.failureId} [${c.evidenceState}${c.blocking ? ', CHẶN' : ''}] ${c.summary}`);
  }
  process.exit(r.status === 'fail' ? 2 : 0);
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main(process.argv.slice(2));
