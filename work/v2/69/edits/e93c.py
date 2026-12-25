import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub, P
sub('engine/engine.h','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out);','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load = true); /* load: reads them, otherwise only which ones there are */')
sub('engine/loop.cpp','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load = true); static void chat_ready()','static void chat_ready()')
sub('engine/tailor.cpp','void res_all(const std::string& path, TypeInfo* t, std::vector<UObj*>& out, bool load); UObj* res_load(const std::string& path, TypeInfo* t); extern "C" Obj*','extern "C" Obj*')
