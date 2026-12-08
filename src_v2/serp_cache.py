"""同じ日の AIO 取得結果（SerpAPI の応答）を、日次定点（aio_daily_monitor.py）と週次パイプライン（fetch_aio.py）で共有する。

- 同じ日（JST）・同じ検索語の応答が保存済みなら、もう一方の処理は SerpAPI を呼ばずにそれを使う（重複取得を避ける）
- 保存するのは本文がそろった応答（本文・引用元あり）か、AIO が出なかった応答だけ。page_token だけの応答
  （本文の追加取得をしていないもの）は、page_token がすぐ失効して使い回せないため保存しない
- 保存先は Git 管理外（.gitignore）。応答に API キーは含まれない（search_parameters に api_key は入らない）
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

CACHE_DIR = Path("data/aio/serp_cache")
JST = timezone(timedelta(hours=9))
_DATE_DIR = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def today_jst() -> str:
    return datetime.now(JST).strftime("%Y-%m-%d")


def _slug(query: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in query)[:60]


def _path(cache_dir: Path, day: str, query: str) -> Path:
    return Path(cache_dir) / day / f"{_slug(query)}.json"


def has_aio_content(ai_overview: dict | None) -> bool:
    return bool(ai_overview and (ai_overview.get("references") or ai_overview.get("text_blocks")))


def is_page_token_only(ai_overview: dict | None) -> bool:
    """AIO はあるが、本文の代わりに page_token だけが返った応答か（本文は追加取得が必要）。"""
    return bool(ai_overview) and not has_aio_content(ai_overview) and bool(ai_overview.get("page_token"))


def effective_overview(search_result: dict, ai_overview_result: dict | None) -> dict | None:
    return (ai_overview_result or {}).get("ai_overview") or search_result.get("ai_overview")


def is_complete(search_result: dict, ai_overview_result: dict | None) -> bool:
    """共有してよい応答か：本文がそろっている、または AIO が出なかった。"""
    ov = effective_overview(search_result, ai_overview_result)
    return ov is None or has_aio_content(ov)


def load(query: str, day: str | None = None, cache_dir: Path | str = CACHE_DIR) -> dict | None:
    p = _path(Path(cache_dir), day or today_jst(), query)
    if not p.exists():
        return None
    try:
        entry = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if entry.get("query") != query or not is_complete(entry.get("search_result") or {}, entry.get("ai_overview_result")):
        return None
    return entry


def save(query: str, search_result: dict, ai_overview_result: dict | None, source: str,
         day: str | None = None, cache_dir: Path | str = CACHE_DIR) -> Path | None:
    """本文がそろった応答だけ保存する。保存しなかったときは None。"""
    if not is_complete(search_result, ai_overview_result):
        return None
    p = _path(Path(cache_dir), day or today_jst(), query)
    p.parent.mkdir(parents=True, exist_ok=True)
    entry = {"query": query, "fetched_at": datetime.now(JST).isoformat(timespec="seconds"), "source": source,
             "search_result": search_result, "ai_overview_result": ai_overview_result}
    p.write_text(json.dumps(entry, ensure_ascii=False), encoding="utf-8")
    return p


def prune(keep_days: int = 7, cache_dir: Path | str = CACHE_DIR, today: str | None = None) -> list[Path]:
    """keep_days より古い日付フォルダの、このモジュールが書いた .json だけを1件ずつ消し、空になったフォルダを rmdir する。"""
    cache_dir = Path(cache_dir)
    if not cache_dir.is_dir():
        return []
    limit = datetime.strptime(today or today_jst(), "%Y-%m-%d").date() - timedelta(days=keep_days)
    removed: list[Path] = []
    for d in sorted(cache_dir.iterdir()):
        if not d.is_dir() or not _DATE_DIR.match(d.name):
            continue
        if datetime.strptime(d.name, "%Y-%m-%d").date() >= limit:
            continue
        for f in sorted(d.glob("*.json")):
            f.unlink()
            removed.append(f)
        try:
            d.rmdir()
        except OSError:
            pass  # 想定外のファイルが残っていればフォルダは残す
    return removed
