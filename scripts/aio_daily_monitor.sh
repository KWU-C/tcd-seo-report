#!/bin/bash
# AIO日次モニター(aio_daily_monitor.py)を実行する。
# launchd (com.tcd.seo-report.aio-daily) から毎日9:30に起動される。
# 旧cron登録(30 9 * * *)からの移行版。設計はscripts/weekly_report.shに合わせている。
#
# 2026-12-07: スリープ中の9:30を過ぎると、launchd は次の短い起床（DarkWake、約30秒）で起動する。
# そのときはまだネットワークが使えず、全クエリが名前解決エラー（FETCH_ERROR）になっていた
# （10/25・11/3〜5・12/7）。対策として、
#   1. serpapi.com の名前解決と接続ができるまで待つ（スリープ中は待機が止まり、次に起きたときに再開する）
#   2. 取得中は caffeinate -i -w でアイドルスリープを防ぐ（weekly_report.sh と同じ方式。
#      caffeinate を起動プログラムや python の親にすると ~/Documents の読み取りがプライバシー保護で拒否されることがあるため、
#      bash から裏で起動し、このスクリプトの終了とともに終わらせる）
#   3. 当日の締め時刻までにネットワークが使えなければ、取得せずに終了する（欠測。エラーの観測は書かない）
set -euo pipefail

PROJECT_DIR="/Users/kwu/Documents/tcd-seo-report"
PYTHON="/usr/bin/python3"
CHECK_HOST="serpapi.com"
DEADLINE_HHMM="${AIO_NETWORK_DEADLINE:-2000}"   # この時刻（当日）までに接続できなければ欠測として終了
POLL_SECONDS=30

cd "$PROJECT_DIR"

mkdir -p logs
LOG_FILE="logs/aio_daily_$(date +%Y%m%d_%H%M%S).log"
exec >>"$LOG_FILE" 2>&1

echo "=== $(date '+%Y-%m-%d %H:%M:%S') AIO日次モニター開始 ==="

network_ready() {
    "$PYTHON" -c "import socket,sys; socket.create_connection(('$CHECK_HOST', 443), timeout=5).close()" >/dev/null 2>&1
}

START_DAY="$(date +%Y%m%d)"
waited=0
until network_ready; do
    if [ "$(date +%Y%m%d)" != "$START_DAY" ] || [ "$(date +%H%M)" -ge "$DEADLINE_HHMM" ]; then
        echo "=== $(date '+%Y-%m-%d %H:%M:%S') ${CHECK_HOST} に接続できないまま締め時刻（${DEADLINE_HHMM}）を過ぎた。取得せずに終了（本日は欠測） ==="
        exit 75
    fi
    if [ "$waited" -eq 0 ]; then
        echo "$(date '+%Y-%m-%d %H:%M:%S') ${CHECK_HOST} に接続できない（スリープ復帰直後など）。接続できるまで待つ"
    fi
    waited=$((waited + 1))
    sleep "$POLL_SECONDS"
done
if [ "$waited" -gt 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') ${CHECK_HOST} に接続できた（確認 ${waited} 回目の後）"
fi

# 接続を待つ間はスリープを妨げない（電池で蓋を閉じたまま夜まで起き続けないように）。取得の間だけ防ぐ
/usr/bin/caffeinate -i -w $$ &

"$PYTHON" aio_daily_monitor.py

echo "=== $(date '+%Y-%m-%d %H:%M:%S') 完了 ==="
