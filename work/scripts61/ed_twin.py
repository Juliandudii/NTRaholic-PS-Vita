import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
t=F('/home/user/ntraholic-vita-port/port/host/moc_twin.cpp')
t.r("const size_t z = moc3_size(m); return moc3_init(m, new uint64_t[z / 8 + 8], z); }",
"""const size_t z = moc3_size(m); uint64_t* mem = new uint64_t[z / 8 + 8];
#ifdef MAIN
  static int turn; if (++turn & 1) { memset(mem, 0, z); Moc3Model* r = moc3_begin(m, mem); for (int i = 0; i < turn % 8; i++) moc3_rest(r, 700); moc3_seen(r); return r; } // every other figure in small steps that are interrupted somewhere, as in the game
#endif
  return moc3_init(m, mem, z); }""")
t.w()
