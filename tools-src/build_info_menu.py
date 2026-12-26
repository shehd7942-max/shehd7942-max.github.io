"""차량 정보 메뉴: 왼쪽 목차 + 차종 목록·교환주기·교체 시기 페이지 만들기 (2026-12-27, 여러 번 돌려도 안전)
차종을 추가하면 index.html 의 pick-data 를 고친 뒤 이 파일을 다시 돌린다."""
import re,json,glob,html
from urllib.parse import quote,unquote
D='2026-12-27'
rd=lambda f:open(f,encoding='utf8',newline='').read()
def wr(f,s): open(f,'w',encoding='utf8',newline='').write(s)
MENU=[('내 차',[('🚗','차종 목록','cars/index.html')]),
 ('소모품·보증',[('📋','소모품 교환주기','replacement-cycle.html'),('⏱️','교체 시기 확인','replacement-check.html'),('🛡️','보증기간 확인','warranty.html')]),
 ('가까운 곳 찾기',[('📍','정비소 찾기','repair-shops.html'),('🔧','검사소 찾기','inspection-centers.html'),('⛽','주유소 최저가','fuel-prices.html'),('🗺️','지역별 정비소 현황','car-center/index.html')])]
def side(cur):
    p='../' if '/' in cur else ''
    g=''.join(f'<h3>{t}</h3><ul>'+''.join(f'<li><a href="{p}{u}"'+(' aria-current="page"' if u==cur else '')+f'><span class="ts-ico" aria-hidden="true">{i}</span>{n}</a></li>' for i,n,u in L)+'</ul>' for t,L in MENU)
    return f'<aside class="tool-side" aria-label="차량 정보 목차"><div class="ts-box"><h2>차량 정보 목차</h2><div class="ts-groups">{g}</div></div></aside>'
def crumb(n): return f'<p class="crumb"><a href="/">홈</a> <span class="crumb-sep" aria-hidden="true">›</span> 차량 정보 <span class="crumb-sep" aria-hidden="true">›</span> <span class="crumb-now">{n}</span></p>'
def wrapmain(s,cur,name):
    if 'aria-label="차량 정보 목차"' in s: return re.sub(r'<aside class="tool-side" aria-label="차량 정보 목차">.*?</aside>',lambda _:side(cur),s,flags=re.S)
    m=re.search(r'<main id="main">\s*<div class="wrap (doc[^"]*)">',s);assert m,cur
    c='' if 'class="crumb"' in s[m.end():m.end()+300] else crumb(name)
    s=s[:m.start()]+f'<main id="main"><div class="wrap tool-layout">{side(cur)}<div class="tool-main {m[1]}">{c}'+s[m.end():]
    assert s.count('</main>')==1
    return s.replace('</main>','</div></main>')
idx=rd('index.html')
# 새 페이지 틀 (about.html)
def page(f,title,desc,h1,body,extra=''):
    s=rd('about.html')
    ot=re.search('<title>(.*?)</title>',s)[1]
    s=s.replace(f'<title>{ot}</title>',f'<title>{title}</title>')
    s=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+desc,s)
    s=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m[1]+title,s)
    s=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m[1]+desc,s)
    s=re.sub(r'https://carspecbook\.com/about\.html','https://carspecbook.com/'+f,s)
    s=re.sub(r'<main.*?</main>',lambda _:f'<main id="main"><div class="wrap tool-layout">{side(f)}<div class="tool-main doc">{crumb(h1)}<h1>{h1}</h1>{body}</div></div></main>',s,flags=re.S)
    s=s.replace(' aria-current="page"','') if False else s
    if '/' in f:
        s=re.sub(r'(href|src)="(?!https?:|/|#|\.\./|mailto:|data:)([^"]+)"',lambda m:m[0] if m[2].endswith('.html') and '/' not in m[2] and f'"{m[2]}"' in BODYKEEP else f'{m[1]}="../{m[2]}"',s)
    s=s.replace('</body>',extra+'</body>') if extra else s
    wr(f,s)
