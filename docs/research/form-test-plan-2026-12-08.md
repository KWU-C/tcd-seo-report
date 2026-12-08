# フォームの正常送信・計測の確認：テスト送信の計画（2026-12-08・未実施）

状態：**計画のみ。送信はしていない**（ユーザーの指示後に実施する）。

背景：11月7日以降、一般資料請求・BtoB資料請求・BtoB問い合わせは、DB 保存と GA4 の両方で送信実績を確認できない。フォームの正常動作と計測の確認は未完了（form-submissions-vs-ga4-2026-12-08.md）。

## 1. 対象と、確認するもの

| # | フォーム | 入口 → 完了 | MW WP Form（本番） | 通知メール・連携 | GA4（期待するイベント） | 広告CV |
|---|---|---|---|---|---|---|
| T1 | 一般資料請求 | /download（資料を選ぶ → 入力 → 確認）→ /download_end | 16329 | 管理者通知・自動返信、Pardot（functions.php `tcd_pardot_send_download`） | `cv_submit`（cv_type=download, cv_form=download） | なし（Google 広告の CV タグは /contact_end と /b2b/contact_end だけ。UNIVERSE Ads は `enabled=false`） |
| T2 | BtoB 既存の資料請求 | /b2b/download → 確認 → /b2b/download_end | 18363 | 管理者通知（本文に「Pardot連携」の結果）・自動返信、Pardot（b2b/inc/pardot.php） | `cv_submit`（download / b2b-download）、`lp_download_success` | なし（同上） |
| T3 | /b2b 上部のミニフォーム（PR #97） | /b2b のミニフォーム → 確認 → 完了（すべて /b2b の中） | 18363（T2 と同じフォーム） | T2 と同じ | `cv_submit`（download / **b2b-download-mini**）、`lp_download_success`（form_position=top_mini） | なし（同上） |
| T4 | BtoB 問い合わせ | /b2b/contact → 確認 → /b2b/contact_end | 18364 | 管理者通知・自動返信、Pardot | `cv_submit`（contact / b2b-contact）、`lp_contact_success` | Google 広告 `AW-1026905651/v9noCNCC46YZELOs1ekD`（/b2b/contact_end。LP がクローズド運用中は出さない） |

各テストで確認する項目

| 区分 | 確認すること | 方法 |
|---|---|---|
| 画面 | エラーなく確認画面・完了画面まで進む（reCAPTCHA v3 を含む）。T3 は読み直しなしで切り替わる | ブラウザ（PC。T3 は SP 幅も） |
| DB 保存 | 該当フォームの記録が +1、テストの目印つき | 送信前後に件数だけを読む（PHP CLI＋`$wpdb` の COUNT。個人情報を出さない） |
| 通知メール | 管理者通知が届く（宛先の担当者が受信を確認）。自動返信がテスト用アドレスに届く | 受信者が件名と到着時刻だけを報告 |
| Pardot | 送信が成功（BtoB は通知メールの「Pardot連携」欄、一般は Pardot 側でテストのプロスペクトを確認） | Pardot 担当 |
| GA4 | 上の表のイベントが1回ずつ、cv_form が正しい | GA4 リアルタイム（または DebugView）。翌日以降に Data API で日別件数 |
| 計測の内部記録 | ブラウザのコンソールの `[tcd-cv]`（ga4: sent、universe: skip:…） | 開発者ツール |
| 広告CV | T4：Google 広告の conversion タグが完了ページで送られる（タグの発火だけを見る） | Tag Assistant またはネットワークタブ（`googleadservices` への送信） |

## 2. 使用するテスト情報

| 項目 | 値 |
|---|---|
| お名前 | 【テスト】計測確認 T{番号}（例：【テスト】計測確認 T1） |
| 企業名 | 【テスト】株式会社TCD |
| メールアドレス | テスト実施者の社内アドレス（自動返信の到着を確認するため。外部の個人アドレスは使わない） |
| 電話番号 | 実施者の会社の代表番号など、実在の個人に結びつかない番号（入力チェックで形式が求められるため） |
| お問い合わせ内容 | 【テスト】フォーム計測確認 T{番号}-{YYYYMMDD}-{連番}。対応不要です。 |
| 資料（T1） | 公開中の資料のうち1点（どれを選んだかを台帳に書く） |
| アクセス方法 | 広告のリンクを使わず、URL を直接開く（広告のクリック由来の CV として計上させないため） |

## 3. テストを実績集計から除外する仕組み

- **目印**：お名前・企業名・内容の先頭に「【テスト】」。DB の件数集計は、目印つきの記録を `test_marked` として別に数え、実績から引く（2026-12-08 の読み取りで、この条件の集計ができることを確認済み）
- **台帳**：実施するときに、次の形で記録する（テスト ID・フォーム・送信時刻・確認結果）。GA4 と広告 CV はイベントを消せないため、台帳の件数と時刻で実績から引く

```yaml
# 例（実施時に作る。リポジトリでの置き場所は実施前に決める）
form_tests:
  - id: T1-20261209-01
    form: download          # cv_form と同じ名前
    mwform_id: 16329
    sent_at: "2026-12-09T10:05:00+09:00"
    tester: 実施者
    result: {db: ok, admin_mail: ok, auto_reply: ok, pardot: ok, ga4: ok, ads: n/a}
```

- **問い合わせ実績（Dot の分類・inquiries.yaml）**：テストの送信は分類の対象外にするよう、実施前に Dot へ連絡する
- **Pardot**：テストで作られたプロスペクトの扱い（削除・テストの印）を Pardot 担当と決めておく
- **Google 広告**：広告のクリックを経由しなければ、広告の CV としては計上されない（タグの発火は確認できる）

## 4. 実施前に決めること（ユーザー判断）

1. 実施日時と実施者（通知の宛先の担当者・Pardot 担当・Dot への事前連絡）
2. 本番で行うこと（sg2026 では GA4・広告タグが出ないため、計測までは確認できない）
3. 台帳の置き場所（例：`config_v2/form_tests.yaml` を作り、週次レポートの集計で引けるようにする。レポートの改修は別 PR）
4. T3 のミニフォームの確認で問題がなければ、その日を PR #97 の効果測定の開始日とする

## 5. 送信の前後に読む件数（読み取りのみ）

```sql
-- 送信前と送信後に1回ずつ（個人情報は出さない。件数だけ）
SELECT p.post_type, COUNT(*) AS n,
       SUM(p.post_title LIKE '%【テスト】%' OR EXISTS(
           SELECT 1 FROM {prefix}postmeta m WHERE m.post_id = p.ID AND m.meta_value LIKE '%【テスト】%')) AS test_marked
FROM {prefix}posts p
WHERE p.post_type IN ('mwf_16329', 'mwf_18363', 'mwf_18364') AND p.post_date >= '{実施日}'
GROUP BY p.post_type;
```
