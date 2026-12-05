import re, os, json
R='/home/claude/shehd7942-max.github.io/'
about=open(R+'about.html',encoding='utf-8').read()
HEADER=about[about.index('<a class="skip"'):about.index('</header>')+len('</header>')]
FOOTER=about[about.index('<footer class="site-foot">'):about.index('</footer>')+len('</footer>')]
SITE='https://carspecbook.com/'
CSSV='12'
JSV='13'

MENU=[('차량 정보','',[('차 찾기','index.html#car-picker','pick'),('차종 목록','index.html#cars','cars'),('교환주기','index.html#cycle','cycle'),('교체 시기','index.html#check','check')]),
      ('계산기','mg-calc',[('계산기 전체','tools/index.html','tools'),('전기차 보조금','tools/ev-subsidy.html','ev-subsidy'),('취등록세','tools/acquisition-tax.html','acquisition-tax'),('자동차세','tools/car-tax.html','car-tax'),('유류비','tools/fuel-cost.html','fuel-cost'),('할부','tools/loan.html','loan'),('검사 시기','tools/inspection.html','inspection'),('면허 갱신','tools/license.html','license')]),
      ('안내','',[('사이트 소개','about.html','about'),('문의하기','contact.html','contact'),('이용약관','terms.html','terms')])]

def nav(prefix='', current=''):
    h='<nav class="site-menu v2" aria-label="주요 메뉴"><div class="wrap menu-in">'
    for label,cls,items in MENU:
        h+='<div class="mg %s"><span class="mg-label">%s</span><ul>'%(cls,label)
        for t,href,key in items:
            cur=' aria-current="page"' if key==current else ''
            h+='<li><a href="%s%s"%s>%s</a></li>'%(prefix,href,cur,t)
        h+='</ul></div>'
    return h+'</div></nav>'

SIDE=[('차 살 때',[('💳','자동차 할부 계산기','loan'),('⚡','전기차 보조금 계산기','ev-subsidy')]),
      ('세금',[('📅','자동차세 계산기','car-tax'),('🧾','취등록세 계산기','acquisition-tax')]),
      ('타고 다닐 때',[('⛽','유류비 계산기','fuel-cost'),('🔋','전비·연료비 비교','ev-efficiency')]),
      ('일정 챙기기',[('🔧','검사 시기 계산기','inspection'),('🪪','면허 갱신 시기 계산기','license')])]
def side(current):
    h='<aside class="tool-side" aria-label="계산기 목차"><div class="ts-box"><h2><a href="index.html" style="all:unset;cursor:pointer">자동차 계산기 목차</a></h2><div class="ts-groups">'
    for g,items in SIDE:
        h+='<h3>%s</h3><ul>'%g
        for ico,t,key in items:
            cur=' aria-current="page"' if key==current else ''
            h+='<li><a href="%s.html"%s><span class="ts-ico" aria-hidden="true">%s</span>%s</a></li>'%(key,cur,ico,t)
        h+='</ul>'
    return h+'</div></div></aside>'

def fix_paths(s, prefix):
    return re.sub(r'href="(?!https?:|mailto:|#|\.\./)([^"]+)"', lambda m: 'href="%s%s"'%(prefix,m.group(1)), s)

def page(slug, title, desc, h1, lead, body, faq=None, extra_scripts=True, crumb=None):
    url=SITE+'tools/'+slug+'.html'
    head='''<!DOCTYPE html>
<html lang="ko" data-fontsize="18">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<meta property="og:url" content="%s">
<meta property="og:site_name" content="카스펙북">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-9G27EJJ8D8"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'G-9G27EJJ8D8');
</script>
<link rel="stylesheet" href="../css/style.css?v=%s">
'''%(title,desc,url,title,desc,url,CSSV)
    if faq:
        ld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in faq]}
        head+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>\n'
    head+='</head><body>\n'
    faq_html=''
    if faq:
        faq_html='<h2>자주 묻는 질문</h2><dl class="faq">'+''.join('<dt>%s</dt><dd>%s</dd>'%(q,a) for q,a in faq)+'</dl>'
    cur = slug if slug!='index' else 'tools'
    main='<main id="main"><div class="wrap tool-layout">'+side(slug)+'<div class="tool-main"><p class="crumb"><a href="../index.html">홈</a> <span class="crumb-sep" aria-hidden="true">›</span> <a href="index.html">자동차 계산기</a>'+('' if slug=='index' else ' <span class="crumb-sep" aria-hidden="true">›</span> <span class="crumb-now">'+h1+'</span>')+'</p><h1>'+h1+'</h1><p class="tool-lead">'+lead+'</p>'+body+faq_html+'</div></div></main>\n'
    scripts='<script src="../js/main.js?v=%s"></script>\n'%CSSV
    if extra_scripts: scripts+='<script src="../js/car-db.js?v=%s"></script>\n<script src="../js/tools.js?v=%s"></script>\n'%(JSV,JSV)
    html=head+fix_paths(HEADER,'../')+'\n\n'+nav('../',cur)+'\n'+main+fix_paths(FOOTER,'../')+'\n'+scripts+'</body>\n</html>\n'
    os.makedirs(R+'tools',exist_ok=True)
    open(R+'tools/'+slug+'.html','w',encoding='utf-8').write(html)

import pages
for p in pages.PAGES: page(**p)
print('ok', [p['slug'] for p in pages.PAGES])
