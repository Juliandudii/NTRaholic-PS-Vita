import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/land.cpp',' bool land_bath() { return land && land == inn[1]; }','')
sub('engine/land.cpp','const std::vector<Renderer*>* land_around() {','bool land_bath() { return land && land == inn[1]; }\nconst std::vector<Renderer*>* land_around() {')
