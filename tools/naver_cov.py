import re,json,sys,glob
sys.path.insert(0,'tools')
from jsdata import js_to_json

def look_data(src):
    m=re.search(r'window\.SFP_LOOK_DATA\s*=\s*', src)
    i=m.end()
    # brace match
    depth=0; j=i
    instr=None
    while j<len(src):
        c=src[j]
        if instr:
            if c=='\\': j+=2; continue
            if c==instr: instr=None
        elif c in '"\'': instr=c
        elif c=='{': depth+=1
        elif c=='}':
            depth-=1
            if depth==0: break
        j+=1
    return json.loads(js_to_json(src[i:j+1]))
