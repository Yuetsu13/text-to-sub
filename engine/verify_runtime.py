"""Load the exact alignment backend and Japanese segmenter before marking setup ready."""
import pathlib
import sys
import av
import budoux
import stable_whisper

model = pathlib.Path(sys.argv[1])
assert (model / 'model.bin').is_file()
assert budoux.load_default_japanese_parser().parse('字幕の動作確認です。')
stable_whisper.load_faster_whisper(str(model), device='cpu', compute_type='int8', cpu_threads=2)
print('準備が完了しました。', flush=True)
