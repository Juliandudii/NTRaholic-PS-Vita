# the converter as it is, but notes how long each picture takes
import sys, time, os
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv.pop(1)); import convert as cv
LOG=os.environ['TIMES']; real=cv.convert
def timed(job):
    t=time.process_time(); r=real(job); t=time.process_time()-t; work=sum((cw*ch or 0)*sum(q*q for q in rates) for _,_,rates,_,_,_,cw,ch in job[3] or [])
    with open(LOG,'a') as f: f.write('%.2f\t%d\t%d\t%d\t%s\t%d\n'%(t,job[1],job[2],len(r),[p[3] for p in (job[3] or [])][:1],work))
    return r
cv.convert=timed; timed.__name__=timed.__qualname__='convert'; timed.__module__='convert'
cv.main()
