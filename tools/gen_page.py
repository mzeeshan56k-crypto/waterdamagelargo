# -*- coding: utf-8 -*-
"""Clone a city or service page and replace its head metadata and <main>."""
import os,re,json,html as H
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE="https://waterdamagerestorationlargo.com"
e=lambda s:H.escape(str(s),quote=True)

def build(template, outpath, *, url, title, desc, h1, main_html, faqs, breadcrumbs, img=None):
    assert len(title)<=60, f"{outpath}: title {len(title)}"
    assert len(desc)<=160, f"{outpath}: desc {len(desc)}"
    h=open(os.path.join(ROOT,template),encoding='utf-8').read()
    h=re.sub(r'<title>.*?</title>',lambda m:f"<title>{e(title)}</title>",h,count=1,flags=re.S)
    h=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{e(desc)}">',h,count=1)
    h=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{e(title)}">',h,count=1)
    h=re.sub(r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{e(desc)}">',h,count=1)
    h=re.sub(r'<link rel="canonical" href="[^"]*">',f'<link rel="canonical" href="{url}">',h,count=1)
    h=re.sub(r'<meta property="og:url" content="[^"]*">',f'<meta property="og:url" content="{url}">',h,count=1)
    if img:
        h=re.sub(r'<meta property="og:image" content="[^"]*">',
                 f'<meta property="og:image" content="{BASE}/assets/{img}">',h,count=1)

    def swap(pred,new):
        nonlocal h
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
            if pred(json.loads(m.group(1))):
                blob='<script type="application/ld+json">'+json.dumps(new,ensure_ascii=False,separators=(',',':'))+'</script>'
                h=h[:m.start()]+blob+h[m.end():]; return True
        return False
    # The business entity is declared once, on the homepage; this page only references it by @id.
    BIZ=BASE+"/#business"
    page={"@context":"https://schema.org","@type":"WebPage","@id":url+"#webpage","url":url,
          "name":title,"description":desc,"inLanguage":"en-US",
          "about":{"@id":BIZ},"publisher":{"@id":BIZ}}
    if img: page["primaryImageOfPage"]={"@type":"ImageObject","url":BASE+"/assets/"+img}
    assert swap(lambda d:d.get("@type") in ("WebPage","CollectionPage","AboutPage","ContactPage"), page), \
        outpath+": no page node in template"
    swap(lambda d:d.get('@type')=='FAQPage',{"@context":"https://schema.org","@type":"FAQPage",
         "mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]})
    swap(lambda d:d.get('@type')=='BreadcrumbList',{"@context":"https://schema.org","@type":"BreadcrumbList",
         "itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(breadcrumbs)]})
    # visible breadcrumb: rebuild the whole trail
    crumbs=''.join(
        (f'<li aria-current="page">{e(n)}</li>' if i==len(breadcrumbs)-1 else f'<li><a href="{u}">{e(n)}</a></li>')
        for i,(n,u) in enumerate(breadcrumbs))
    h=re.sub(r'(<nav class="crumbs" aria-label="Breadcrumb"><div class="wrap"><ol>).*?(</ol>)',
             lambda m:m.group(1)+crumbs+m.group(2),h,count=1,flags=re.S)
    # guard: the template already carries a breadcrumb outside <main>; never allow a second
    main_html=re.sub(r'<nav class="crumbs".*?</nav>\s*','',main_html,flags=re.S)
    h=re.sub(r'<main.*?</main>',lambda m:main_html,h,count=1,flags=re.S)
    _n=h.count('class="crumbs"')
    assert _n==1, outpath+": "+str(_n)+" breadcrumbs"

    d=os.path.join(ROOT,os.path.dirname(outpath)); os.makedirs(d,exist_ok=True)
    open(os.path.join(ROOT,outpath),'w',encoding='utf-8').write(h)
    return outpath

def faq_html(faqs):
    return ''.join(f'<details><summary>{e(q)}</summary><div class="ans"><p>{e(a)}</p></div></details>'
                   for q,a in faqs)
def strip(text):
    return ('<div class="callstrip"><p>'+e(text)+'</p>'
            '<a class="btn btn-call" href="tel:+18332899993">Call (833) 289-9993</a></div>')
