"""Stage a CEP release using an explicit allowlist and offline runtime assets."""
import argparse
import hashlib
import json
import pathlib
import shutil

FILES = ['index.html', 'panel.js', 'panel.css', 'runtime-setup.cjs', 'text-editing.js', 'clipboard.cjs',
         'CSXS/manifest.xml', 'host/main.jsx', 'host/json2.js', 'presets/audio-48k.epr',
         'engine/run.py', 'engine/captions.py', 'engine/documents.py',
         'engine/setup_runtime.py', 'engine/verify_runtime.py', 'engine/requirements-py313.lock']


def stage(destination, wheels, model):
    root = pathlib.Path(__file__).resolve().parents[1]
    if destination.exists():
        raise ValueError('Use a fresh staging directory; never overwrite a signed release.')
    for relative in FILES:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / relative, target)
    assets = {}
    for directory, source in [('wheels', wheels), ('models/small', model)]:
        for file in sorted(source.iterdir()):
            if not file.is_file() or file.name.startswith('.'):
                continue
            if directory == 'wheels' and file.suffix != '.whl':
                continue
            target = destination / 'runtime' / directory / file.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target)
            assets[target.relative_to(destination).as_posix()] = hashlib.sha256(target.read_bytes()).hexdigest()
    relative = 'engine/requirements-py313.lock'
    assets[relative] = hashlib.sha256((destination / relative).read_bytes()).hexdigest()
    (destination / 'runtime/assets.json').write_text(json.dumps({'version': 1, 'sha256': assets}, indent=2))
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('destination', type=pathlib.Path)
    parser.add_argument('--wheels', type=pathlib.Path, required=True)
    parser.add_argument('--model', type=pathlib.Path, required=True)
    args = parser.parse_args()
    print(stage(args.destination, args.wheels, args.model))
