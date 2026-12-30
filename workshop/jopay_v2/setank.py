import re,sys
for f in sys.argv[2:]:
    t=open(f).read();v=[x.strip() for x in sys.argv[1].split(',')];t2=re.sub(r'("ank":\s?)\[[^\]]*\]',lambda m:m.group(1)+'['+(', ' if m.group(1).endswith(' ') else ',').join(v)+']',t);assert '"ank"' in t;open(f,'w').write(t2)
