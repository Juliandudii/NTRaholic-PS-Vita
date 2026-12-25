import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
import re
p='/home/user/ntraholic-vita-port/port/host/bot.cpp'; s=open(p).read(); i=s.index('void bot_now('); j=s.index('{',i)
s=s[:j+1]+' if (walk_on()) if (Camera* c = main_camera()) { V2 f = walk_feet(); V3 q = cam_world_to_screen(c, {f.x, f.y, 0}); LOG("[man] %d at %.3f,%.3f on the screen %.0f,%.0f size %.2f", g_frame, (double)f.x, (double)f.y, (double)q.x / 2, 540 - (double)q.y / 2, (double)c->size); }'+s[j+1:]; open(p,'w').write(s)
