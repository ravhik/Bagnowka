from pathlib import Path
import zipfile,hashlib,re
out=Path(__file__).resolve().parents[1]
def sha(a):return hashlib.sha256(a.read_bytes()).hexdigest()
za=out/'Bagnowka_D01.zip';listfile=out/'SHA256.txt'
assert (out/'06_Kontrola/Raport_D01.txt').exists()
assert 'Ran 12 tests' in (out/'06_Kontrola/testy_D01.txt').read_text(encoding='utf8')
for ref in re.findall(r'\]\(([^)]+)\)',(out/'00_CZYTAJ.md').read_text(encoding='utf-8-sig')):
 if not ref.startswith('https://'):assert (out/ref).exists(),ref
files=sorted(p for p in out.rglob('*') if p.is_file() and p not in [za,listfile] and p.suffix not in ['.pyc','.bak'] and p.name not in ['check.png','web.png','secrets.przyklad.yaml'])
listfile.write_text(''.join(sha(a)+'  '+a.relative_to(out).as_posix()+'\n' for a in files),encoding='utf8')
with zipfile.ZipFile(za,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for a in files+[listfile]:
  z.write(a,a.relative_to(out.parent).as_posix())
with zipfile.ZipFile(za) as z:
 assert z.testzip()==None
 for a in files:
  assert sha(a)==hashlib.sha256(z.read(a.relative_to(out.parent).as_posix())).hexdigest()
 print('ZIP zweryfikowany',len(z.namelist()),'plików',za.stat().st_size,sha(za))

