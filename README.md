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

音声書き出しにはPremiere付属Frame.ioのAIFFプリセットを参照します。この素材は配布物に含みません。プリセットがない環境では書き出しできません。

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
