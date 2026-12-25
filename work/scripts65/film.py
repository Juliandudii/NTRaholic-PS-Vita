# film.py: writes the scripts for the moving pictures (one shot every third frame = 20 pictures per second)
import math, os
T='/tmp/claude-0/s/686048721286/scratchpad/v2/65/film/f/'
def fin(f,x,y): return '%d finger 1 %d %d'%(f,round(x*2),round(y*2))
def up(f): return '%d finger 1 up'%f
def shots(n,a,b): return ['%d shot %s_%03d'%(f,n,i) for i,f in enumerate(range(a,b,3))]
def w(n,l,a,b):
    l=['20 load 2']+l+shots(n,a,b); l.sort(key=lambda s:int(s.split()[0])); open(T+n+'.txt','w').write('\n'.join(l)+'\n')
def smooth(t): return t*t*(3-2*t)
# capsule: token in, crank by finger, open
l=['460 state days 12','462 state money 900','464 more capsule '+' '.join(map(str,[1,1,0,1,0,1, 1,1,1,0,1,1, 0,1,0,0,1,0, 1,0,0,1,0,0]))+' 5 1 13 0 3 0','480 app capsule',fin(560,448,459),up(563)]
cm=(144.7,359); f=600
for i in range(66):
    a=-math.pi/2+smooth(i/65)*2.12*math.pi; l.append(fin(f+i,cm[0]+58*math.cos(a),cm[1]+58*math.sin(a)))
l+=[up(f+66),fin(748,448,206),up(751)]; w('capsule',l,552,830)
# scratch card
l=['460 state days 13','462 state money 900','464 more seed 12345','480 app lucky',fin(560,312,300),up(563)]
f=600; y=146
for row in range(3):
    top=140+row*92
    for k in range(4):
        for i in range(9):
            t=i/8; x=130+364*(t if k%2==0 else 1-t); l.append(fin(f,x,top+8+k*22+t*22)); f+=1
    l.append(up(f)); f+=3
w('lucky',l,552,f+90)
# record player: another tune, then a finger holds and turns the record
l=['460 state days 12','462 state money 900','480 app music']; l+=[fin(580,776,260),up(583)]
w('music',l,552,760)
# weather: the sign beside the day
l=['460 state days 9','462 state time 1','500 finger 1 1444 136','502 finger 1 up']
w('weather',['460 state days 12',fin(520,270,86),up(523),fin(640,776,470),up(643)],505,680)
# quick panel
l=['460 state days 12','462 more garden 1 5 1 0 0 0 2 6 1 0 0 0 4 4 1 0 0 0 1 2 4 0 0 0','464 more cat 6 1 11 12 3 4 2 1 0 0 0 0 1 0','470 scene 3']
for i in range(17): l.append(fin(720+i,480,4+smooth(i/16)*176))
l.append(up(737))
for i in range(25): l.append(fin(780+i,400-150*smooth(i/24),84))
l.append(up(805)); l+=[fin(830,814,68),up(833)]
for i in range(12): l.append(fin(870+i,480,150-140*smooth(i/11)))
l.append(up(882)); w('panel',l,705,912)
# shop
U='All UI/UI/idle_ui/'
l=['440 state days 12','462 state money 2300','470 hide '+U+'e_shopping/Scroll View/Viewport/Content/weirdo','500 show '+U+'e_shopping',fin(560,204,150),up(563),fin(600,776,456),up(603)]
w('shop',l,492,690)
# a save with its stamp
l=['460 state days 12','462 state money 2300','500 pad start','530 pad down','540 pad ok','600 pad ok']
w('save',l,570,760)
# planner
l=['460 state days 12','500 show '+U+'calendar']
for i in range(16): l.append(fin(570+i,700-430*smooth(i/15),330))
l.append(up(586))
for i in range(16): l.append(fin(640+i,300+430*smooth(i/15),330))
l.append(up(656)); w('plan',l,492,710)
