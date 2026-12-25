exec(open('/tmp/claude-0/s/686048721286/scratchpad/rep.py').read())
D='/home/user/ntraholic-vita-port/port/engine/'
edit(D+'app.cpp',[
 ('/* the picture that stays behind a page has no display on it */ ui_finger = true;','/* the picture that stays behind a page has no display on it */ if (id != L_WAY) { float over = 0; for (Page& p : pages) if ((p.flags & (P_SOLID | P_LIVE)) == (P_SOLID | P_LIVE)) over = std::max(over, p.in); a *= 1 - over; } ui_finger = true;'),
])
edit(D+'phone.cpp',[
 ('if (home) need.push_back({nullptr, "10", tired});','if (home) need.push_back({nullptr, "10", tired}); if (lil && !lock && need.empty()) need.push_back({nullptr, "All", false});'),
])
edit(D+'pad.cpp',[
 ('Item i = ui_item(id, b); ui_round(b, 10, fade(i.held ? C_PINK : C_INK, .9f * a)); ui_ring(b, 10, 1.5f, fade(i.held ? C_PINK : C_LINE, a)); ui_text(UF_BOLD, 19, b.mid().x, b.y + 27, text, fade(i.held ? C_INK : C_PAPER, a), MID); return i.hit; }',
  'Item i = ui_item(id, b); sk_box(b, i.held ? K_GREEN : K_WHITE, i.held ? K_LEAF : K_NAVY, a, 6, 1.8f, .9f); ui_text(UF_BOLD, 19, b.mid().x, b.y + 27, text, fade(K_WHITE, a), MID); return i.hit; } // small, like the game\'s questions'),
 ('if (fo.id && frameNo) { ui_corners(fo.b.in(4), C_PINK);','if (fo.id && frameNo) { Area m = fo.b.in(4); ui_corners({m.x + 1, m.y + 1.5f, m.w, m.h}, ink(0, .55f)); ui_corners(m, K_CYAN);'),
])
edit(D+'walk.cpp',[
 ('for (int i = 0; i < 24; i++) { float a = i * .2618f, b = a + .2618f; ui_line({x + r * cosf(a), y + r * .5f * sinf(a)}, {x + r * cosf(b), y + r * .5f * sinf(b)}, 2.5f, fade(C_PINK, markIn)); } }',
  'for (int k = 0; k < 2; k++) for (int i = 0; i < 24; i++) { float a = i * .2618f, b = a + .2618f, d = k ? 0 : 1.5f; ui_line({x + r * cosf(a), y + d + r * .5f * sinf(a)}, {x + r * cosf(b), y + d + r * .5f * sinf(b)}, k ? 2.5f : 3.5f, k ? fade(K_CYAN, markIn) : ink(0, .4f * markIn)); } }'),
])
