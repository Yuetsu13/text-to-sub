# Text to Sub

Premiere Pro用の日本語字幕生成パネル。原稿を基準に音声と時刻を合わせ、字幕をタイムラインに追加します。最新版は **0.7.4** です。

## ダウンロードとインストール

[最新版の配布ファイル](https://github.com/Yuetsu13/text-to-sub/releases/latest)から `Text-to-Sub_0.7.4_macOS.zip` をダウンロードしてください。GitHubの「Source code」はインストール用パッケージではありません。

1. [ZXP Installer](https://aescripts.com/learn/post/zxp-installer)をインストールします。
2. Premiere Proを終了し、配布ZIPを解凍します。
3. 初回は同梱の `python-3.13.16-macos11.pkg` をインストールします。
4. ZXP Installerに `Text to Sub.zxp` をドラッグ＆ドロップします。
5. Premiere Proの「ウィンドウ → エクステンション → Text to Sub」を開きます。
6. 初回の自動準備が完了するまで待ちます。

詳細は [README.txt](README.txt) を参照してください。更新時はPythonの再インストールは不要です。

## 対応環境

- Appleシリコン搭載Mac（M1以降）、macOS 14以降
- Premiere Pro 26.x（動作確認済み：26.5.2）
- 同梱の公式Python 3.13、空き容量の目安5GB以上

Intel MacとWindowsには対応していません。ZXPは自己署名証明書で署名し、Pythonは公式の署名・公証済みインストーラをそのまま同梱しています。Adobeによる製品審査やZXP自体のApple公証を意味するものではありません。別のMacでのインストール全工程は未検証です。

## 使い方

1. 「現在のタイムラインを選択」を押します。
2. TXT・DOCXを読み込むか、原稿を貼り付けます。
3. 最大行数、文字数、字幕間の空白、文末の句点の表示を設定します。
4. 「この設定で生成」を押します。

原稿の文字を基準にし、音声は時刻の決定に使用します。「。」は字幕の必須区切りです。句点を残さない設定では、時間合わせの後に文末の句点だけを削除します。長文は指定文字数に合わせて分割します。

短い空白を埋める設定では、前の字幕の終了を延長し、次の字幕の開始は変えません。既存の字幕トラックは置き換えず、新しいトラックへ追加します。生成SRTは `~/Documents/text-to-sub/字幕` に保存します。

音声モデルと依存パッケージは配布物に同梱しています。初回準備はオフラインで行い、音声と原稿の処理はローカルで実行します。

## 0.7.4 の変更

- 文全体がゼロ秒に位置合わせされた場合、小さな処理窓で再試行し、句点の区切りを維持します。
- 生成失敗時に、エンジンから返された具体的な原因を表示します。
- 原稿編集へ戻るたびに編集用ショートカットとフォーカスを再設定します。
- Ctrl／Commandの編集操作と、選択範囲を変えない右クリックメニューを追加しました。

## 開発と検証

```sh
python -m unittest discover -s tests -p 'test_*.py'
node tests/host.test.cjs
node tests/text-editing.test.cjs
node tests/panel-editing.test.cjs
```

Pythonテストには `engine/requirements-py313.lock` の依存が必要です。ホストと編集UIの自動テストには模擬環境を使用します。実音声での生成と、空の専用環境からの依存インストール・モデル読み込みを確認しています。

`distribution/build_zxp.py` は明示したファイルだけを配布用フォルダーにコピーします。wheelとモデルを用意し、作成したフォルダーをAdobeのZXPSignCmdで署名します。証明書・パスワード・個人の原稿や音声・生成字幕はリポジトリに含めません。大容量の配布ZIPはReleasesで配布します。

## 使用プロジェクト

[stable-ts](https://github.com/jianfch/stable-ts)、[faster-whisper](https://github.com/SYSTRAN/faster-whisper)、[BudouX](https://github.com/google/budoux)を使用しています。[Adobe CEP Samples](https://github.com/Adobe-CEP/Samples/tree/master/PProPanel)を参照しています。`host/json2.js` は [JSON-js](https://github.com/douglascrockford/JSON-js) のPublic Domain実装です。各依存プロジェクトのライセンスは配布元を参照してください。