BODYKEEP=''
PD=json.loads(re.search(r'id="pick-data"[^>]*>(.*?)</script>',idx,re.S)[1])
n=sum(len(m['gens']) for k in PD for m in k['models'])
tot=lambda k:sum(len(m['gens']) for m in k['models'])
b=f'<p class="tool-lead">국산차와 수입차 {len(PD)}개 브랜드, <strong>{n}종</strong>을 모았습니다. 연식을 누르면 엔진오일 용량, 와이퍼 길이, 공기압, 교환주기가 한 페이지에 나옵니다.</p>'
b+='<div class="cl-find"><label for="cl-q">차 이름으로 찾기</label><input id="cl-q" type="search" placeholder="예: 쏘렌토, K5, 520d" autocomplete="off"><p id="cl-none" hidden>찾는 차가 없습니다. 이름을 짧게 넣어 보세요. 없는 차종은 <a href="../contact.html">문의하기</a>로 알려 주시면 추가를 검토합니다.</p></div>'
b+='<ul class="cl-jump">'+''.join(f'<li><a href="#maker-{quote(k["maker"])}">{k["maker"]} <span>{tot(k)}</span></a></li>' for k in PD)+'</ul>'
for k in PD:
    b+=f'<section class="cl-maker" id="maker-{k["maker"]}"><h2>{k["maker"]} <small>{tot(k)}종</small></h2><ul class="cl-list">'
    for m in k['models']:
        b+=f'<li data-q="{html.escape((k["maker"]+m["model"]+"".join(g["slug"]+g["label"] for g in m["gens"])).lower().replace(" ",""))}"><strong>{m["model"]}</strong><span class="cl-gens">'+''.join(f'<a href="@@{g["slug"]}.html" aria-label="{m["model"]} {g["label"]}">{g["label"]}</a>' for g in m['gens'])+'</span></li>'
    b+='</ul></section>'
