# little helpers to write test scripts in the menus' own pixels
def tap(f,x,y): return ['%d finger 1 %d %d'%(f,2*x,2*y),'%d finger 1 up'%(f+6)]
def swipe(f,x0,y0,x1,y1,n=12): return ['%d finger 1 %d %d'%(f+i,2*(x0+(x1-x0)*i/n),2*(y0+(y1-y0)*i/n)) for i in range(0,n+1,2)]+['%d finger 1 up'%(f+n+2)]
def write(p,l): open(p,'w').write('\n'.join(l)+'\n')
