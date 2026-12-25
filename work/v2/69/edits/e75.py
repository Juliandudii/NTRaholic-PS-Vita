# e75: what was missed on the trip comes one after the other
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
F='engine/fixes.cpp'
sub(F,'static void event(O_TestSO* g,','static int coming; /* a story needs a few pictures until it is there */ static void event(O_TestSO* g,')
sub(F,'LOG("[trip] what was missed: %d", flag);','coming = 600; LOG("[trip] what was missed: %d", flag);')
sub(F,'if (place != g_sceneNo) { place = g_sceneNo; page = false; } if (story_on()) return 0;','if (place != g_sceneNo) { place = g_sceneNo; page = false; late = -1; coming = 0; } if (story_on()) { coming = 0; return 0; } if (coming > 0) { coming--; return 0; }')
sub(F,'if (!page && had[4] && (day > 11 || time) && (had[7] || day > 11) && (had[6] || !had[5]))','if (!page && had[4] && (had[6] || !had[5]) && (had[7] ? day > 11 || time : day > 11 && time))')
