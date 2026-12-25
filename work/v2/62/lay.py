import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61')
from evid import chip,S,KIND,FULL
for n,a,b in (('home',560,620),('spring',760,820),('street',760,820),('balcony',760,820),('phone',560,600)):
    p=[[int(x) for x in l.split()] for l in open(S+'v2/62/pcpix/%s.px'%n)]; p=[v for v in p if a<=v[0]<b][-1]; q=[[int(x) for x in l.split()] for l in open(S+'v2/60/px/%s.txt'%n)][-1]
    print(n,'PC     ',' '.join('%s %.2f'%(k,x/FULL) for k,x in zip(KIND,p[1:19]) if x)); print(n,'console',' '.join('%s %.2f'%(k,x/FULL) for k,x in zip(KIND,q[1:19]) if x),'corners',p[20],q[20])
