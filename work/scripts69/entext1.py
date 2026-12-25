import csv,sys,io
S='/tmp/claude-0/s/686048721286/scratchpad'
for f in ('3489_UITable.txt','3459_ScriptTable.txt'):
    rows=list(csv.reader(io.StringIO(open(S+'/textassets/'+f,encoding='utf-8-sig').read()))); d={r[0]:r[3] for r in rows if len(r)>3}
    for k in sys.argv[1:]:
        if k in d: print('['+k+']',repr(d[k]))