b+='<h2>연식을 모르겠다면</h2><p>자동차등록증의 <strong>최초등록일</strong>과 <strong>형식 및 모델연도</strong> 칸을 보세요. 세대가 바뀌는 해에는 앞 세대와 새 세대가 함께 팔리기도 합니다. 이럴 때는 두 페이지의 크기(전장·전폭)와 등록증의 제원을 비교하면 구별할 수 있습니다.</p>'
js='''<script>(function(){var q=document.getElementById('cl-q');if(!q)return;var L=[].slice.call(document.querySelectorAll('.cl-list li')),S=[].slice.call(document.querySelectorAll('.cl-maker')),N=document.getElementById('cl-none');q.addEventListener('input',function(){var v=q.value.toLowerCase().replace(/\\s+/g,''),c=0;L.forEach(function(e){var h=v===''||e.getAttribute('data-q').indexOf(v)>-1;e.hidden=!h;if(h)c++});S.forEach(function(s){s.hidden=!s.querySelector('li:not([hidden])')});N.hidden=c>0})})();</script>'''
page('cars/index.html',f'차종 목록 {n}종 | 브랜드·연식별 소모품 규격과 제원 | 카스펙북',f'현대·기아·제네시스부터 벤츠·BMW·테슬라까지 {n}종을 브랜드와 연식별로 정리한 목록입니다. 차를 누르면 엔진오일, 와이퍼, 공기압, 교환주기와 제원을 볼 수 있습니다.','차종 목록',b,js)
s=rd('cars/index.html').replace('href="../@@','href="');wr('cars/index.html',s)
# 교환주기 / 교체 시기 : 홈의 칸을 옮긴다 (한 번만)
if 'id="cycle-fold"' in idx:
    def cut(i):
        global idx
        m=re.search(r'<details class="fold" id="%s">.*?</details>'%i,idx,re.S);sec=re.search(r'<section[^>]*>(.*)</section>',m[0],re.S)[1]
        return m[0],sec
    A,cyc=cut('cycle-fold');B,chk=cut('check-fold')
    row=lambda i,t,u:f'<a class="fold fold-link" id="{i}" href="{u}"><h2>{t}</h2><span aria-hidden="true">보러 가기 →</span></a>'
    cd=re.search(r'<script type="application/json" id="calc-data">.*?</script>',idx,re.S)[0]
    idx=idx.replace(A,row('cycle','소모품 교환주기 한눈에 보기','replacement-cycle.html')).replace(B,row('check','내 차는 언제 갈 때일까요?','replacement-check.html')).replace(cd,'')
    G='guides/'
    cb=cyc+'<h2>표를 이렇게 읽으세요</h2><p>‘15,000km 또는 1년’은 <strong>둘 중 먼저 오는 쪽</strong>에 갈라는 뜻입니다. 1년에 6,000km만 타는 차라면 거리는 한참 남아도 1년이 됐을 때 갈아야 합니다. 많이 안 타는 차일수록 날짜를 보고, 많이 타는 차일수록 거리를 보면 됩니다.</p><h2>내 차는 더 자주 갈아야 할까요?</h2><p>아래에 해당하면 설명서의 ‘가혹 조건’ 주기를 봅니다. 엔진오일은 보통 절반인 7,500km 또는 6개월로 줄어듭니다.</p><ul><li>한 번에 몇 km 안 되는 짧은 거리를 자주 다닌다.</li><li>막히는 시내를 오래 달리거나 시동을 켠 채 서 있는 때가 많다.</li><li>먼지가 많은 길, 산길, 언덕길을 자주 다닌다.</li><li>짐을 많이 싣거나 다른 차를 끌고 다닌다.</li></ul><h2>항목별로 더 자세히</h2><ul>'+''.join(f'<li><a href="{G}{u}.html">{t}</a></li>' for u,t in (('engine-oil-interval','엔진오일: 1년에 몇 번 갈까, 차종별 용량'),('cabin-air-filter-diy','에어컨 필터: 직접 바꾸는 순서'),('wiper-guide','와이퍼: 차종별 길이와 교체 신호'),('brake-fluid-change','브레이크액: 오래되면 위험한 이유'),('brake-pad-disc-guide','브레이크 패드·디스크: 소리로 아는 교체 신호'),('tire-replacement-guide','타이어: 동전으로 마모 확인하기'),('winter-coolant','냉각수: 색깔과 종류, 얼지 않게 관리하기')))+'</ul><h2>전기차는 다릅니다</h2><p>전기차에는 엔진이 없어 엔진오일, 엔진 공기필터가 필요 없습니다. 에어컨 필터, 와이퍼, 타이어, 브레이크액은 똑같이 챙겨야 합니다. 전기차용 냉각수는 차마다 종류가 정해져 있으니 아무 제품이나 섞지 말고 서비스센터에 맡기세요.</p><div class="guide-links"><a class="btn-link" href="replacement-check.html">주행거리로 교체 시기 확인하기 →</a><a class="btn-link" href="cars/index.html">내 차종 교환주기 보기 →</a></div>'
    page('replacement-cycle.html','자동차 소모품 교환주기 표 | 엔진오일·필터·브레이크액·타이어 | 카스펙북','엔진오일, 에어컨 필터, 와이퍼, 브레이크액, 타이어, 냉각수, 배터리를 언제 갈면 되는지 한 표로 정리했습니다. 거리와 기간 중 무엇을 볼지, 더 자주 갈아야 하는 경우도 설명합니다.','소모품 교환주기',cb)
    hb=chk+'<h2>어떻게 계산하나요?</h2><p>차종마다 정해 둔 교환 거리를 지금 주행거리와 비교합니다. 예를 들어 4만 km마다 가는 부품이고 지금 48,200km라면, 다음 차례는 80,000km이고 31,800km가 남은 것입니다. <strong>제때 갈아 왔다고 보고</strong> 계산하므로, 한 번도 안 갈았거나 언제 갈았는지 모르면 정비소에서 상태를 먼저 보세요.</p><h2>칸마다 넣을 숫자 찾는 법</h2><ul><li><strong>계기판 주행거리:</strong> 시동을 켜면 보이는 총 주행거리(ODO)입니다. ‘TRIP’이라고 적힌 숫자는 중간에 0으로 돌릴 수 있는 구간 거리라 다릅니다.</li><li><strong>엔진오일 교환 뒤 탄 거리:</strong> 지금 주행거리에서 마지막으로 교환한 날의 주행거리를 뺍니다. 정비 영수증이나 문틀에 붙은 교환 스티커에 적혀 있는 경우가 많습니다.</li></ul><h2>거리는 남았는데 오래됐다면</h2><p>이 계산은 거리만 봅니다. 적게 타는 차는 거리가 남아도 기간이 먼저 찰 수 있습니다. 엔진오일은 1년, 브레이크액은 2년이 지났는지도 함께 보세요. 기간 기준은 <a href="replacement-cycle.html">소모품 교환주기 표</a>에 있습니다.</p><h2>중고차를 막 샀다면</h2><p>앞 주인의 기록이 없으면 엔진오일과 오일필터, 에어컨 필터부터 새로 갈고 그날을 시작점으로 삼으면 관리가 쉬워집니다. 브레이크액, 냉각수, 타이어는 상태를 보고 정하세요. 산 날의 주행거리는 꼭 적어 두세요. <a href="guides/used-car-checklist.html">중고차 살 때 확인할 것</a></p>'
    page('replacement-check.html','소모품 교체 시기 확인 | 주행거리만 넣으면 다음 교체 알려주기 | 카스펙북','차종과 지금 주행거리를 넣으면 엔진오일, 필터, 브레이크액 등 다음에 갈 소모품과 남은 거리를 알려 드립니다. 주행거리 찾는 법과 오래 세워 둔 차, 중고차에서 볼 점도 정리했습니다.','교체 시기 확인',hb,cd)
    # 계산 자료는 main.js 보다 앞에 있어야 한다
    x=rd('replacement-check.html');x=x.replace(cd,'');k=x.index('<footer');wr('replacement-check.html',x[:k]+cd+'\n'+x[k:])
    wr('index.html',idx)
