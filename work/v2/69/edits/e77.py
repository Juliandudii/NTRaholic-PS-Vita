# e77: whoever taps through a chat doesn't start the next one by accident
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
Q='engine/phone.cpp'
sub(Q,'if (can && (wr.hit || (page_front() && ui_in.hit & (PB_SQUARE | PB_OK)))) { ui_sound(US_OK); press1(write); }','static double lastAt; const bool key = page_front() && ui_in.hit & (PB_SQUARE | PB_OK), fresh = ui_in.now - lastAt > .8; /* not one of the presses that hurried the last messages */ if (key) lastAt = ui_in.now; if (can && (wr.hit || (key && fresh))) { ui_sound(US_OK); press1(write); }')
