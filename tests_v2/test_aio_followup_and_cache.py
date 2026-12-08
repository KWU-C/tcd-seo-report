"""本文の追加取得（page_token）・週1回の取得・日次と週次の結果共有（2026-12-08）。"""
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import aio_daily_monitor as monitor  # noqa: E402
from src_v2 import fetch_aio, serp_cache  # noqa: E402

SERPAPI_CFG = {"engine": "google"}
RULES = monitor.build_judgement_rules({"recommendation": {"known_company_names": ["パラドックス", "イマジナ", "セブンデックス"]}})
TOKEN_ONLY = {"ai_overview": {"page_token": "tok", "serpapi_link": "https://serpapi.com/x"}}
FOLLOWUP = {"ai_overview": {
    "text_blocks": [{"type": "list", "list": [{"snippet": "株式会社イマジナ"}, {"snippet": "株式会社パラドックス"},
                                               {"snippet": "株式会社セブンデックス"}]},
                    {"type": "paragraph", "snippet": "条件を教えていただければご提案できます。"}],
    "references": [{"link": "https://tcd.jp/tokyo", "source": "株式会社TCD"}]}}


def _fake(monkeypatch, responses):
    calls = []

    class FakeSearch:
        def __init__(self, params):
            self.params = params
            calls.append(params)

        def get_dict(self):
            return responses[self.params["engine"]]

    monkeypatch.setitem(sys.modules, "serpapi", types.SimpleNamespace(GoogleSearch=FakeSearch))
    monkeypatch.setenv("SERPAPI_API_KEY", "dummy")
    monkeypatch.setattr(fetch_aio.time, "sleep", lambda s: None)
    return calls


def test_page_token_inside_ai_overview_is_followed_up_when_allowed(monkeypatch):
    # 以前の条件（応答の最上位の ai_overview_page_token）では追加取得が一度も動いていなかった
    calls = _fake(monkeypatch, {"google": TOKEN_ONLY, "google_ai_overview": FOLLOWUP})
    r = monitor.fetch_aio_for_query("インナーブランディング 会社 東京", "2026-12-14", SERPAPI_CFG, "dummy", {}, RULES,
                                    allow_followup=True)
    assert [c["engine"] for c in calls] == ["google", "google_ai_overview"]
    assert calls[1]["page_token"] == "tok"
    assert r["aio_response_format"] == "page_token_only" and r["aio_followup"] == "done"
    assert r["aio_text"] and r["tcd_cited"] is True


def test_page_token_only_without_permission_stays_undeterminable(monkeypatch):
    calls = _fake(monkeypatch, {"google": TOKEN_ONLY, "google_ai_overview": FOLLOWUP})
    r = monitor.fetch_aio_for_query("インナーブランディング 会社 東京", "2026-12-15", SERPAPI_CFG, "dummy", {}, RULES)
    assert [c["engine"] for c in calls] == ["google"]
    assert r["aio_followup"] == "not_allowed" and r["recommendation_status"] == monitor.UNDETERMINABLE


def test_followup_without_content_is_recorded(monkeypatch):
    _fake(monkeypatch, {"google": TOKEN_ONLY, "google_ai_overview": {"error": "expired"}})
    r = monitor.fetch_aio_for_query("インナーブランディング 会社 大阪", "2026-12-14", SERPAPI_CFG, "dummy", {}, RULES,
                                    allow_followup=True)
    assert r["aio_followup"] == "no_content" and r["recommendation_status"] == monitor.UNDETERMINABLE


def test_plan_queries_weekly_day_and_explicit():
    sched = {"weekly_day": "mon", "weekly_queries": ["W1", "W2"], "followup_on_weekly_day": ["D1", "W1", "W2"]}
    qs = ["D1", "D2", "W1", "W2"]
    planned, followup, skipped = monitor.plan_queries(qs, sched, "2026-12-14")  # 月曜
    assert planned == qs and followup == {"D1", "W1", "W2"} and skipped == []
    planned, followup, skipped = monitor.plan_queries(qs, sched, "2026-12-15")  # 火曜
    assert planned == ["D1", "D2"] and followup == set() and skipped == ["W1", "W2"]
    planned, followup, skipped = monitor.plan_queries(["W1"], sched, "2026-12-15", explicit=True)
    assert planned == ["W1"] and followup == set()  # 明示しても火曜は追加取得しない


def test_repository_schedule_matches_operation_plan():
    sched = monitor.load_config("config/aio_queries.yml")["schedule"]
    assert sched["weekly_day"] == "mon"
    assert set(sched["weekly_queries"]) == {"インナーブランディング 会社 東京", "インナーブランディング 会社 大阪"}
    assert len(monitor.load_config("config/aio_queries.yml")["queries"]) - len(sched["weekly_queries"]) == 6


def test_cache_shares_complete_response_between_daily_and_weekly(monkeypatch, tmp_path):
    calls = _fake(monkeypatch, {"google": TOKEN_ONLY, "google_ai_overview": FOLLOWUP})
    day = serp_cache.today_jst()
    monitor.fetch_aio_for_query("ブランディング 会社 東京", day, SERPAPI_CFG, "dummy", {}, RULES,
                                allow_followup=True, cache_dir=tmp_path)
    assert len(calls) == 2
    rec = fetch_aio.fetch_priority_queries(["ブランディング 会社 東京"], raw_dir=tmp_path / "raw", cache_dir=tmp_path)[0]
    assert len(calls) == 2  # 週次は SerpAPI を呼ばない
    assert rec["shared_from"]["source"] == "daily" and rec["acquisition_status"] == "success"
    # 日次の側も、週次が保存した応答を使える
    r = monitor.fetch_aio_for_query("ブランディング 会社 東京", day, SERPAPI_CFG, "dummy", {}, RULES, cache_dir=tmp_path)
    assert len(calls) == 2 and r["data_source"] == "shared_cache:daily"


def test_page_token_only_response_is_not_shared(monkeypatch, tmp_path):
    calls = _fake(monkeypatch, {"google": TOKEN_ONLY, "google_ai_overview": FOLLOWUP})
    day = serp_cache.today_jst()
    monitor.fetch_aio_for_query("ブランディング 会社 大阪", day, SERPAPI_CFG, "dummy", {}, RULES, cache_dir=tmp_path)
    assert not (tmp_path / day).exists()
    fetch_aio.fetch_priority_queries(["ブランディング 会社 大阪"], raw_dir=tmp_path / "raw", cache_dir=tmp_path)
    assert [c["engine"] for c in calls] == ["google", "google", "google_ai_overview"]  # 週次は自分で取り直す


def test_prune_removes_only_old_date_folders(tmp_path):
    for d in ("2026-11-30", "2026-12-07", "2026-12-08"):
        (tmp_path / d).mkdir()
        (tmp_path / d / "q.json").write_text("{}")
    (tmp_path / "notes").mkdir()
    removed = serp_cache.prune(7, tmp_path, today="2026-12-08")
    assert [p.parent.name for p in removed] == ["2026-11-30"]
    assert sorted(p.name for p in tmp_path.iterdir()) == ["2026-12-07", "2026-12-08", "notes"]


def test_weekly_without_cache_dir_does_not_touch_cache(monkeypatch, tmp_path):
    _fake(monkeypatch, {"google": FOLLOWUP, "google_ai_overview": FOLLOWUP})
    fetch_aio.fetch_priority_queries(["ブランディング"], raw_dir=tmp_path)
    assert not Path("data/aio/serp_cache").exists()
