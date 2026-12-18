import sys
from pathlib import Path

script, cora, madi, output = map(Path,sys.argv[1:])
output.mkdir(parents=True,exist_ok=True)
sys.argv = [str(script),str(cora),str(madi)]
sys.path.insert(0,str(script.parent))
source = script.read_text()
original = "/tmp/vmaro-independent-check/"
assert source.count(original) == 1
exec(compile(source.replace(original,str(output)+"/"),str(script),"exec"),
     {"__name__":"__main__","__file__":str(script)})
