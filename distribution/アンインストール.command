#!/bin/zsh
set -euo pipefail
SUPPORT="$HOME/Library/Application Support/Text to Sub"
DEST="$HOME/Library/Application Support/Adobe/CEP/extensions/jp.kotoba.captions"
print 'Premiereを終了してください。プラグインの登録を解除します。'
print 'モデル、ログ、生成字幕は削除しません。'
read -r 'answer?登録を解除しますか？ [y/N] '
[[ "$answer" == [yY] ]] || exit 0
if [[ -L "$DEST" && "$(readlink "$DEST")" == "$SUPPORT"/releases/* ]]; then
 /bin/rm "$DEST"
 print '登録を解除しました。再インストールで復元できます。'
else
 print 'このインストーラーで登録したプラグインが見つかりません。変更しませんでした。'
fi
if [[ -f "$SUPPORT/debug-enabled-by-installer" ]]; then
 print 'インストール時に未署名CEP拡張の読み込みを許可しました。'
 print '解除すると他の未署名CEP拡張も読み込めなくなります。'
 read -r 'answer?未署名拡張の読み込み許可を解除しますか？ [y/N] '
 if [[ "$answer" == [yY] ]]; then
  /usr/bin/defaults delete com.adobe.CSXS.12 PlayerDebugMode 2>/dev/null || true
  /bin/rm "$SUPPORT/debug-enabled-by-installer"
 fi
fi
print 'Returnキーで閉じます。'; read -r reply
