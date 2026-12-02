#!/usr/bin/env python3
"""Generate page-sitemap.xml, post-sitemap.xml and a sitemap.xml index.

Reads the live pages from disk so the sitemaps cannot drift from what is
actually published. sitemap.xml stays the submitted entry point and becomes a
sitemap index pointing at the two children.
"""
import os,re,json,datetime,html
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE="https://waterdamagerestorationlargo.com"
HDR='<?xml version="1.0" encoding="UTF-8"?>\n'

def _pages():
    out=[]
    for dirpath,dirs,files in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d not in ('.git','_scheduled','tools','assets','_data','uploads','node_modules')]
        if 'index.html' not in files: continue
        rel=os.path.relpath(dirpath,ROOT).replace(os.sep,'/')
        url=BASE+'/' if rel=='.' else f"{BASE}/{rel}/"
        out.append((url,os.path.join(dirpath,'index.html')))
    return sorted(out)

def _old_meta():
    """Keep lastmod/priority already published for pages that have them."""
    p=os.path.join(ROOT,'sitemap.xml')
    if not os.path.exists(p): return {}
    s=open(p,encoding='utf-8').read()
    if '<sitemapindex' in s: return {}
    m={}
    for u in re.findall(r'<url>.*?</url>',s,re.S):
        loc=re.search(r'<loc>([^<]+)</loc>',u).group(1)
        lm=re.search(r'<lastmod>([^<]+)</lastmod>',u)
        pr=re.search(r'<priority>([^<]+)</priority>',u)
        cf=re.search(r'<changefreq>([^<]+)</changefreq>',u)
        m[loc]=(lm.group(1) if lm else None, cf.group(1) if cf else None, pr.group(1) if pr else None)
    return m

def _post_date(path):
    h=open(path,encoding='utf-8').read()
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
        try: d=json.loads(b)
        except Exception: continue
        if d.get('@type')=='BlogPosting' and d.get('datePublished'): return d['datePublished']
    return None

def _urlset(rows):
    body=''.join(
        f'  <url><loc>{html.escape(u,quote=True)}</loc><lastmod>{lm}</lastmod>'
        f'<changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n' for u,lm,cf,pr in rows)
    return (HDR+'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+body+'</urlset>\n')

def build():
    today=datetime.date.today().isoformat()
    old=_old_meta()
    pages,posts=[],[]
    for url,path in _pages():
        rel=url[len(BASE):].strip('/')
        is_post = rel.startswith('blog/') and rel!='blog'
        if is_post:
            lm=_post_date(path) or old.get(url,(None,))[0] or today
            posts.append((url,lm,'monthly','0.6'))
        else:
            o=old.get(url,(None,None,None))
            lm=o[0] or today
            cf=o[1] or ('weekly' if rel=='' else 'monthly')
            pr=o[2] or ('1.0' if rel=='' else '0.7')
            pages.append((url,lm,cf,pr))
    posts.sort(key=lambda r:r[1],reverse=True)
    open(os.path.join(ROOT,'page-sitemap.xml'),'w',encoding='utf-8').write(_urlset(pages))
    open(os.path.join(ROOT,'post-sitemap.xml'),'w',encoding='utf-8').write(_urlset(posts))
    newest_post=max((r[1] for r in posts),default=today)
    newest_page=max((r[1] for r in pages),default=today)
    idx=(HDR+'<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
         f'  <sitemap><loc>{BASE}/page-sitemap.xml</loc><lastmod>{newest_page}</lastmod></sitemap>\n'
         f'  <sitemap><loc>{BASE}/post-sitemap.xml</loc><lastmod>{newest_post}</lastmod></sitemap>\n'
         '</sitemapindex>\n')
    open(os.path.join(ROOT,'sitemap.xml'),'w',encoding='utf-8').write(idx)
    return len(pages),len(posts)

if __name__=='__main__':
    p,q=build(); print(f"page-sitemap.xml: {p} urls | post-sitemap.xml: {q} urls | sitemap.xml: index of 2")
