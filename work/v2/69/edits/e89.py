import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/render.cpp','  draw_vignette(c); draw_grade(c); }','  static const bool raw = getenv("NOGRADE") != nullptr; if (raw) return; /* tests: the colours as they are in the sprites */ draw_vignette(c); draw_grade(c); }')
