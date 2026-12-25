import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/loop.cpp','void l2d_scene(bool begins); bool l2d_ahead();','// the bubbles, photos and answers of the chats: the original reads them all in the picture in which the first chat opens\nvoid res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out); static void chat_ready() { if (monos_of(&TI_conversation_script).empty()) return; std::vector<UObj*> v; res_all("msg", class_ti(C_GameObject), v); }\nvoid l2d_scene(bool begins); bool l2d_ahead();')
sub('engine/loop.cpp','int rest = load_rest(); spine_ready();','chat_ready(); int rest = load_rest(); spine_ready();')
sub('engine/loop.cpp','(int)(g_cardReads - wasCard));','(int)(g_cardReads - (g_cardReads < wasCard ? 0 : wasCard)));')
sub('engine/loop.cpp','const bool full = g_uiCorners > 4000 && page_any(); /* a large page is work enough for one picture, and nothing new can appear behind it */','const bool full = (g_uiCorners > 4000 && page_any()) || g_woken > 24; /* a large page is work enough for one picture, and nothing new can appear behind it; the same goes for a picture in which many things woke up */')
