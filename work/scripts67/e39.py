import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
# art: petals on the sprites' grid, and one more small size
sub('art/make_pack.py','("_5", .8395 * 8 / 27)),','("_5", .8395 * 8 / 27), ("_6", .8395 * 16 / 81)),')
sub('art/make_pack.py','and three for the views from further away','and four for the views from further away')
sub('art/outdoors.py','PLANTS = {"radish": radish,','''def petal(k):
    """A cherry petal in the air, 0 seen from the side, 1 turned towards us."""
    s = Sheet(12, 9); c = dict(k=rgb("b8677d"), p=rgb("f2c4d4"), w=rgb("fbe3ea"), d=rgb("dca3b8")); s.rows(1, 1, ("..kkkkkkk.\\n.kwwpppppk\\nkpppppppdk\\n.kkpddddk.\\n...kkkkk..", "...kkkk...\\n.kkwwppkk.\\nkwwpppppdk\\nkppppppdk.\\nkpppppdddk\\n.kkddddkk.\\n...kkkk...")[k], c); return s


PLANTS = {"radish": radish,''')
sub('art/outdoors.py','JOBS = {**cat.JOBS, "cat_zed": zed,','JOBS = {**cat.JOBS, "cat_zed": zed, "petal0": lambda: petal(0), "petal1": lambda: petal(1),')
# engine: one place that chooses the size
sub('engine/gfx.cpp','return s = slot_sprite(slot, name); }','''return s = slot_sprite(slot, name); }
Sprite* scene_sprite(const char* name, float k, float& own) { // the smallest one that is large enough
  static const char* const END[] = {"_2", "", "_3", "_4", "_5", "_6"}; static constexpr float OWN[] = {2, 1, 2 / 3.f, 4 / 9.f, 8 / 27.f, 16 / 81.f}; int i = k > 1.25f ? 0 : 1; while (i && i < 5 && k < OWN[i + 1] * 1.04f) i++; own = OWN[i]; auto size = [&](int j) { char n[40]; snprintf(n, sizeof n, "%s%s", name, END[j]); return port_sprite(n); };
  if (!g_near) for (int j : {i - 1, i + 1}) if (j >= 0 && j < 6) if (Sprite* q = size(j)) tex_soon(q->tex, nullptr); /* the next ones are there when the view moves */ return size(i); }''')
