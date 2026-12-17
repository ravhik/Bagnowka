from baza import *
import pymupdf as fitz,base64
d=load(qa/'dane_D01.json')
plans={}
for k in sorted((out/'05_CAD/PDF').glob('*.pdf')):
 p=fitz.open(k)[0];m=72/25.4
 pix=p.get_pixmap(matrix=fitz.Matrix(1.9,1.9),clip=(0,10*m,400*m,410*m))
 plans[k.stem]='data:image/png;base64,'+base64.b64encode(pix.tobytes('png')).decode()
data=dict(rooms={k:r['nazwa'] for k,r in rooms.items()},plans=plans,tables={k:d[k] for k in ['Punkty','Połączenia','Obwody','Sceny','Klawisze','Rezerwa 30 proc','Zmiany']})
tpl=read(src/'podglad.html')
save(out/'00_Podglad_D01.html',tpl.replace('/*DANE*/',json.dumps(data,ensure_ascii=False).replace('</','<\\/')))

