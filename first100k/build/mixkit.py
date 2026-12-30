"""Search Mixkit (free license, commercial use incl. YouTube, no attribution required) and list clips.
usage: python3 build/mixkit.py term1 term2 ...   -> prints id | title"""
import re, sys, json, urllib.request, os
CACHE='/home/user/Btube/first100k/assets/stock/search_cache.json'
cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
import subprocess, time
def get(u):
    for k in range(6):   # back off on rate limits (429), give up on real misses (404)
        time.sleep(8); r=subprocess.run(['curl','-sL','-A','Mozilla/5.0','-w','\n%{http_code}',u],capture_output=True)
        body, code = r.stdout.decode('utf8','ignore').rsplit('\n', 1)
        if code == '200': return body
        if code != '429': raise IOError(u)
        time.sleep(60 * (k + 1))
    raise IOError(u)
def search(term):
    if term in cache: return cache[term]
    slug=term.strip().lower().replace(' ','-'); out={}
    for u in (f'https://mixkit.co/free-stock-video/{slug}/', f'https://mixkit.co/free-stock-video/discover/{slug}/'):
        try: h=get(u)
        except Exception: continue
        for s,i in re.findall(r'/free-stock-video/([a-z0-9-]+?)-(\d{3,6})/',h): out[i]=s.replace('-',' ')
    cache[term]=out
    if out: json.dump(cache,open(CACHE,"w"))
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        r=search(t); print(f'## {t} ({len(r)})')
        for i,s in list(r.items())[:40]: print(f'{i} | {s}')
