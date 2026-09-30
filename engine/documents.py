"""Read only supported manuscript content; never execute document payloads."""
from pathlib import Path
import zipfile,xml.etree.ElementTree as ET

def read_script(filename):
    path=Path(filename)
    if path.suffix.lower()=='.txt':
        data=path.read_bytes()
        if data.startswith((b'\xff\xfe',b'\xfe\xff')):text=data.decode('utf-16')
        else:
            try:text=data.decode('utf-8-sig')
            except UnicodeDecodeError:text=data.decode('cp932')
    elif path.suffix.lower()=='.docx':
        with zipfile.ZipFile(path) as archive:
            info=archive.getinfo('word/document.xml')
            if info.file_size>20_000_000:raise ValueError('原稿が大きすぎます。')
            root=ET.fromstring(archive.read(info))
        ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
        text='\n'.join(''.join(node.text or '' for node in p.iter(ns+'t')) for p in root.iter(ns+'p'))
    else:raise ValueError('TXTまたはDOCXを選択してください。')
    if not text.strip():raise ValueError('原稿が空です。')
    return text.strip()
