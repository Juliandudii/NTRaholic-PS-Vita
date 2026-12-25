import sys, multiprocessing; sys.path.insert(0,'/home/user/ntraholic-vita-port/port/art'); sys.path.insert(0,'/home/user/ntraholic-vita-port/converter')
import numpy as np, goods, outdoors, props
def f(j):
    m, n = j
    s = sys.modules[m].JOBS[n](); c = len(np.unique(s.px.reshape(-1, 4), axis=0))
    try: s.drawn(1.0); ok = ''
    except AssertionError as e: ok = 'FAILS ' + str(e)
    return m, n, s.w, s.h, c, ok
jobs = [(m, n) for m in ('goods', 'outdoors', 'props') for n in sys.modules[m].JOBS]
with multiprocessing.get_context('fork').Pool(4) as p: r = p.map(f, jobs, 4)
print(len(r)); print([x for x in r if x[5]]); print(sorted(r, key=lambda x: -x[4])[:8])
