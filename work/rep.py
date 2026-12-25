"""rep.py: helper for exact replacements; import with exec"""
def edit(p, reps):
    s = open(p).read()
    for a, b in reps:
        assert s.count(a) == 1, (p, a[:100], s.count(a)); s = s.replace(a, b)
    open(p, 'w').write(s)
