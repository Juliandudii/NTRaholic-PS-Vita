# stops at the first null reference thrown below a given function and prints the source line
import gdb,sys
fn=gdb.parameter('args') and None
class B(gdb.Breakpoint):
    def stop(self):
        f=gdb.newest_frame()
        while f and f.name() in ('throw_null','NN',None): f=f.older()
        n=f.name() if f else ''
        if WANT in (n or ''):
            sal=f.find_sal(); print('NULL in',n,sal.symtab.filename if sal.symtab else '?',sal.line); return True
        return False
import os
WANT=os.environ['WANT']; B('throw_null')
gdb.execute('handle SIGPIPE nostop noprint'); gdb.execute('run'); gdb.execute('bt 4')
