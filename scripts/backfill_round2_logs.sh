#!/usr/bin/env bash
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# 1. Resolve data-engineering Python
DE_PY=""
for cand in "/tmp/de-gallery-venv/bin/python" "$ROOT/data-engineering/_venv/bin/python"; do
  if [[ -x "$cand" ]]; then
    DE_PY="$cand"
    break
  fi
done

if [[ -z "$DE_PY" ]]; then
  echo "[ERROR] 未找到 data-engineering 虚拟环境（/tmp/de-gallery-venv 或 data-engineering/_venv）"
  exit 1
fi

echo "=== [1/2] 补跑 data-engineering 10 个包（Python: ${DE_PY}）==="
DE_PKGS=(pyarrow sqlalchemy duckdb numpy scipy statsmodels scikit-learn matplotlib seaborn plotly)
de_ok_total=0
de_fail_total=0

for pkg in "${DE_PKGS[@]}"; do
  pkg_dir="$ROOT/data-engineering/$pkg"
  log_dir="$pkg_dir/reports/logs"
  mkdir -p "$log_dir"
  ok=0
  fail=0
  for f in "$pkg_dir/examples/"*.py; do
    [[ -f "$f" ]] || continue
    base="$(basename "$f" .py)"
    [[ "$base" == _* ]] && continue
    out_log="$log_dir/$base.log"
    tmp_out="$(mktemp)"
    (cd "$pkg_dir" && "$DE_PY" "examples/$base.py") >"$tmp_out" 2>&1
    rc=$?
    {
      echo "exit=$rc"
      cat "$tmp_out"
    } >"$out_log"
    rm -f "$tmp_out"
    if [[ $rc -eq 0 ]]; then
      ((ok++))
      ((de_ok_total++))
    else
      ((fail++))
      ((de_fail_total++))
      echo "  [FAIL] data-engineering/$pkg/$base.py (exit=$rc)"
    fi
  done
  echo "  data-engineering/$pkg: ok=$ok fail=$fail"
done

echo "data-engineering 汇总: ok=$de_ok_total fail=$de_fail_total"
echo ""

# 2. Backfill software-dev/playwright logs + VERIFY.md
echo "=== [2/2] 补跑 software-dev/playwright 并生成 VERIFY.md ==="
PW_DIR="$ROOT/software-dev/playwright"
PW_PY=""
for cand in \
  "/tmp/gallery-batch-venvs/software-dev__playwright/bin/python" \
  "/tmp/pw-venv/bin/python" \
  "$PW_DIR/.venv/bin/python" \
  "$(command -v python3 || true)"; do
  if [[ -n "$cand" && -x "$cand" ]] && "$cand" -c "import playwright" >/dev/null 2>&1; then
    PW_PY="$cand"
    break
  fi
done

if [[ -z "$PW_PY" ]]; then
  echo "  [WARN] 未检测到已安装 playwright 的 Python，跳过 playwright 补跑。"
  echo "         如需补跑，可先激活含 playwright 的 venv 后再重跑本脚本。"
else
  echo "  Playwright Python: $PW_PY"
  pw_log_dir="$PW_DIR/reports/logs"
  mkdir -p "$pw_log_dir"
  pw_ok=0
  pw_fail=0
  rows=""
  for f in "$PW_DIR/examples/"*.py; do
    [[ -f "$f" ]] || continue
    base="$(basename "$f" .py)"
    [[ "$base" == _* ]] && continue
    cid="${base//_/-}"
    out_log="$pw_log_dir/$base.log"
    tmp_out="$(mktemp)"
    (cd "$PW_DIR" && "$PW_PY" "examples/$base.py") >"$tmp_out" 2>&1
    rc=$?
    {
      echo "exit=$rc"
      cat "$tmp_out"
    } >"$out_log"
    rm -f "$tmp_out"
    if [[ $rc -eq 0 ]]; then
      ((pw_ok++))
      rows="${rows}| ${cid} | local | OK |\n"
    else
      ((pw_fail++))
      rows="${rows}| ${cid} | fail | exit=${rc} |\n"
      echo "  [FAIL] software-dev/playwright/$base.py (exit=$rc)"
    fi
  done

  cat >"$PW_DIR/reports/VERIFY.md" <<EOF
# VERIFY：playwright

## 环境

- 日期：$(date +%Y-%m-%d)
- Python：\`$PW_PY\`
- 日志：\`reports/logs/*.log\`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
$(printf "%b" "$rows")
## 结果计数

- 退出码 0：$pw_ok
- 失败：$pw_fail
EOF

  echo "  software-dev/playwright: ok=${pw_ok} fail=${pw_fail}（已写入 reports/VERIFY.md）"
fi

echo ""
echo "全部完成。"
