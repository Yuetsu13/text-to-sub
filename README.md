# Text to Sub

Premiere Pro用の日本語字幕生成パネル。原稿を基準に音声と時間を合わせ、字幕をタイムラインに追加します。

## 対応環境

- macOS / Premiere Pro 26.x（26.5.2で開発）
- CEP 12 / Python 3.9以上
- 署名前の開発版。Windowsには未対応です。

## 使い方

1. 「現在のタイムラインを選択」を押します。
2. TXT・DOCXを読み込むか、原稿を貼り付けます。
3. 「字幕を生成」で最大行数、文字数、空白の補完を設定します。
4. 「この設定で生成」を押します。SRTを自動保存し、字幕トラックを追加します。

原稿の文字を保持し、音声は時間合わせに使用します。短い空白は前の字幕の終了を延長して埋め、開始時刻は変えません。既存の字幕トラックは置き換えません。

作業用SRTは `~/Documents/text-to-sub/字幕` に保持します。プロジェクトを移動するときはSRTも一緒に保管してください。字幕枠による自動折り返しはPremiere側で幅やフォントサイズを調整してください。

## 開発版のセットアップ

このフォルダーを `~/Library/Application Support/Adobe/CEP/extensions/` 内に配置するか、そこからリンクします。CEP開発拡張を読み込める環境が必要です。このリポジトリはセキュリティ設定を自動変更しません。

`setup.command` を実行し、Python環境を準備します。Premiereの「ウィンドウ → エクステンション → Text to Sub」から開きます。最初の生成時に音声モデルを取得します。音声と原稿の処理はローカルで実行します。

音声書き出しには同梱のPCM 48kHz設定を使用します。Frame.ioのインストール場所には依存しません。設定値は従来の実機確認済みAIFF設定を維持しています。

## 開発とテスト

```sh
python -m unittest discover -s tests -p 'test_*.py'
node tests/host.test.cjs
```

Pythonテストには `engine/requirements.txt` の依存が必要です。ホストテストはPremiere APIの模擬試験です。音声対齐とSRT生成は実音声で確認しています。自動挿入の実機確認範囲は限定的です。グラフィック文字出力は互換性の問題により削除しました。

## 構成

- `index.html`, `panel.js`, `panel.css`: 日本語パネル
- `host/`: Premiereとの連携
- `engine/`: 原稿読み込み、音声対齐、字幕分割
- `tests/`: 個人データを含まないテスト
- `CSXS/manifest.xml`: CEP定義

本機のパス、音声、原稿、モデル、生成字幕はリポジトリに含めません。

## 使用プロジェクト

[stable-ts](https://github.com/jianfch/stable-ts)、[faster-whisper](https://github.com/SYSTRAN/faster-whisper)、[BudouX](https://github.com/google/budoux)、[Adobe CEP Samples](https://github.com/Adobe-CEP/Samples/tree/master/PProPanel)を参照・利用しています。`host/json2.js` は [JSON-js](https://github.com/douglascrockford/JSON-js) のPublic Domain実装です。各依存プロジェクトのライセンスは配布元を参照してください。

## 同僚向け試用パッケージ 0.4.0

`distribution/` に日語のインストール・アンインストール・案内を収録。配布ZIPではスクリプトを最上位に配置します。AppleシリコンMacとPremiere Pro 26.5.2に対象を限定し、uv 0.8.22でPython 3.11.13と固定した依存を専用フォルダーに準備します。未署名CEP読み込みの設定は影響を説明し、利用者の明示確認後に変更します。Gatekeeperは変更しません。

[uvのPython管理](https://docs.astral.sh/uv/guides/install-python/)と[Adobe CEP 12の開発拡張設定](https://github.com/Adobe-CEP/CEP-Resources/blob/master/CEP_12.x/Documentation/CEP%2012%20HTML%20Extension%20Cookbook.md)を参照しています。別のMacでの導入確認は配布先の初回試用で必要です。

試用版の独立Python 3.11環境で136秒の実音声を処理し、40件の1行字幕・原稿一致・重複なしを確認しました。9件のPythonテストとホスト模擬試験も通過。同梱設定のPR実書き出しと別Macでのインストーラー全工程は未確認です。
