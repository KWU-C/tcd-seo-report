"""冒頭「今週の実行・判断事項」（config_v2/weekly_actions.yaml、2026-12-08）。"""
import pytest

from src_v2 import config_loader
from src_v2.config_loader import WeeklyActionsConfigError, load_weekly_actions
from src_v2.report import render_html as rh, render_md as rm
from src_v2.report.view_model import _build_weekly_actions


def _write(tmp_path, text):
    p = tmp_path / "weekly_actions.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_missing_file_means_all_weeks_missing(tmp_path):
    assert load_weekly_actions(tmp_path / "none.yaml") == []
    wa = _build_weekly_actions([], "2026-12-06")
    assert wa["status"] == "missing" and wa["items"] == []
    assert "未入力" in wa["message"] and "自動では作成しません" in wa["message"]


def test_repository_file_has_no_entries_yet():
    # 正本は人が記入する。リポジトリの初期状態では項目を作らない
    assert config_loader.load_weekly_actions() == []


def test_entered_items_are_shown_as_written(tmp_path):
    cfg = load_weekly_actions(_write(tmp_path, """
weeks:
  - week_end: "2026-12-06"
    items:
      - kind: 判断
        text: "効果測定の開始日は、本番で完了計測を確認できた日とする"
        owner: 担当A
      - text: "ミニフォームの本番送信テスト"
"""))
    wa = _build_weekly_actions(cfg, "2026-12-06")
    assert wa["status"] == "entered" and len(wa["items"]) == 2
    md = rm._weekly_actions_md(wa)
    assert "- 【判断】効果測定の開始日は、本番で完了計測を確認できた日とする（担当A）" in md
    assert "- ミニフォームの本番送信テスト" in md
    html = rh._weekly_actions_html(wa)
    assert "<strong>【判断】</strong>" in html and "ミニフォームの本番送信テスト" in html
    # 別の週は未入力
    assert _build_weekly_actions(cfg, "2026-12-13")["status"] == "missing"


def test_empty_items_means_none_not_missing(tmp_path):
    cfg = load_weekly_actions(_write(tmp_path, 'weeks:\n  - week_end: "2026-12-06"\n    items: []\n'))
    wa = _build_weekly_actions(cfg, "2026-12-06")
    assert wa["status"] == "none" and "なし" in wa["message"] and "未入力" not in wa["message"]
    assert wa["message"] in rm._weekly_actions_md(wa) and wa["message"] in rh._weekly_actions_html(wa)


@pytest.mark.parametrize("body, msg", [
    ('weeks:\n  - week_end: "2026-12-06"\n    items:\n' + "".join(f"      - text: t{i}\n" for i in range(4)), "最大3件"),
    ('weeks:\n  - week_end: "2026-12-06"\n    items: []\n  - week_end: "2026-12-06"\n    items: []\n', "同じ週"),
    ('weeks:\n  - week_end: "2026-12-06"\n', "items を書く"),
    ('weeks:\n  - week_end: "2026-12-06"\n    items:\n      - kind: 判断\n', "text を書く"),
    ('weeks:\n  - week_end: "2026-12-06"\n    items:\n      - kind: 予定\n        text: x\n', "kind は"),
    ('weeks:\n  - week_end: "12/6"\n    items: []\n', "YYYY-MM-DD"),
])
def test_invalid_config_is_rejected(tmp_path, body, msg):
    with pytest.raises(WeeklyActionsConfigError, match=msg):
        load_weekly_actions(_write(tmp_path, body))


def test_html_escapes_text():
    wa = {"status": "entered", "message": None,
          "items": [{"kind": None, "text": "<b>x</b>", "owner": None, "note": None}]}
    assert "&lt;b&gt;x&lt;/b&gt;" in rh._weekly_actions_html(wa)

