# ORBITAL 引き継ぎメモ（Claude → Codex）

旧サイト https://m2026a.github.io/intelligence-suite/ を刷新した新サイト **ORBITAL** です。
Claude がローカルで編集・改良し、ここまでコミットしました。**push はしていません。**
Codex には「評価・検証 → GitHub へのアップロード」をお願いします。

- 作業フォルダ: `D:\Google Drive\orbital`（`.git` はファイルで、実体は `D:\Projects\git\orbital.git`）
- ブランチ: `main` / リモート: 未設定
- コミット者: `m2026a <m2026a@users.noreply.github.com>`（このリポジトリだけの設定）
- 旧サイト（intelligence-suite リポジトリ）は**触らずに残す**方針です。

## 1. 何を変えたか（コミット順）

| コミット | 内容 |
|---|---|
| 535f133 | 旧サイト一式を取り込み（基準点） |
| 972f24c / 9bff86a | トップページ刷新、ORBITAL ロゴ（`assets/logo.svg`, `favicon.svg`）、`generate_index.py` 書き換え |
| a57d822 | 全ツールに共通ヘッダー（`apply_shell.py`, `assets/orbital-shell.css`）、`run.yml` に適用ステップ追加 |
| ea979c9 | ニュース系10ツールのテーマ（`assets/orbital-news.css`, `orbital-news.js`） |
| 1973525 | 残り13ツール（ニュース互換6 + 独自7、`assets/orbital-base.css`） |
| d08130a | 独自7ツールのタブ・入力欄の統一、`assets/orbital-base.js` |
| 280facf | **翻訳の不具合修正**（`orbital_translate.py`、19ファイルの import 差し替え） |
| 02bbddd | **30日より古い記事を除外**（`orbital_freshness.py`）、翻訳キャッシュを Actions で保存 |
| 7191a0e / 9bc0f07 | ニュース系15ツールの冒頭に「今日の要点」、スマホのタブ崩れ修正 |

### 仕組みの要点
- 各ツールの記事収集・抽出ロジックは**変更していません**（ツールごとに条件がバラバラなため）。
  見た目は、ツールが HTML を出した**後**に `apply_shell.py` が差し込みます（マーカー付きで、何度実行しても同じ結果）。
- Actions の流れ: group1〜4 で各ツール実行 → commit ジョブで `apply_shell.py` → `generate_index.py` → commit & push。
- ツール側の Python で変えたのは2点だけです。
  1. `from deep_translator import GoogleTranslator` を共通の `orbital_translate.GoogleTranslator` に差し替え（同じ使い方の互換クラス）
  2. ニュース系15ツールの `main()` で、記事収集の直後に `items = drop_stale(items)` を1行追加

## 2. 重点的に検証してほしいこと

1. **翻訳が Actions 上で動くか（最重要）**
   - 旧サイトでは海外記事の翻訳が **0件** でした。deep-translator が使う `translate.google.com/m` が 429 を返すためです。
   - 新しい窓口 `translate.googleapis.com/translate_a/single?client=gtx` はローカルで動作確認済みです（ai_plus で 134/134 件）。
   - ただしこの窓口も負荷をかけると 429 になります。その対策として、0.25秒間隔・429 が4回続いたらその回は打ち切り・キャッシュ保存を入れています。
   - 確認方法: Actions のログに `ORBITAL: 翻訳サーバーの回数制限に達した` が出ていないか。出力 HTML の `lang-ja` に日本語が入っているか。
   - 初回は一部英語のまま残る可能性があります。2回目以降は `*/output/translate_cache.json` が効いて減るはずです。
2. **Actions が最後まで通るか**: `run.yml` の artifact に `translate_cache.json` を追加し、commit ステップで `git add */output/translate_cache.json` を追加しました。
3. **表示確認**: トップ `index.html` と各ツールを、スマホ幅（375px）と PC 幅で確認してください。Claude 側では全131ページで横はみ出しなしを確認済みです。
4. **古い記事の除外**: `orbital_freshness.MAX_AGE_DAYS = 30`。ヘルスは独自設定（120日）があるため対象外です。

## 3. アップロード手順（案）

1. GitHub に新しいリポジトリ `m2026a/orbital` を作成（public、空のまま）
2. `git remote add origin https://github.com/m2026a/orbital.git` → `git push -u origin main`
3. リポジトリ設定
   - Settings → Pages → Source: `Deploy from a branch`、`main` / `/ (root)`
   - Settings → Actions → General → Workflow permissions: **Read and write**（`run.yml` が自分で push するため）
4. Actions タブから「HTMLを更新する」を手動実行（workflow_dispatch）し、成功と翻訳結果を確認
5. https://m2026a.github.io/orbital/ で表示確認

`assets/` フォルダと、ルートの `orbital_translate.py` / `orbital_freshness.py` / `apply_shell.py` は必須です（ないとツールが動きません）。

## 4. 既知の注意点

- `executive_signal/config/__pycache__/*.pyc` が旧リポジトリから引き継いで追跡されています（害はないので未処理）。
- 宝塚B（`takarazuka_info_B`）は公演スケジュール中心のため「今日の要点」は付けていません。
- ローカル実行時は Windows では `PYTHONIOENCODING=utf-8 PYTHONUTF8=1` が必要です（cp932 エラー回避）。
- ウォッチハブの一部カテゴリは「取得結果がまだありません」というダミー記事になります（元からの挙動）。

## 5. 追記（2026-12-06 Claude）

### 未 push のコミット
- `c3b3a63` Takarazuka: keep long-running items and the troupe filter row
  - 宝塚2ツール（`takarazuka_info_B`, `takarazuka_information_suite`）から `drop_stale()` を外しました。
    公演案内・お知らせは長く有効なのに、30日で切られて 81→59件 / 78→58件 に減っていました。
  - `assets/orbital-news.js`: 絞り込み行が3行以上のときだけ「詳細な絞り込み」に畳むようにしました（宝塚Bの「組」行を常に表示）。
  - origin/main（fb8bb01）の上に積んであり、fast-forward で push できます。

### お願い
1. `git push origin main`
2. Actions「HTMLを更新する」を手動実行して成功を確認
3. 公開サイトで宝塚B のメイン（約81件）と組別（各組の件数が旧サイト並み）、「組」の絞り込み行が出ていることを確認

### 翻訳の確認結果（fb8bb01 の Actions 実行分）
海外記事は ai_plus 129/129、it_plus 100/100、smart_news 450/450、pc 135/135、market 67/67、memory 55/55、gadget 70/70 が翻訳済みで、**Actions 上でも動いています**。
camera は 40/128 ですが、これはツール側の設定 `camera_industry_suite/shared/config.json` の `translate_top_n: 40`（上位40件のみ翻訳）による元からの仕様です。
