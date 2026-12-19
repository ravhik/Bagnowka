"""python -X utf8 Srodowisko/narzedzia/pd10/buduj.py [bim|scena|cad|pakiet]"""
import os,sys,runpy
from pathlib import Path
tu=Path(__file__).resolve().parent
os.environ['BAG_PD10']='1'
sys.path.extend([str(tu.parent),str(tu.parent/'pd9')])
from punkty_pd10 import *

if __name__=='__main__':
    print(len(pts),'punktów,',len(M),'mebli,',len(V),'terminali')
    for zadanie in sys.argv[1:]:
        runpy.run_module({'bim':'bim_pd','scena':'scena_pd','cad':'cad_pd10','pakiet':'pakiet_pd10'}.get(zadanie,zadanie),run_name='__main__')
