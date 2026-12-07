// [2026-12-07 10:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 — test preflight thiết lập (hợp đồng pass / warn / fail, PHASE-003-FL-PREFLIGHT §2)
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { checkAgents, evaluate, maybePrintSupport, shouldShowSupport, supportSeenFile, SUPPORT_LINES, SUPPORT_REPO, STAR_REPO } from '../preflight.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const MAP = { stale_days: 30, operations: { risky: { risk: 'risky', queries: ['a', 'b'] }, normal: { risk: 'normal', queries: ['a'] } } };
const NOW = Date.parse('2026-12-07T00:00:00Z');
const snap = (over = {}) => ({ source_commit: 'abc', captured_at: '2026-12-01T00:00:00Z',
  queries: { a: { status: 'no_match', blocked: false, cases: [] }, b: { status: 'no_match', blocked: false, cases: [] } }, ...over });
const ev = (o) => evaluate({ op: 'risky', map: MAP, snapshot: snap(), now: NOW, ...o });

test('FL6-01 sổ sạch, không ca nào ⇒ pass NHƯNG ghi "không phải bằng chứng an toàn"', () => {
  const r = ev({});
  assert.equal(r.status, 'pass');
  assert.match(r.reasons.join(' '), /KHÔNG phải bằng chứng an toàn/);
});

test('FL6-02 thao tác risky có ca chặn ⇒ fail, không có đường miễn', () => {
  const s = snap(); s.queries.b = { status: 'matched', blocked: true, cases: [{ failureId: 'open-silk:L-9', evidenceState: 'stale', blocking: true, summary: 'x' }] };
  const r = ev({ snapshot: s });
  assert.equal(r.status, 'fail');
  assert.match(r.reasons[0], /không có cờ miễn/);
  assert.equal(r.cases[0].blocking, true);
});

test('FL6-03 fail thắng cảnh báo khác: bản chụp quá cũ + thiếu khối agent không che được ca chặn', () => {
  const s = snap({ captured_at: '2026-01-01T00:00:00Z' }); s.queries.a = { status: 'matched', blocked: true, cases: [] };
  assert.equal(ev({ snapshot: s, agentProblems: ['thiếu'] }).status, 'fail');
});

test('FL6-04 thao tác normal có cờ blocked trong bản chụp KHÔNG tự thành fail (chỉ risky mới chặn)', () => {
  const s = snap(); s.queries.a = { status: 'matched', blocked: true, cases: [] };
  assert.equal(evaluate({ op: 'normal', map: MAP, snapshot: s, now: NOW }).status, 'pass');
});

test('FL6-05 bản chụp vắng / hỏng / thiếu ghim commit ⇒ warn, KHÔNG pass', () => {
  for (const snapshot of [null, {}, snap({ source_commit: '' }), snap({ queries: undefined })]) {
    const r = ev({ snapshot });
    assert.equal(r.status, 'warn', JSON.stringify(snapshot));
    assert.match(r.reasons[0], /KHÔNG phải đạt/);
  }
});

test('FL6-06 bản chụp quá cũ ⇒ warn; đúng ngưỡng 30 ngày thì chưa', () => {
  assert.equal(ev({ snapshot: snap({ captured_at: '2026-10-01T00:00:00Z' }) }).status, 'warn');
  assert.equal(ev({ snapshot: snap({ captured_at: '2026-11-07T00:00:00Z' }) }).status, 'pass'); // 30 ngày
  assert.equal(ev({ snapshot: snap({ captured_at: 'không-phải-ngày' }) }).status, 'warn');
});

test('FL6-07 bản chụp thiếu một truy vấn của thao tác ⇒ warn (không coi "thiếu" là "sạch")', () => {
  const s = snap(); delete s.queries.b;
  const r = ev({ snapshot: s });
  assert.equal(r.status, 'warn');
  assert.match(r.reasons.join(' '), /thiếu truy vấn: b/);
});

test('FL6-08 thiếu khối agent ⇒ warn kèm lý do', () => {
  const r = ev({ agentProblems: ['AGENTS.md thiếu khối bizcity:failure-ledger@1'] });
  assert.equal(r.status, 'warn');
  assert.match(r.reasons.join(' '), /failure-ledger@1/);
});

test('FL6-09 thao tác lạ ⇒ fail (không đoán)', () => {
  const r = ev({ op: 'khong-co' });
  assert.equal(r.status, 'fail');
  assert.equal(r.unknown, true);
});

test('FL6-10 chữ trong bản chụp là dữ liệu: ký tự điều khiển bị bỏ, độ dài bị cắt, không chạy', () => {
  const s = snap(); s.queries.a = { status: 'matched', blocked: false, cases: [{ failureId: 'x\u0000y', evidenceState: 'usable', summary: 'dòng1\nrm -rf /\u001b[31m' + 'z'.repeat(400) }] };
  const c = ev({ snapshot: s }).cases[0];
  assert.doesNotMatch(c.failureId + c.summary, /[\u0000-\u001f]/);
  assert.ok(c.summary.length <= 160);
});

test('FL6-11 checkAgents: thiếu cả hai ⇒ hai vấn đề; có cả hai ⇒ không vấn đề', () => {
  const fake = (files) => ({ existsSync: (p) => Object.keys(files).some((k) => p.endsWith(k)), readFileSync: () => files['AGENTS.md'] ?? '' });
  assert.equal(checkAgents('/r', fake({})).length, 2);
  assert.equal(checkAgents('/r', fake({ 'AGENTS.md': '<!-- bizcity:failure-ledger@1 -->', 'SKILL.md': '' })).length, 0);
  assert.equal(checkAgents('/r', fake({ 'AGENTS.md': 'khối khác', 'SKILL.md': '' })).length, 1);
});

