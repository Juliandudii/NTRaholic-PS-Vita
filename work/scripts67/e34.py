import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/skin.cpp','if (day) ui_text(UF_BOLD, 19 * z, x, y + 14.5f * z, std::to_string(day), fade(K_WHITE, a), MID); }','if (day) { ui_push({x, y}, z); ui_text(UF_BOLD, 19, x, y + 14.5f, std::to_string(day), fade(K_WHITE, a), MID); ui_pop(); } }')
