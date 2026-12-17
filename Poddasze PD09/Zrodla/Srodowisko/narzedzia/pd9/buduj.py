import os,runpy

from inst_pd import *
runpy.run_module('inst_pd',run_name='__main__')
import bim_pd
bim_pd.build()
runpy.run_module('scena_pd',run_name='__main__')
print('Siatki OK',flush=True)
bim_pd.check()
