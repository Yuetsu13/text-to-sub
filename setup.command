#!/bin/zsh
set -e
cd "$(dirname "$0")"
mkdir -p runtime
print '字幕の実行環境を準備しています。初回は数分かかります。'
if ! /usr/bin/python3 -m venv runtime/venv > runtime/setup.log 2>&1; then
 print '実行環境を作成できませんでした。runtime/setup.log を確認してください。'; exit 1
fi
if ! runtime/venv/bin/python -m pip install -r engine/requirements.txt >> runtime/setup.log 2>&1; then
 print '必要な機能を取得できませんでした。ネットワーク接続と runtime/setup.log を確認してください。'; exit 1
fi
runtime/venv/bin/python - <<'PY'
import pathlib,json
p=pathlib.Path.cwd()
(p/'local-config.json').write_text(json.dumps({'python':str(p/'runtime/venv/bin/python'),'model_dir':str(p/'runtime/models')}))
PY
print '準備が完了しました。Premiere のパネルを開き直してください。'
