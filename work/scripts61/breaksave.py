# breaksave.py <save folder> <file> <how>: damages a save for a test: cut (half of it is missing), flip (one bit), zero (empty)
import sys
p=sys.argv[1]+'/'+sys.argv[2]; b=bytearray(open(p,'rb').read())
if sys.argv[3]=='cut': b=b[:len(b)//2]
elif sys.argv[3]=='flip': b[len(b)//2]^=4
elif sys.argv[3]=='zero': b=bytearray()
open(p,'wb').write(b)
