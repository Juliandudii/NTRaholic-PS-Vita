import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('engine/tex.cpp','if (landMem.size() < (size_t)(p.to - p.from)) landMem.resize((size_t)(p.to - p.from));','if (const size_t n = (size_t)(p.to - p.from); landMem.size() < n) { std::vector<uint8_t>().swap(landMem); std::vector<uint8_t>(n).swap(landMem); }')
