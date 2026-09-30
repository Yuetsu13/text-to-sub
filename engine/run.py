import argparse,json,os,pathlib,sys,traceback
from documents import read_script
from captions import generate,srt,refine_onsets

def main():
    ap=argparse.ArgumentParser();ap.add_argument('job');args=ap.parse_args()
    job=json.loads(pathlib.Path(args.job).read_text());target=pathlib.Path(job['result_dir']);target.mkdir(parents=True,exist_ok=True)
    model_dir=pathlib.Path(job.get('model_dir',pathlib.Path(__file__).resolve().parent.parent/'runtime/models'))
    os.environ['HF_HOME']=str(model_dir); os.environ['HF_HUB_DISABLE_XET']='1';os.environ['NUMBA_CACHE_DIR']=str(target.parent/'numba')
    def status(t):print(t,flush=True)
    source=read_script(job['script'])
    if 'alignment' in job:
        aligned=json.loads(pathlib.Path(job['alignment']).read_text())
    else:
        status('音声モデルを準備しています…')
        import stable_whisper
        from faster_whisper.audio import decode_audio
        model=stable_whisper.load_faster_whisper('small',device='cpu',compute_type='int8',cpu_threads=6,download_root=str(model_dir))
        status('音声と原稿の位置を合わせています…')
        audio=decode_audio(job['audio'],sampling_rate=16000)
        result=model.align(audio,source,language='ja',regroup=False)
        if result is None:raise ValueError('位置合わせが完了しませんでした。')
        result.save_as_json(str(target/'alignment.json'))
        aligned=json.loads((target/'alignment.json').read_text())
        status('発話の開始位置を確認しています…')
        segments,_=model.transcribe_original(audio,language='ja',beam_size=5)
        checks=[dict(text=s.text,start=s.start,end=s.end) for s in segments]
        aligned,changes=refine_onsets(aligned,checks)
        (target/'onset-check.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2))
    status('日本語の区切りと表示時間を調整しています…')
    cues,warnings=generate(aligned,source,**job['settings'])
    (target/'字幕.srt').write_text(srt(cues),encoding='utf-8-sig')
    (target/'result.json').write_text(json.dumps(dict(cues=cues,warnings=warnings),ensure_ascii=False,indent=2))
    status('字幕の生成が完了しました。')
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('処理できませんでした。設定と入力ファイルを確認してください。',flush=True)
        traceback.print_exc(file=sys.stderr);sys.exit(1)