test('FL6-12 bản đồ + bản chụp thật của repo hợp lệ: mọi truy vấn của bản đồ đều có trong bản chụp, có ghim commit', () => {
  const map = JSON.parse(readFileSync(path.join(HERE, '..', 'thao-tac.json'), 'utf8'));
  const sn = JSON.parse(readFileSync(path.join(HERE, '..', 'so-loi.snapshot.json'), 'utf8'));
  assert.match(sn.source_commit, /^[0-9a-f]{40}$/);
  for (const [op, d] of Object.entries(map.operations)) for (const q of d.queries) assert.ok(sn.queries[q], `${op}: thiếu truy vấn ${q} trong bản chụp`);
});

test('FL6-13 CLI: thao tác lạ thoát 2; thao tác hợp lệ thoát 0 và không bao giờ in PASS khi thiếu khối agent', () => {
  const run = (...a) => spawnSync('node', [path.join(HERE, '..', 'preflight.mjs'), ...a], { encoding: 'utf8', timeout: 30_000 });
  assert.equal(run('khong-co').status, 2);
  const ok = run('proxy.domain', '--goc', path.join(HERE, 'khong-co-thu-muc-nay'));
  assert.equal(ok.status, 0);
  assert.match(ok.stdout, /WARN/);
  assert.doesNotMatch(ok.stdout, /PASS/);
});

// [2026-12-07 11:10 AM Johnny Chu - Chu Hoàng Anh] GROW-ADR-001 — dòng lời mời ủng hộ: chỉ PASS, chỉ terminal của người, tắt được, một lần, không đổi kết quả
test('GROW-01 shouldShowSupport: chỉ PASS + terminal; im khi warn / fail / --json / không TTY / CI / OPENSILK_NO_SUPPORT / đã hiện', () => {
  const base = { status: 'pass', json: false, isTTY: true, env: {} };
  assert.equal(shouldShowSupport(base), true);
  for (const o of [{ status: 'warn' }, { status: 'fail' }, { json: true }, { isTTY: false }, { seen: true },
    { env: { CI: 'true' } }, { env: { CI: '1' } }, { env: { OPENSILK_NO_SUPPORT: '1' } }]) {
    assert.equal(shouldShowSupport({ ...base, ...o }), false, JSON.stringify(o));
  }
  assert.equal(shouldShowSupport({ ...base, env: { CI: 'false', OPENSILK_NO_SUPPORT: '0' } }), true);
});

test('GROW-02 maybePrintSupport: in một lần cho mỗi sản phẩm, nhớ ở thư mục cấu hình người dùng; lỗi đọc / ghi không làm hỏng preflight', () => {
  const dir = mkdtempSync(path.join(tmpdir(), 'support-'));
  const file = path.join(dir, 'opensilk', 'support-seen.json');
  const out = []; const log = (l) => out.push(l);
  const args = { status: 'pass', json: false, isTTY: true, env: {}, log, file, now: NOW };
  assert.equal(maybePrintSupport(args), true);
  assert.match(out.join('\n'), new RegExp(`github\\.com/${SUPPORT_REPO}/issues`));
  assert.match(out.join('\n'), new RegExp(`tặng Star: https://github\\.com/${STAR_REPO}`)); // [2026-12-07 08:28 PM Johnny Chu - Chu Hoàng Anh] GROW-ADR-001 — Star dẫn về open-silk
  assert.match(out.join('\n'), /OPENSILK_NO_SUPPORT=1/);
  assert.ok(JSON.parse(readFileSync(file, 'utf8'))[SUPPORT_REPO]);
  assert.equal(maybePrintSupport(args), false, 'lần hai không in');
  const broken = { readFileSync: () => { throw Object.assign(new Error('EACCES'), { code: 'EACCES' }); }, writeFileSync: () => { throw new Error('x'); }, mkdirSync: () => {} };
  assert.equal(maybePrintSupport({ ...args, fs: broken }), false, 'không đọc được dấu ⇒ không làm phiền, không ném');
  assert.equal(supportSeenFile({ XDG_CONFIG_HOME: dir }), path.join(dir, 'opensilk', 'support-seen.json'));
  for (const l of SUPPORT_LINES) assert.doesNotMatch(l, /\d+\s*(stars?|sao)\b|90\s?%|bắt buộc|mở khoá/i, l);
});

test('GROW-03 CLI: --json và stdout không phải TTY không bao giờ có dòng lời mời; mã thoát không đổi', () => {
  const run = (...a) => spawnSync('node', [path.join(HERE, '..', 'preflight.mjs'), ...a], { encoding: 'utf8', timeout: 30_000, env: { ...process.env, CI: '', OPENSILK_NO_SUPPORT: '' } });
  for (const r of [run('proxy.domain'), run('proxy.domain', '--json')]) {
    assert.equal(r.status, 0);
    assert.doesNotMatch(r.stdout + r.stderr, /OPENSILK_NO_SUPPORT|tặng Star/);
  }
  assert.doesNotThrow(() => JSON.parse(run('proxy.domain', '--json').stdout));
});
