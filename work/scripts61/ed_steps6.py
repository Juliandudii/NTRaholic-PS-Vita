import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts61'); from ed import F
t=F('tex.cpp')
t.r("""  } t->rev = ++revs; static std::vector<uint32_t> b; uint32_t* to; const size_t row = (size_t)(w + 7) & ~(size_t)7;
#ifdef __vita__
  to = (uint32_t*)t->direct;
#else
  b.assign(row * (size_t)n, 0); to = b.data() - row * (size_t)(t->ph - y - n);
#endif
""","""  } t->rev = ++revs;
#ifdef __vita__
  const size_t row = (size_t)(w + 7) & ~(size_t)7; uint32_t* to = (uint32_t*)t->direct;
#else
  const size_t row = (size_t)w; static std::vector<uint32_t> b; b.resize(row * (size_t)n); uint32_t* to = b.data() - row * (size_t)(t->ph - y - n);
#endif
""")
t.r("glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glPixelStorei(GL_UNPACK_ROW_LENGTH, (GLint)row); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, t->ph - y - n, w, n, GL_RGBA, GL_UNSIGNED_BYTE, b.data()); glPixelStorei(GL_UNPACK_ROW_LENGTH, 0);","glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, t->ph - y - n, w, n, GL_RGBA, GL_UNSIGNED_BYTE, b.data());")
t.w()