for f,nm in (('warranty.html','보증기간 확인'),('repair-shops.html','정비소 찾기'),('inspection-centers.html','검사소 찾기'),('fuel-prices.html','주유소 최저가'),('car-center/index.html','지역별 정비소 현황'),('replacement-cycle.html',''),('replacement-check.html','')): wr(f,wrapmain(rd(f),f,nm))
# 위쪽 메뉴·링크 (보류 중인 지역 16쪽과 preview 는 건드리지 않는다)
for f in glob.glob('**/*.html',recursive=True):
    if f.startswith('preview/') or (f.startswith('car-center/') and f!='car-center/index.html'): continue
    s=o=rd(f)
    s=s.replace('href="/#cars"','href="/cars/index.html"').replace('href="/#cars-title"','href="/cars/index.html"').replace('href="/#cycle"','href="/replacement-cycle.html"').replace('href="/#check"','href="/replacement-check.html"').replace('href="../index.html#cycle"','href="../replacement-cycle.html"')
    s=re.sub(r'href="/\?maker=([^"#]+)#cars-title"',lambda m:f'href="/cars/index.html#maker-{m[1]}"',s)
    if f in('cars/index.html','replacement-cycle.html','replacement-check.html'):
        a,z=s.index('<nav class="site-menu'),s.index('</nav>',s.index('<nav class="site-menu'))
        q=s[a:z].replace(' aria-current="page"','').replace(f'href="/{f}"',f'href="/{f}" aria-current="page"');s=s[:a]+q+s[z:]
    s=s.replace('style.css?v=39','style.css?v=40')
    if s!=o: wr(f,s)
m=rd('sitemap.xml')
new=''.join(f'<url><loc>https://carspecbook.com/{u}</loc><lastmod>{D}</lastmod></url>\n' for u in ('cars/index.html','replacement-cycle.html','replacement-check.html') if f'/{u}<' not in m)
if new:
    k=m.index('<url><loc>https://carspecbook.com/guides/');m=m[:k]+new+m[k:];wr('sitemap.xml',m)
c=rd('css/style.css')
if '.cl-list' not in c: wr('css/style.css',c+'''
/* 차량 정보: 차종 목록 페이지 */
.tool-main.doc{padding:0;word-break:keep-all;overflow-wrap:anywhere}
.cl-find{margin:16px 0}
.cl-find label{display:block;font-weight:800;margin-bottom:6px}
.cl-find input{width:100%;min-height:52px;padding:8px 16px;border:1px solid #bcd6f0;border-radius:12px;font:inherit;background:#fff}
.cl-jump{list-style:none;margin:14px 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.cl-jump li{margin:0}
.cl-jump a{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:4px 14px;border:1px solid #bcd6f0;border-radius:999px;background:#eaf3fc;color:var(--ink);font-weight:700;text-decoration:none}
.cl-jump span{color:#0b6cbd;font-size:.9em}
.cl-maker{margin:0;scroll-margin-top:12px}
.cl-maker h2{margin:26px 0 10px}
.cl-maker h2 small{color:var(--ink-mute);font-size:.8em;font-weight:700}
.cl-list{list-style:none;margin:0;padding:0 16px;background:#fff;border:1px solid #d6e0ec;border-radius:14px}
.cl-list li{margin:0;padding:12px 0;border-bottom:1px solid #e3e7ee;display:grid;gap:8px}
.cl-list li[hidden],.cl-maker[hidden]{display:none}
.cl-list li:last-child{border-bottom:0}
.cl-gens{display:flex;flex-wrap:wrap;gap:8px}
.cl-gens a{display:inline-flex;align-items:center;min-height:44px;padding:4px 12px;border:1px solid #d6e0ec;border-radius:10px;background:#f6fbff;font-weight:700;font-size:.95rem;text-decoration:none}
@media(min-width:700px){.cl-list li{grid-template-columns:150px minmax(0,1fr);align-items:center}}
.fold-link{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 20px;min-height:56px;color:inherit;text-decoration:none}
.fold-link h2{margin:0;font-size:1.15rem;line-height:1.35}
.fold-link span{color:#0b78d1;font-weight:800;font-size:.9rem;white-space:nowrap}
''')
print('ok',n)
