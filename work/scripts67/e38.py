import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/balcony.cpp','look_at({m.x, m.y - 14}, {300, 330}); }','look_at({m.x, m.y - 14}, sel == 2 ? V2{214, 300} : V2{300, 330}); /* beside the last box sits the cat */ }')
