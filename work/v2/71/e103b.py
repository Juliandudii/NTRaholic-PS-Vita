import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/space.h','bool untidy = false; static constexpr','bool untidy = false; int tidied = -1; /* in this frame it was looked through already, and nothing was given back since */ static constexpr')
sub('engine/space.h','void tidy(int now) { if (!untidy || row.empty()) return; untidy = false;','void tidy(int now) { if (!untidy || tidied == now || row.empty()) return; untidy = false; tidied = now;')
sub('engine/space.h','rest = sum - size; first = a; last = b; } }','rest = sum - size; first = a; last = b; if (!rest && least == 0) break; /* free and just as large as wanted */ } }')
sub('engine/space.h','p.by = nullptr; untidy = true; }','p.by = nullptr; untidy = true; tidied = -1; }')
print('ok')
