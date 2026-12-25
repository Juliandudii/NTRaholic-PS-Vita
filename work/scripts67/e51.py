import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67'); from sub import sub
sub('engine/weather.cpp','const V2 p = e.at(q.x0, q.top), r = e.at(q.x1, q.low);','const V2 p = e.at(q.x0 - 576.7f, q.top - 245), r = e.at(q.x1 - 576.7f, q.low - 245); /* counted from the middle of the scene */')
