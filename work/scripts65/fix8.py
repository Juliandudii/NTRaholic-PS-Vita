P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:80]); open(P+f,'w').write(s.replace(a,b))
sub('engine/arcade.cpp','static constexpr float X0 = F.x + 54, Y0 = F.y + 18, PITCH = 110;','static constexpr float X0 = 94, Y0 = 54, PITCH = 110;')
