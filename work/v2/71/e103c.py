import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/land.cpp','beside = wait ? INT_MAX : g_texAsked + 6;','''
#ifdef __vita__
  const int few = 6;
#else
  static const int few = getenv("BESIDE") ? atoi(getenv("BESIDE")) : 6;
#endif
  beside = wait ? INT_MAX : g_texAsked + few; if (!all) g_landCoarse++;''')
sub('engine/land.cpp','extern int g_texAsked; static int beside;','extern int g_texAsked; int g_landCoarse; /* pictures in which a sharper square was still on its way */ static int beside;')
sub('host/main.cpp','if (getenv("LOADER")) LOG("[test]','if (extern int g_landCoarse; getenv("LOADER")) LOG("[test] surroundings: %d pictures with a square that was still coarse", g_landCoarse); if (getenv("LOADER")) LOG("[test]') if False else None
s=open(P+'host/main.cpp').read(); a='{ extern int g_late[3];'; assert s.count(a)==1
s=s.replace(a,'{ extern int g_landCoarse; if (getenv("LOADER")) LOG("[test] surroundings: %d pictures with a square that was still coarse", g_landCoarse); } '+a); open(P+'host/main.cpp','w').write(s); print('ok')
