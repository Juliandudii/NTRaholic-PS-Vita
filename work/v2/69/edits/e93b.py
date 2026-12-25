import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
T='engine/tailor.cpp'
sub(T,'''void tailor_frame(float dt) {
''','''static void story_ahead(); static void story_soon(const std::string& name, const std::string& voices);
void tailor_frame(float dt) {
  story_ahead();
''')
sub(T,'  land_scene(s);','  story_soon("", ""); land_scene(s);')
