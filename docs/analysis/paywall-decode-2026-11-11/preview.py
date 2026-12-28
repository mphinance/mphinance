"""Public-only: last N newsletter posts for a Substack, with the free pre-paywall text, stats, and public comments.
usage: python3 -I preview.py <subdomain> [N]  -> writes /tmp/sscan/<sub>_preview.json and prints a summary"""
import json,sys,requests,re,html,time
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/120'}
_get=requests.get
class _R:
    def __init__(s,j): s._j=j
    def json(s): return s._j
def _rget(u,headers=None):
    for a in range(6):
        r=_get(u,headers=headers,timeout=30)
        if r.status_code==200 and r.text[:1] in '{[': return _R(r.json())
        time.sleep(15*(a+1))
    raise SystemExit(f'gave up {u} {r.status_code}')
requests.get=_rget
sub=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 5
d=requests.get(f"https://{sub}.substack.com/api/v1/archive?sort=new&limit={N+6}",headers=UA).json()
posts=[p for p in (d['posts'] if isinstance(d,dict) else d) if p['type']=='newsletter'][:N]
out=[]
for a in posts:
    p=requests.get(f"https://{sub}.substack.com/api/v1/posts/{a['slug']}",headers=UA).json()
    b=p.get('body_html') or ''
    heads=[html.unescape(re.sub('<[^>]+>','',h)) for h in re.findall(r'<h[1-4][^>]*>(.*?)</h[1-4]>',b,re.S)]
    imgs=re.findall(r'<img[^>]+src="([^"]+)"',b)
    txt=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',b))).strip()
    try: com=requests.get(f"https://{sub}.substack.com/api/v1/post/{p['id']}/comments?all_comments=true&sort=newest_first",headers=UA).json().get('comments',[])
    except Exception: com=[]
    flat=[]
    def walk(cs):
        for c in cs: flat.append({'name':c.get('name'),'body':c.get('body'),'date':c.get('date')}); walk(c.get('children') or [])
    walk(com)
    out.append(dict(date=a['post_date'],title=a['title'],subtitle=a.get('subtitle'),url=a['canonical_url'],audience=a['audience'],
        wordcount=a.get('wordcount'),cover=a.get('cover_image'),reactions=p.get('reaction_count'),comment_count=p.get('comment_count'),
        restacks=p.get('restacks'),postTags=[t.get('name') for t in (p.get('postTags') or [])],
        free_text=txt,free_words=len(txt.split()),headings=heads,images=imgs,comments=flat))
    time.sleep(0.8)
json.dump(out,open(f"/tmp/sscan/{sub}_preview.json",'w'),indent=1)
for o in out: print(o['date'][:10],o['audience'],f"wc={o['wordcount']} free={o['free_words']} imgs={len(o['images'])} cmts={len(o['comments'])}",o['title'])
