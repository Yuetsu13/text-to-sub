"""Download and validate the trial runtime without modifying system Python."""
import pathlib,sys
from faster_whisper import WhisperModel
import stable_whisper,budoux,av
support=pathlib.Path(sys.argv[1])
WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2,download_root=str(support/'models'))
assert budoux.load_default_japanese_parser().parse('字幕の動作確認です。')
print('実行環境とモデルの確認が完了しました。',flush=True)
