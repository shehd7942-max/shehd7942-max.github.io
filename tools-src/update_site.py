import re,glob,sys
sys.path.insert(0,'/home/claude/build')
from make_tools import nav
R='/home/claude/shehd7942-max.github.io/'
NAVRE=re.compile(r'<nav class="site-menu[^"]*" aria-label="주요 메뉴">.*?</nav>',re.S)
cnt=0
for f in [R+'index.html',R+'about.html',R+'privacy.html']+sorted(glob.glob(R+'cars/*.html')):
    s=open(f,encoding='utf-8').read(); o=s
    rel=f[len(R):]
    prefix='../' if rel.startswith('cars/') else ''
    cur='about' if rel=='about.html' else ''
    s=NAVRE.sub(lambda m: nav(prefix,cur),s,count=1)
    s=s.replace('style.css?v=10','style.css?v=11')
    if rel.startswith('cars/') and 'car-calc-links' not in s:
        slug=rel[5:-5]
        m=re.search(r'<h1[^>]*>(.*?)</h1>',s,re.S); name=re.sub('<[^>]+>','',m.group(1)).strip()
        is_ev = 'ev-only' if False else ''
        box=('\n<div class="wrap"><section class="checker" aria-labelledby="cc-title" style="margin:8px 0 40px">'
             '<h2 id="cc-title" style="margin:0;font-size:1.1rem">%s 돈 계산해 보기</h2>'
             '<p style="margin:6px 0 0;color:var(--ink-soft)">차종이 미리 골라진 상태로 계산기가 열립니다.</p>'
             '<div class="car-calc-links"><a href="../tools/car-tax.html?car=%s">📅 올해 자동차세</a>'
             '<a href="../tools/fuel-cost.html?car=%s">⛽ 출퇴근 유류비</a>'
             '<a href="../tools/acquisition-tax.html">🧾 취등록세</a>'
             '<a href="../tools/ev-subsidy.html">⚡ 전기차 보조금</a>'
             '<a href="../tools/ev-efficiency.html?car=%s">🔋 전비·연료비 비교</a><a href="../tools/used-car.html?car=%s">💰 지금 팔면 얼마?</a></div></section></div>\n')%(name,slug,slug,slug,slug)
        s=s.replace('</main>',box+'</main>',1)
    if s!=o:
        open(f,'w',encoding='utf-8').write(s); cnt+=1
print('updated',cnt)
