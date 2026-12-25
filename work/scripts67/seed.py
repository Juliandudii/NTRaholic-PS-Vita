# seeds whose day 12 (Friday), at the given time of day, has the wanted weather and the cat on the railing
M=0xffffffff
def mix(a,b=0,c=0):
    h=(a*2654435761&M)^((b+0x9E3779B9&M)*0x85EBCA6B&M)^((c+0x7F4A7C15&M)*0xC2B2AE35&M); h^=h>>15; h=h*0x85EBCA6B&M; h^=h>>13; h=h*0xC2B2AE35&M; return h^h>>16
part=lambda h:(h>>8)/16777216
def day_sky(s,d):
    r=part(mix(s,d,71)); k=0 if r<.42 else 1 if r<.62 else 2 if r<.82 else 3 if r<.89 else 4
    p=part(mix(s,d-1,71)); return 2 if k==3 and .82<=p<.89 else k
def sky(s,d,t):
    k=day_sky(s,d); r=part(mix(s,d*4+t,72))
    return [0 if r<.85 else 1,1 if r<.75 else 0,2 if r<.78 else 0 if r<.9 else 4,3 if r<.6 else 2,(0 if r<.6 else 4) if t==1 else 4 if r<.8 else 1][k]
def cat(s,d,t):
    k=sky(s,d,t); p={3:.5,2:.65}.get(k,1); return part(mix(s,d*4+t,81))<p
for t in (0,2):
    for want,n in enumerate(('sun','breeze','rain','storm','fog')): print(t,n,next(s for s in range(1000,99999) if sky(s,12,t)==want and cat(s,12,t)))
assert ''.join('SBRTF'[sky(12345,d,0)] for d in range(4,12))=='SRRSBSSB'
