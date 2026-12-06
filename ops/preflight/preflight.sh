#!/usr/bin/env bash
# [2026-12-07 10:00 AM Johnny Chu - Chu Hoàng Anh] FL-06 — vỏ bash cho preflight: máy không có Node ⇒ warn (suy giảm), KHÔNG bao giờ pass (Q-FL6-4).
# Dùng: ops/preflight/preflight.sh <thao-tác> [--json]
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if ! command -v node >/dev/null 2>&1; then
  echo "preflight ${1:-}: WARN (suy giảm, không phải đạt)"
  echo "  - máy không có Node nên không tra được sổ lỗi; cài Node hoặc chạy preflight trên máy có Node"
  exit 0
fi
exec node "$HERE/preflight.mjs" "$@"
