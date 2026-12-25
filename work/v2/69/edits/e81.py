# e81: chats without small slips of the typist, like the stories
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
Q='engine/phone.cpp'
sub(Q,'int n = ui_wrap(UF_BOLD, 17, 208, w && !w->kids.empty() ? text_of(w->kids[0]) : "", tl.back());','int n = ui_wrap(UF_BOLD, 17, 208, w && !w->kids.empty() ? tidy(text_of(w->kids[0])) : "", tl.back());')
sub(Q,'ay += std::max(58.f, ui_wrap(UF_BOLD, 20, aw - 36, e, al[k]) * 27 + 26.f) + 16; }','ay += std::max(58.f, ui_wrap(UF_BOLD, 20, aw - 36, tidy(e), al[k]) * 27 + 26.f) + 16; }')
