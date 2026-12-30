"""Consulta educada ao Wikimedia Commons por categoria: 1 requisição por vez, respeita Retry-After; só CC0 / domínio público / CC BY."""
import json,sys,time,urllib.request,urllib.parse,urllib.error,re,os
S='/tmp/claude-0/s/383307807710/scratchpad/com/'; API='https://commons.wikimedia.org/w/api.php?'
UA={'User-Agent':'stock-search/1.0 (low-volume license lookup)'}
class Falha(Exception): pass
def get(u,tries=10):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in(429,503): raise
            time.sleep(min(int(e.headers.get('retry-after') or 20),90)+1)
    raise Falha('429 persistente')
def api(**p):
    p.update(format='json',formatversion=2)
    for i in range(4):
        j=json.loads(get(API+urllib.parse.urlencode(p)))
        if 'error' not in j: return j
        print('  erro API:',j['error']['code'],flush=True); time.sleep(10)
    raise Falha(j['error']['code'])
strip=lambda s:re.sub(r'\s+',' ',re.sub('<[^>]+>','',s or '')).strip()
OK=re.compile(r'(CC0|Public domain|CC BY \d)')
def titles(cat,ns=6,maxn=5000):
    out=[];c={}
    while len(out)<maxn:
        j=api(action='query',list='categorymembers',cmtitle='Category:'+cat,cmnamespace=ns,cmlimit=500,**c); out+=[x['title'] for x in j['query']['categorymembers']]
        c=j.get('continue') or {}; c.pop('continue',None) if False else None
        if not c: break
    return out
def info(ts,width=320):
    out=[]
    for k in range(0,len(ts),50):
        j=api(action='query',titles='|'.join(ts[k:k+50]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=width,iiextmetadatafilter='LicenseShortName|Artist')
        for x in j['query']['pages']:
            if 'imageinfo' not in x: continue
            i=x['imageinfo'][0]; m=i.get('extmetadata',{}); l=m.get('LicenseShortName',{}).get('value','')
            if OK.match(l): out.append(dict(t=x['title'][5:],u=i['url'],th=i.get('thumburl'),w=i['width'],h=i['height'],d=i.get('duration'),l=l,a=strip(m.get('Artist',{}).get('value',''))[:120]))
    return out
