"""Build the colleague trial ZIP from an explicit application allowlist."""
import pathlib,sys,zipfile,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
output=pathlib.Path(sys.argv[1]);output.parent.mkdir(parents=True,exist_ok=True)
files=['index.html','panel.js','panel.css','README.md','CSXS/manifest.xml','host/main.jsx','host/json2.js','presets/audio-48k.epr','engine/run.py','engine/captions.py','engine/documents.py','engine/requirements.txt','engine/requirements-macos-arm64.lock','distribution/prepare.py']
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
 for rel in files:z.write(root/rel,'Text-to-Sub_0.4.0_試用版/Text-to-Sub/'+rel)
 for name in ['インストール.command','アンインストール.command','はじめに.txt']:
  z.write(root/'distribution'/name,'Text-to-Sub_0.4.0_試用版/'+name)
output.with_suffix('.sha256').write_text(hashlib.sha256(output.read_bytes()).hexdigest()+'  '+output.name+'\n')
print(output)
