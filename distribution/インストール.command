#!/bin/zsh
set -euo pipefail
exec 3>&1
cd "${0:A:h}"
SOURCE="$PWD/Text-to-Sub"
SUPPORT="$HOME/Library/Application Support/Text to Sub"
EXTENSIONS="$HOME/Library/Application Support/Adobe/CEP/extensions"
DEST="$EXTENSIONS/jp.kotoba.captions"
RELEASE="$SUPPORT/releases/0.4.0"
finish() { print '\nReturnキーで閉じます。' >&3; read -r reply; }
fail() { print "\nインストールを完了できませんでした。${1}" >&3; finish; exit 1; }
trap 'fail "ログを確認してください: $SUPPORT/install.log"' ZERR
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || fail 'この試用版はAppleシリコンMac専用です。'
[[ -f "$SOURCE/CSXS/manifest.xml" ]] || fail 'ZIPをすべて展開してから実行してください。'
APP='/Applications/Adobe Premiere Pro 2026/Adobe Premiere Pro 2026.app'
[[ -d "$APP" ]] || fail 'Premiere Pro 2026を標準の場所にインストールしてください。'
VERSION=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$APP/Contents/Info.plist")
[[ "$VERSION" == 26.5.2* ]] || fail "この試用版の対象は26.5.2です。検出: $VERSION"
if /usr/bin/pgrep -f '/Adobe Premiere Pro 2026.app/Contents/MacOS/' >/dev/null; then fail 'Premiereを終了してから実行してください。'; fi
if [[ -e "$DEST" || -L "$DEST" ]]; then
 [[ -L "$DEST" && "$(readlink "$DEST")" == "$SUPPORT"/releases/* ]] || fail '既存の別インストールが見つかりました。上書きしません。担当者にご連絡ください。'
fi
print 'Text to Sub 0.4.0 試用版'
print '専用環境へPython・依存ライブラリ・音声モデルをダウンロードします。'
print '接続先: GitHub / PyPI / Hugging Face。音声や原稿は送信しません。'
print '空き容量は8GB以上を推奨します。管理者権限は不要です。'
read -r 'answer?インストールを開始しますか？ [y/N] '
[[ "$answer" == [yY] ]] || exit 0
mkdir -p "$SUPPORT/tools" "$SUPPORT/python" "$SUPPORT/models" "$EXTENSIONS" "$SUPPORT/releases"
LOG="$SUPPORT/install.log"
exec 3>&1
exec >>"$LOG" 2>&1
print '実行環境を準備しています…（詳細はinstall.log）' >&3
UV="$SUPPORT/tools/uv"
if [[ ! -x "$UV" ]]; then
 /usr/bin/curl --proto '=https' --tlsv1.2 -fLsS --retry 3 https://github.com/astral-sh/uv/releases/download/0.8.22/uv-installer.sh -o "$SUPPORT/tools/uv-installer.sh"
 UV_UNMANAGED_INSTALL="$SUPPORT/tools" /bin/sh "$SUPPORT/tools/uv-installer.sh"
fi
export UV_PYTHON_INSTALL_DIR="$SUPPORT/python"
export UV_PYTHON_BIN_DIR="$SUPPORT/bin"
export UV_CACHE_DIR="$SUPPORT/cache"
"$UV" python install 3.11.13
[[ -x "$SUPPORT/venv/bin/python" ]] || "$UV" venv --python 3.11.13 "$SUPPORT/venv"
"$UV" pip install --python "$SUPPORT/venv/bin/python" -r "$SOURCE/engine/requirements-macos-arm64.lock"
print '音声モデルを準備しています…' >&3
"$SUPPORT/venv/bin/python" "$SOURCE/distribution/prepare.py" "$SUPPORT"
# Copy only packaged application files. Existing active release is not touched until setup succeeds.
STAGE=$(/usr/bin/mktemp -d "$SUPPORT/releases/.stage-XXXXXX")
/bin/cp -R "$SOURCE/." "$STAGE/"
"$SUPPORT/venv/bin/python" - "$STAGE" "$SUPPORT" <<'PY'
import json,pathlib,sys
stage,support=map(pathlib.Path,sys.argv[1:])
(stage/'local-config.json').write_text(json.dumps({'python':str(support/'venv/bin/python'),'model_dir':str(support/'models')}))
PY
exec 1>&3 2>&3
DEBUG=$(/usr/bin/defaults read com.adobe.CSXS.12 PlayerDebugMode 2>/dev/null || true)
if [[ "$DEBUG" != 1 ]]; then
 print '\nこの試用版は未署名です。CEP 12で未署名拡張の読み込みを許可する必要があります。'
 print 'この設定はText to Subだけでなく、他の未署名CEP拡張にも適用されます。'
 print '会社の規則で許可されない場合は中止し、IT担当者へ確認してください。'
 read -r 'permission?未署名拡張の読み込みを許可しますか？ [y/N] '
 [[ "$permission" == [yY] ]] || { print '設定は変更しませんでした。準備済み環境は再実行時に使えます。'; finish; exit 0; }
 /usr/bin/defaults write com.adobe.CSXS.12 PlayerDebugMode 1
 print '1' > "$SUPPORT/debug-enabled-by-installer"
fi
if [[ -d "$RELEASE" ]]; then /bin/mv "$RELEASE" "$RELEASE.backup-$(date +%Y%m%d%H%M%S)"; fi
/bin/mv "$STAGE" "$RELEASE"
[[ ! -L "$DEST" ]] || /bin/rm "$DEST"
/bin/ln -s "$RELEASE" "$DEST"
print '\nインストールが完了しました。'
print 'Premiereを起動し「ウィンドウ → エクステンション → Text to Sub」を開いてください。'
finish
