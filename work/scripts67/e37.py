import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/balcony.cpp','if (q < .5f) sk_px("fx_spark", o.x + (part(life_mix((uint32_t)n, 3)) * 20 - 10) * unit(), o.y - (3 + part(life_mix((uint32_t)n, 4)) * 9) * unit(), a * sinf(q * 6.283f)); }',
 'if (q < .5f) { const V2 g{o.x + (part(life_mix((uint32_t)n, 3)) * 20 - 10) * unit(), o.y - (3 + part(life_mix((uint32_t)n, 4)) * 9) * unit()}; ui_push(g, std::min(1.f, unit() / ART)); sk_px("fx_spark", g.x, g.y, a * sinf(q * 6.283f)); ui_pop(); } }')
