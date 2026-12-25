f='/home/user/ntraholic-vita-port/README.md'; s=open(f).read()
a="- **Weather** over the street, the balcony and the ride: sun, breeze, rain, storm and fog. Nobody likes to deliver in the rain, so rides pay more then."
assert s.count(a)==1
s=s.replace(a,"- **Weather** over the street, the balcony and the ride: sun, breeze, rain, storm and fog. It belongs to the place: drops land on open ground and on the railing, and petals get smaller when you zoom out. Nobody likes to deliver in the rain, so rides pay more then.")
open(f,'w').write(s)
