"""Propose the address of each Yerushalmi reference from the words behind it (Itkin's links are mostly some segments too low).

  py -3.13 -I scripts/yerushalmi.py        # in the root of the repository; about 20 seconds

Test of 26-Dec-2026 against 191 corrections made by hand: 148 of 155 proposals were the same ("sure": 50 of 51), 36 had no proposal."""
import json,glob,re,collections,sys,html,os,math
sys.stdout.reconfigure(encoding="utf-8")
def flat(t):
    t=re.sub(r"</?(?:big|small|b|i|span)[^>]*>","",t); t=re.sub(r"<[^>]+>|&nbsp;|[\u05be\u05c0\u05c3]"," ",t)
    return re.sub(r"[\u0591-\u05c7]","",html.unescape(t))
W=re.compile(r"[\u05d0-\u05ea]{2,}")
def loose(w): return re.sub("[וי]","",w).translate(str.maketrans("םןץףך","מנצפכ")) or w
files={}
for p in glob.glob("../corpora/sefaria/**/*.json",recursive=True):
    b=os.path.basename(p)
    if "erushalmi" in p or "erusalem Talmud" in p:
        try: d=json.load(open(p,encoding="utf-8"))
        except Exception: continue
        if str(d.get("title","")).startswith("Jerusalem Talmud") and isinstance(d.get("text"),list): files[d["title"]]=d["text"]
print(len(files),"tractates")
T={}
for t,text in files.items():
    s=[]
    for i,ch in enumerate(text,1):
        for j,h in enumerate(ch if isinstance(ch,list) else [],1):
            for k,x in enumerate(h if isinstance(h,list) else [h],1):
                if isinstance(x,str): s.append(((i,j,k),{loose(w) for w in W.findall(flat(x))}))
    df=collections.Counter(w for _,x in s for w in x); T[t]=(s,df)
def walk(o):
    if isinstance(o,dict):
        if "paras" in o and "heads" in o: yield o
        else:
            for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
R={r["id"]:r for f in glob.glob("data/source/*.json") for r in walk(json.load(open(f,encoding="utf-8")))}
A=re.compile(r'<a class="dsrc" data-sref="([^"]*)">(.*?)</a>')
def propose(r,p,k):
    ms=list(A.finditer(p["html"])); m=ms[k]; add=html.unescape(m[1])
    g=re.fullmatch(r"(.*?) (\d+):(\d+):(\d+)",add)
    if not g or g[1] not in T: return add,None,0,0
    at=tuple(int(g[i]) for i in (2,3,4)); s,df=T[g[1]]; n=len(s)
    end=ms[k+1].start() if k+1<len(ms) else len(p["html"])
    after=[loose(w) for w in W.findall(flat(p["html"][m.end():end]))][:9]
    heads=[loose(w) for h in r["heads"] for w in W.findall(h)]
    q=collections.Counter()
    for w in set(after): q[w]=1
    for w in set(heads): q[w]=1.5
    best=[]
    for a,x in s:
        if a[0]!=at[0] or a[1]<at[1]-1: continue
        sc=0
        for w,v in q.items():
            hit=w in x or any(y.endswith(w) and len(w)>3 and len(y)-len(w)<3 for y in x)
            if hit: sc+=v*math.log(n/(1+df[w]))
        best.append((sc,-abs(a[1]-at[1]),a))
    best.sort(reverse=True)
    if not best or best[0][0]<4: return add,None,0,0
    second=next((b[0] for b in best[1:]),0)
    return add,g[1]+" %d:%d:%d"%best[0][2],best[0][0],best[0][0]-second
if __name__ == "__main__":
    # -> data/pieces/yerushalmi.tsv: id, paragraph, reference, address in the data, proposed address, sure / weak / none
    n = collections.Counter()
    with open("data/pieces/yerushalmi.tsv", "w", encoding="utf-8", newline="\n") as out:
        for r in R.values():
            for p in r["paras"]:
                for k, (a, _) in enumerate(A.findall(p["html"])):
                    if a.startswith("Jerusalem Talmud"):
                        old, new, sc, gap = propose(r, p, k)
                        kind = "none" if not new else "sure" if sc >= 9 and gap >= 3 else "weak"
                        n[kind] += 1
                        print(r["id"], p["id"], f"r{k + 1}", old, new or "-", kind, sep="\t", file=out)
    print(dict(n))
