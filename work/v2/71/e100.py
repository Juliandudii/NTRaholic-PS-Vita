import sys; sys.path.insert(0,'/tmp/claude-0/s/686048721286/scratchpad/scripts67')
from sub import sub
sub('vita/main.cpp','int _newlib_heap_size_user = 72 << 20;','int _newlib_heap_size_user = 80 << 20;')
sub('vita/main.cpp','MANAGED_HEAP = 80u << 20;','MANAGED_HEAP = 72u << 20;')
sub('runtime/gc.cpp','return since > (black ? 3 : 40) * MB ||','return since > (black ? 3 : 32) * MB ||')
print('ok')
