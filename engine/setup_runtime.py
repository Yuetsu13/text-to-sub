"""Prepare an isolated runtime from bundled wheels; never modify signed extension files."""
import argparse
import fcntl
import hashlib
import json
import os
import pathlib
import platform
import subprocess
import sys
import venv


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def prepare(root, support):
    if sys.version_info[:2] != (3, 13) or platform.system() != 'Darwin' or platform.machine() != 'arm64':
        raise RuntimeError('AppleシリコンMacと公式Python 3.13が必要です。')
    manifest_path = root / 'runtime' / 'assets.json'
    manifest = json.loads(manifest_path.read_text())
    fingerprint = hashlib.sha256(manifest_path.read_bytes() + sys.version.encode() + sys.executable.encode()).hexdigest()
    environment = support / 'environments' / fingerprint[:20]
    python = environment / 'bin' / 'python3'
    ready = environment / 'ready.json'
    support.mkdir(parents=True, exist_ok=True)
    with (support / 'setup.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError('別のパネルで初期設定中です。完了後にもう一度お試しください。')
        if python.exists() and ready.exists():
            try:
                if json.loads(ready.read_text()).get('fingerprint') == fingerprint:
                    return dict(python=str(python), model_dir=str(root / 'runtime' / 'models'), offline=True)
            except (ValueError, OSError):
                pass
        print('同梱ファイルを確認しています…', flush=True)
        for relative, expected in manifest['sha256'].items():
            asset = (root / relative).resolve()
            if not asset.is_relative_to(root.resolve()) or digest(asset) != expected:
                raise RuntimeError('同梱ファイルが破損しています。プラグインを再インストールしてください。')
        print('初回の準備をしています…', flush=True)
        # Reuse an interrupted environment in place. Moving a venv invalidates its scripts.
        venv.EnvBuilder(with_pip=True, symlinks=True).create(environment)
        env = dict(os.environ, PIP_CONFIG_FILE=os.devnull, PYTHONNOUSERSITE='1',
                   HF_HUB_OFFLINE='1', HF_HUB_DISABLE_XET='1',
                   NUMBA_CACHE_DIR=str(support / 'numba'))
        for name in ('PYTHONHOME', 'PYTHONPATH', 'PIP_TARGET', 'PIP_PREFIX', 'PIP_USER'):
            env.pop(name, None)
        subprocess.run([str(python), '-I', '-m', 'pip', 'install', '--no-index',
                        '--disable-pip-version-check', '--no-cache-dir', '--only-binary=:all:',
                        '--find-links', str(root / 'runtime' / 'wheels'),
                        '-r', str(root / 'engine' / 'requirements-py313.lock')],
                       check=True, env=env)
        subprocess.run([str(python), '-I', '-m', 'pip', 'check'], check=True, env=env)
        print('音声モデルを確認しています…', flush=True)
        subprocess.run([str(python), '-I', str(root / 'engine' / 'verify_runtime.py'),
                        str(root / 'runtime' / 'models' / 'small')], check=True, env=env)
        temporary = ready.with_suffix('.tmp')
        temporary.write_text(json.dumps({'fingerprint': fingerprint}))
        temporary.replace(ready)
    return dict(python=str(python), model_dir=str(root / 'runtime' / 'models'), offline=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--support', required=True, type=pathlib.Path)
    args = parser.parse_args()
    result = prepare(pathlib.Path(__file__).resolve().parents[1], args.support)
    print('TEXT_TO_SUB_READY=' + json.dumps(result), flush=True)
