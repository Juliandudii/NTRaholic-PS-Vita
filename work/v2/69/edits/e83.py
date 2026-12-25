# e83: the legs of the walking figure are drawn one after the other: first the one that is further away
import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
Q='engine/walk.cpp'
sub(Q,'    if (i) for (int j : {0, 2}) { uint16_t q = (uint16_t)((i - 1) * 4 + j); for (int e : {0, 1, 5, 5, 4, 0}) net.idx.push_back((uint16_t)(q + e)); } }\n','  }\n  const int behind = fabsf(d.y) > .2f && d.y * n < 0 ? 2 : 0; for (int j : {behind, 2 - behind}) for (int i = 1; i < R; i++) { uint16_t q = (uint16_t)((i - 1) * 4 + j); for (int e : {0, 1, 5, 5, 4, 0}) net.idx.push_back((uint16_t)(q + e)); } // one leg after the other: the one that is lower on the screen is nearer\n')
