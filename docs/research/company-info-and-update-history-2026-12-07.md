# 更新履歴と会社情報の確認（2026-12-07）

## 1. インナーブランディング定義記事の11月の更新

対象：https://tcd.jp/branding/definition/inner-branding.html（WordPress ID 13432）。ページの表示は「Update：2026.11 構成の見直し・情報追加」。

| 確認したもの | 結果 |
|---|---|
| このリポジトリ（tcd-seo-report）の Git 履歴・`docs/current-initiatives.md` | 記録なし |
| tcd-2026-theme の作業記録 `_current/inner-branding-3pages/`（Git 管理外） | 2026-11-16 に v1〜v3 の案と最終版を作成。`final/README.md` は「sg2026 反映済み・本番未反映」（11:29 時点）。最終版は定義記事・手法ページ（ID 17054）・サービスページ（ID 16981）の3ページ分。「PR #89：functions.php のリンクセット表示名（本番は3ページの反映と同時にデプロイ）」と記載 |
| tcd-2026-theme の本番デプロイ（GitHub Actions） | PR #89 のマージ後、Production deploy #104 が **2026-11-16 13:33:32 JST** に成功 |
| サイトマップ（https://tcd.jp/sitemap.xml 配下）の lastmod | 3ページとも `2026-11-15T19:33:29+00:00`〜`19:33:30+00:00`。この表記は9時間ずれていると考えられ（推測）、補正すると **2026-11-16 13:33 JST**。デプロイ #104 と同じ分 |
| 本番の本文 | 最終版（`final/service.html`）の文言が、12/7 の本番の表示とすべて一致（サービスページで照合） |
| WordPress のリビジョン | **未確認**。SSH はパスワード認証で、鍵での接続はできなかった（パスワードを使った接続はしていない）。REST API では個別の投稿を取得できなかった |

**結論：更新日は 2026-11-16（13:33 JST ごろ）の可能性が高い。** 根拠はサイトマップの最終更新日時とデプロイ記録の一致で、WordPress のリビジョンでの確認はしていない。`docs/current-initiatives.md` への記録は、ユーザーが日付を確認してから行う（推測の日付は書かない方針）。

同じ日時に、手法ページとサービスページも更新されている。施策の評価では、3ページとも 11/16 を変更日として前後を分ける必要がある（11/7〜12/4 の Search Console の数値は変更の前後をまたいでいる）。

## 2. 英語の会社案内（/company-profile）と日本語の会社概要（/about/profile.html）の差分

差分があることだけで誤りとは断定しない。役員・拠点・社名の説明は確認事項として残す。

| 項目 | 英語（https://tcd.jp/company-profile） | 日本語（https://tcd.jp/about/profile.html） | 区分 | 修正の候補 |
|---|---|---|---|---|
| 社名の由来 | TCD = Total Communicated Development in Design | TCD = Total Cultural Dynamism | **確認事項**（どちらが現在の正式な説明か） | 正式な説明に合わせる |
| 創業 | 1971 Takao Yamada founded Takao Yamada Design Company. | 1971年 山田崇雄デザイン事務所として大阪にて創業（沿革は「株式会社山田崇雄デザイン事務所を創業」） | **確認事項**（1971年の組織形態。日本語ページの中でも表と沿革で書き方が違う） | 英語に「in Osaka」を足す。形態は確認後に統一 |
| 改組 | 1977 reorganized … into TCD Corporation | 1977年 株式会社TCDに改組 | 一致 | — |
| 事業内容 | 5項目（"Building brand awareness and restricting brands." など） | 6項目（インナーブランディング支援を含む） | 内容の更新漏れ（英語にインナーブランディングがない）。"restricting" は "restructuring" の誤記の可能性 | 日本語の6項目に合わせて翻訳する |
| 拠点 | West Japan Region：芦屋（7-19 Kasuga-cho）／East Japan Region：銀座 | 東日本：東京（銀座）／西日本：大阪（道修町）／本社：芦屋 | **確認事項**（西日本の拠点の呼び方。英語に大阪・本社の表記がない） | 「Head Office: Ashiya／Tokyo Office: Ginza／Osaka Office: Doshomachi」の形にする案 |
| 電話・FAX | 芦屋に Fax あり | 日本語には Fax なし | 確認事項 | 現在の Fax 番号の有無を確認 |
| 資本金 | ¥50,000,000 | 5,000万円 | 一致 | — |
| 役員 | Chairman, President and Representative Director: Takao YAMADA／Director, Corporate officer: Seiji YAMASAKI／Director, Corporate officer: Yoshikatsu KAWAUCHI | 代表取締役会長 山田崇雄／代表取締役社長 山崎晴司／取締役副社長 川内祥克／取締役執行役員 田中恵子 | **確認事項**（英語の時点が古い可能性） | 日本語に合わせる場合の英訳案：Chairman and Representative Director／President and Representative Director／Executive Vice President／Director and Corporate Officer |
| 社員数 | 45 (as of May, 2016)、部門別内訳も2016年時点 | 54名（2026年4月現在）、部門別内訳 | 時点が違う（英語は2016年5月時点と明記） | 日本語の数値に更新 |
| 平均勤続年数 | 10 years | 8年 | 時点が違う | 同上 |
| 外国籍・職務経験 | Foreign nationals: 2, Experience of working: 3 | 記載なし | 確認事項 | 掲載を続けるか決める |
| 出身校 | 25校（日本語と一部異なる） | 25校程度（日本語と一部異なる） | 時点が違う | 日本語に合わせる |
| 加盟団体 | 6団体（"Kobe Association of Corporate Executives\" と末尾に記号） | 7団体（総合デザイナー協会など） | 表記の誤り（記号）。団体の対応は確認事項 | 記号を削除し、日本語に合わせる |
| パートナー | 記載なし | 有古特許事務所、Nomen | 英語に未掲載 | 掲載するか決める |
| 会社案内 PDF | Outline of TCD (PDF: 4.3Mb) | なし | 確認事項（PDF の時点） | PDF の内容を確認 |

第三者への情報提供では、日本語の会社概要の表記を使う（「第三者媒体への情報提供：文案」の資料）。英語のページは、上の確認事項が決まってから直す。
