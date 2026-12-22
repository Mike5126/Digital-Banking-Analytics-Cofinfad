"""Download only missing source files and verify both against Mendeley v1."""
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request

root = Path(__file__).resolve().parents[1]
raw = root / 'data/raw'
raw.mkdir(parents=True,exist_ok=True)
for entry in json.loads((root/'scripts/source.json').read_text(encoding='utf-8-sig')):
    target = raw / entry['filename']
    temp = target.with_suffix('.part')
    if not target.exists():
        url = 'https://huggingface.co/datasets/luisdavidtrejosrojas/cofinfad/resolve/main/' + target.name
        with urllib.request.urlopen(url,timeout=120) as src, temp.open('wb') as dest:
            shutil.copyfileobj(src,dest)
    file = target if target.exists() else temp
    with file.open('rb') as stream:
        if hashlib.file_digest(stream,'sha256').hexdigest()!=entry['content_details']['sha256_hash']:
            raise ValueError(f'Unexpected content in {file.name}. Check the v1 release.')
    if file == temp:
        temp.rename(target)
    print(target.name,'OK')
