import re,json,html,math
D='2026-12-28'
DB=json.loads(re.search(r'\[.*\]',open('js/car-db.js',encoding='utf8').read(),re.S)[0]); M={c['s']:c for c in DB}
tpl=open('guides/car-accident-steps.html',encoding='utf8').read()
esc=lambda s:html.escape(s,quote=True)
strip=lambda s:re.sub('<[^>]+>','',s)
def tb(rows,head=None,cls='out-table'):
    h=''
    if head: h='<tr><th scope="row">'+head[0]+'</th>'+''.join(f'<td><strong>{x}</strong></td>' for x in head[1:])+'</tr>'
    return f'<table class="{cls}">'+h+''.join(f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{x}</td>' for x in r[1:])+'</tr>' for r in rows)+'</table>'
_tb=tb
def tb(rows,head=None,cls='out-table'):
    if not head: return _tb(rows)
    return '<div class="table-wrap"><table class="spec"><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join(f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td data-label="{strip(h)}">{x}</td>' for h,x in zip(head[1:],r[1:]))+'</tr>' for r in rows)+'</tbody></table></div>'
def src(L): return '<h2>참고한 자료</h2><ul class="src-list">'+''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a> — {d}</li>' for u,n,d in L)+'</ul>'
def chk(L): return '<ul>'+''.join(f'<li>☐ {x}</li>' for x in L)+'</ul>'
def faq(L): return '<h2>자주 묻는 질문</h2><div class="faq-list">'+''.join(f'<details class="faq-item" open><summary>{q}</summary><p>{a}</p></details>' for q,a in L)+'</div>'
def rel(L): return '<h2>다른 글도 읽어 보세요</h2><ul>'+''.join(f'<li><a href="{u}">{t}</a></li>' for u,t in L)+'</ul>'
FOOT='<p class="guide-foot">위 자료를 확인해 카스펙북이 정리했습니다. {}</p>'
def make(slug,title,desc,h1,lead,body,F):
    assert len(title)<=40 and len(desc)<=80,(slug,len(title),len(desc))
    t=tpl; url=f'https://carspecbook.com/guides/{slug}.html'
    t=t.replace('guides/car-accident-steps.html','guides/'+slug+'.html')
    t=re.sub('<title>.*?</title>',f'<title>{esc(title)}</title>',t)
    t=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+esc(desc),t); t=re.sub(r'(og:title" content=")[^"]*',lambda m:m[1]+esc(title),t); t=re.sub(r'(og:description" content=")[^"]*',lambda m:m[1]+esc(desc),t)
    lds=re.findall(r'<script type="application/ld\+json">.*?</script>',t,re.S); a=json.loads(lds[0][35:-9])
    a.update(headline=h1,description=desc,datePublished=D,dateModified=D)
    f={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':strip(q),'acceptedAnswer':{'@type':'Answer','text':strip(x)}} for q,x in F]}
    t=t.replace(lds[0],'<script type="application/ld+json">'+json.dumps(a,ensure_ascii=False)+'</script>').replace(lds[1],'<script type="application/ld+json">'+json.dumps(f,ensure_ascii=False)+'</script>')
    main=f'<main id="main"><div class="wrap doc guide"><p class="crumb"><a href="/">홈</a> › <a href="index.html">자동차 상식</a></p><h1>{h1}</h1><p class="checked-line">작성·최종 확인 {D} · 카스펙북</p><p class="guide-lead">{lead}</p>{body}</div></main>'
    t=re.sub(r'<main id="main">.*?</main>',lambda _:main,t,flags=re.S)
    open(f'guides/{slug}.html','w',encoding='utf8').write(t)
    print(slug,len(re.sub(r'\s+','',strip(main))))
won=lambda n:f'{int(n):,}원'
def tax(cc,age):
    r=80 if cc<=1000 else 140 if cc<=1600 else 200
    b=math.floor(cc*r*(1-(min(50,(age-2)*5) if age>=3 else 0)/100)/10)*10
    return b+math.floor(b*.3/10)*10
# ---------------- 1. 경유 넣는 차종
mk={}
for c in DB:
    e=[x['n'] for x in c['e'] if x['f']=='diesel']
    if e: mk.setdefault(c['mk'],[]).append((c,e))
n=sum(len(v) for v in mk.values()); total=len(DB)
def clean(x):
    x=re.sub(r'\s*\((?:2WD|AWD)\)','',x); x=re.sub(r'^디젤 (\d\.\d)',r'\1 디젤',x); x=re.sub(r' 2WD$','',x)
    m=re.match(r'(.+?) \((\d\.\d) .*디젤.*?\)',x)
    return f'{m[1]} ({m[2]} 디젤)' if m else x
def lst(m):
    rows=[]
    for c,e in mk[m]:
        u=[]; [u.append(clean(x)) for x in e if clean(x) not in u]
        end={'tucson-nx4':2025,'staria-us4':2025,'carnival-ka4':2025,'sorento-mq4':2026,'porter2':2023,'bongo3':2023}.get(c['s'])
        if end: u=[f'{u[0]} ({end}년까지)']
        rows.append((f'<a href="../cars/{c["s"]}.html">{c["name"]}</a>',f'{", ".join(u)} · {c["y0"]}~{"지금" if c["y1"]>=2026 else c["y1"]}'))
    return tb(rows,('차종','경유 엔진 · 차가 나온 기간'))
def cost(slug,a,b):
    e=M[slug]['e']; A=next(x for x in e if x['n']==a)['eff']; B=next(x for x in e if x['n']==b)['eff']
    ca,cb=round(1000/A*1803,-3),round(1000/B*1811,-3)
    return (M[slug]['name'],f'{A}km/L · {int(ca):,}원',f'{B}km/L · {int(cb):,}원',f'{int(cb-ca):,}원')
F=[('하이브리드차에도 경유를 넣나요?','아닙니다. 지금 이 목록에 있는 국산 하이브리드는 모두 휘발유 엔진입니다. 하이브리드 표시가 붙었으면 휘발유를 넣으세요.'),
('경유차에 휘발유를 조금만 넣었는데 괜찮을까요?','괜찮다고 볼 수 없습니다. 시동을 걸지 말고 주유소 직원과 보험사 긴급출동에 바로 알리세요. 시동을 걸기 전이라면 연료만 빼내고 청소하는 선에서 끝날 가능성이 큽니다.'),
('SUV는 대부분 경유차인가요?','예전에는 그랬지만 지금은 아닙니다. 새로 나오는 국산 SUV는 휘발유나 하이브리드가 대부분이라 모양만 보고 고르면 틀리기 쉽습니다.'),
('렌터카나 빌린 차는 어떻게 확인하나요?','주유구 뚜껑 안쪽 글씨를 먼저 보세요. 안 보이면 차를 빌려준 곳에 전화하는 것이 가장 빠릅니다. 추측으로 넣지 마세요.')]
order=['현대','기아','제네시스','KG모빌리티','르노코리아','쉐보레','벤츠','BMW']; assert set(order)==set(mk)
cnt=lambda m:len(mk[m])
body=f'''<h2>내 차가 경유차인지 30초 만에 확인하는 법</h2><p>이름만으로는 알 수 없습니다. 같은 쏘렌토라도 디젤, 휘발유, 하이브리드가 모두 있기 때문입니다. 아래 네 가지 가운데 <strong>하나만 확인해도</strong> 됩니다.</p>{tb([('주유구 뚜껑 안쪽','‘경유’, ‘DIESEL’, ‘디젤’이라고 적혀 있습니다. 가장 빠른 방법입니다.'),('자동차등록증','‘연료의 종류’ 칸에 경유라고 적혀 있습니다. <a href="car-registration-certificate.html">등록증 보는 법</a>'),('차 뒤나 옆의 글자','CRDi, VGT, e-VGT, dCi, e-XDi, 또는 220d·320d처럼 숫자 뒤에 붙은 d'),('요소수 주입구','주유구 옆에 파란 뚜껑이 하나 더 있으면 경유차입니다. 오래된 경유차에는 없을 수 있습니다.')],('볼 곳','경유차라면'))}
<svg viewBox="0 0 640 210" role="img" aria-label="주유구를 열었을 때 경유 글씨와 파란 요소수 뚜껑을 확인하는 그림" style="width:100%;max-width:640px;height:auto;display:block;margin:18px auto"><rect x="6" y="6" width="628" height="198" rx="16" fill="#f4f7fb" stroke="#c9d5e3"/><rect x="34" y="34" width="250" height="142" rx="18" fill="#fff" stroke="#8aa0b8" stroke-width="2"/><circle cx="112" cy="105" r="42" fill="#2b2f36"/><circle cx="112" cy="105" r="30" fill="#454b55"/><text x="112" y="111" text-anchor="middle" font-size="17" font-weight="700" fill="#fff">경유</text><circle cx="216" cy="105" r="30" fill="#1f6fd6"/><text x="216" y="111" text-anchor="middle" font-size="15" font-weight="700" fill="#fff">요소수</text><text x="312" y="66" font-size="19" font-weight="700" fill="#1a2433">① 연료 뚜껑의 글씨를 읽는다</text><text x="312" y="96" font-size="17" fill="#3c4a5c">‘경유’ 또는 ‘DIESEL’이면 경유차</text><text x="312" y="138" font-size="19" font-weight="700" fill="#1a2433">② 파란 뚜껑이 있는지 본다</text><text x="312" y="168" font-size="17" fill="#3c4a5c">연료가 아니라 요소수 자리</text></svg><p class="sec-sub">이해를 돕는 그림입니다. 뚜껑 위치와 색은 차마다 다릅니다.</p>
<h2>경유 넣는 차종 목록 ({n}종)</h2><p>카스펙북이 다루는 {total}종 가운데 경유 엔진이 있는 차를 모았습니다. 차 이름을 누르면 엔진오일 용량, 와이퍼 크기, 공기압까지 볼 수 있습니다. <strong>표에 있는 차라도 다른 엔진을 얹은 차는 휘발유나 LPG를 넣습니다.</strong> 기간은 그 세대가 나온 때이고, 디젤이 먼저 단종된 것을 확인한 차는 괄호에 적었습니다.</p>'''
for m in order: body+=f'<h3>{m} ({cnt(m)}종)</h3>'+lst(m)
body+=f'''<p>이 목록에 없다고 휘발유차라는 뜻은 아닙니다. i30, i40, QM5처럼 카스펙북에 아직 없는 차도 디젤이 있었습니다. 이럴 때는 주유구 글씨를 보세요.</p>
<h2>경유차로 착각하기 쉬운 차</h2><ul><li><strong><a href="../cars/tasman.html">타스만</a>, <a href="../cars/colorado.html">콜로라도</a>:</strong> 픽업트럭이지만 국내에서 파는 차는 휘발유 엔진입니다.</li><li><strong><a href="../cars/torres.html">토레스</a>, <a href="../cars/actyon.html">액티언</a>:</strong> 예전 쌍용 SUV와 달리 휘발유 엔진으로 나왔습니다.</li><li><strong><a href="../cars/porter2.html">포터2</a>, <a href="../cars/bongo3.html">봉고3</a>:</strong> 2023년 말부터 디젤 대신 LPG 엔진이 들어갑니다. 연식을 꼭 보세요.</li><li><strong><a href="../cars/k7-vg.html">1세대 K7</a>:</strong> 디젤은 2016년에 나온 2세대부터 있었습니다.</li></ul>
<h2>지금 새 차로 살 수 있는 국산 경유차</h2><p>빠르게 사라지고 있습니다. 투싼·스타리아·카니발 디젤이 먼저 끝났고, 2026년 하반기에는 쏘렌토 디젤도 생산을 마쳤다고 보도됐습니다. 남은 것은 KG모빌리티의 렉스턴과 픽업트럭 무쏘 정도입니다. 재고와 연식에 따라 달라지니 계약 전에 영업점에서 확인하세요.</p>
<h2>경유차가 정말 기름값이 덜 들까?</h2><p>요즘은 경유와 휘발유 값이 거의 같습니다. 2026년 12월 넷째 주 전국 평균은 경유 1,803원, 휘발유 1,811원입니다. 그래서 차이는 <strong>기름 단가가 아니라 연비</strong>에서 납니다. 같은 차의 두 엔진을 한 달 1,000km로 계산했습니다.</p>{tb([cost('sportage-nq5','2.0 디젤 (2024년까지)','1.6 가솔린 터보 2WD'),cost('gv70','2.2 디젤 (2024년까지)','2.5 터보 2WD'),cost('k7-yg','2.2 디젤 (2020년까지)','2.5 가솔린')],('차종','경유','휘발유','한 달 차이'),'out-table tight')}<p>경유차에는 요소수와 매연 필터(DPF) 관리가 더 붙습니다. 짧은 거리만 다닌다면 이 차이가 그대로 남지 않을 수 있습니다. 내 거리로 계산하려면 <a href="../tools/fuel-cost.html">유류비 계산기</a>를 쓰세요.</p>
<h2>잘못 넣었다면: 시동부터 멈추세요</h2><p>경유차가 이 실수를 더 많이 겪습니다. 휘발유 주유기는 직경 2.1~2.2cm로 가늘어서 구멍이 넓은 경유차에 쑥 들어가기 때문입니다.</p><ol><li><strong>시동을 걸지 않습니다.</strong> 뒤에 차가 기다려도 옮기지 마세요. 이미 걸었다면 바로 끕니다.</li><li>주유소 직원에게 알리고 <strong>영수증</strong>을 챙깁니다. 넣은 기름 종류와 양이 적혀 있습니다.</li><li>보험사 긴급출동을 불러 견인합니다. “경유차에 휘발유를 넣었고, 시동은 걸지 않았습니다”처럼 말하면 됩니다.</li><li>달리다가 알았다면 안전한 곳에 세우고 시동을 끈 뒤 견인을 부르세요.</li></ol><p>막는 방법은 간단합니다. 시동을 끄고, “가득이요” 대신 <strong>“경유 가득이요”</strong>라고 말하세요. 셀프 주유소에서는 색보다 <strong>글씨</strong>를 보세요. 휘발유는 노란색, 경유는 초록색인 곳이 많지만 파란색이나 검은색을 쓰는 곳도 있습니다.</p>
<h2>오래된 경유차라면 하나 더</h2><p>배출가스 5등급 차의 조기폐차와 매연저감장치 지원은 <strong>2026년을 끝으로 종료</strong>된다고 정부가 밝혔습니다. 4등급 경유차 지원은 이어질 예정이지만 금액과 조건은 해마다 바뀝니다. 내 차 등급은 자동차 배출가스 등급제 누리집에서 차량번호로 조회할 수 있습니다.</p>
<h2>주유 전 체크리스트</h2>{chk(['주유구 안쪽 글씨를 읽었다.','시동을 껐다.','주유기 손잡이의 ‘경유’ 글씨를 확인했다.','영수증의 기름 종류를 확인했다.','처음 타는 차라면 등록증이나 빌려준 곳에 물었다.'])}{faq(F)}<div class="guide-links"><a class="btn-link" href="../tools/fuel-cost.html">유류비 계산하기 →</a><a class="btn-link" href="../fuel-prices.html">싼 경유 주유소 찾기 →</a></div>'''
body+=src([('https://www.electimes.com/news/articleView.html?idxno=200934','전기신문 — 경유차에 휘발유를 넣었다면','주유구와 주유기 크기, 색깔 구별'),('https://www.hankyung.com/article/2026090558837','한국경제 — 혼유 사고와 한국소비자원 안내 (2026.9)','운행을 멈추고 영수증을 보관'),('https://www.consumernews.co.kr/news/articleView.html?idxno=758637','소비자가 만드는 신문 — 쏘렌토 디젤 단산 (2026.7)','2027년형은 휘발유·하이브리드만'),('https://v.daum.net/v/1ds1ure7Zd','다음 자동차 — 투싼·스타리아·카니발 디젤 단종','남은 국산 디젤 승용차'),('https://www.sisajournal-e.com/news/articleView.html?idxno=424314','시사저널e — 타스만과 무쏘 비교 (2026.10)','타스만은 휘발유만, 무쏘는 디젤 판매'),('https://www.hankyung.com/article/202312067561g','한국경제 — 포터·봉고 디젤 단종 뒤 LPG 출시','1톤 트럭 연료가 바뀐 때'),('https://zdnet.co.kr/view/?no=20260210220905','지디넷코리아 — 5등급차 지원 올해로 끝 (2026.2)','조기폐차·저감장치 지원 종료')])
body+=FOOT.format('엔진 목록은 카스펙북 차종 페이지에서 뽑았고, 연식과 트림에 따라 다를 수 있으니 주유 전에는 꼭 내 차의 주유구 표시를 보세요.')+rel([('adblue-refill-guide.html','요소수 넣는 법, 경고등이 떴을 때부터 보충까지'),('car-registration-certificate.html','자동차등록증 보는 법, 칸마다 무슨 뜻일까'),('fuel-tax-and-saving.html','유류세 인하와 기름값 아끼는 법')])
make('diesel-car-list','경유 넣는 차종 목록, 내 차 확인법 | 카스펙북',f'경유(디젤)를 넣는 국산차·수입차 {n}종을 제조사별 표로 모았어요. 내 차 연료 확인법과 잘못 넣었을 때 할 일도 있습니다.','경유 넣는 차종 목록과 내 차 연료 확인하는 법',f'<strong>결론부터:</strong> 이름이 같아도 엔진에 따라 경유차와 휘발유차가 나뉩니다. <strong>주유구 뚜껑 안쪽 글씨</strong>나 자동차등록증의 연료 칸을 보면 바로 알 수 있습니다. 카스펙북 {total}종 가운데 경유 엔진이 있는 차는 {n}종이고, 아래에 제조사별로 모았습니다.',body,F)
# ---------------- 2. 등록증
F=[('등록증을 차에 안 두면 과태료를 내나요?','아닙니다. 차 안에 두어야 한다는 규정은 2015년 8월에 자동차관리법에서 빠졌습니다. 잃어버리면 다시 발급받으면 됩니다.'),
('사진으로 찍어 둔 것도 쓸 수 있나요?','부품을 찾거나 보험료를 알아볼 때는 사진이면 충분합니다. 차를 팔거나 폐차할 때처럼 서류로 낼 때는 원본을 달라는 곳이 많으니 미리 물어보세요.'),
('등록증에 적힌 연식과 실제 출고한 해가 달라요.','제조사는 다음 해 모델을 미리 내놓습니다. 그래서 2026년 하반기에 산 차의 모델연도가 2027년일 수 있습니다. 세금 계산은 최초등록일을 봅니다.'),
('엔진 번호도 나오나요?','등록증의 원동기형식은 엔진 종류를 나타내는 기호입니다. 엔진 한 대마다 붙는 고유 번호는 아닙니다.')]
VIN=[('J','2018'),('K','2019'),('L','2020'),('M','2021'),('N','2022'),('P','2023'),('R','2024'),('S','2025'),('T','2026'),('V','2027')]
body=f'''<h2>등록증, 이렇게 생겼어요</h2><svg viewBox="0 0 640 330" role="img" aria-label="자동차등록증 앞면에서 자주 보는 칸을 표시한 예시 그림" style="width:100%;max-width:640px;height:auto;display:block;margin:14px auto"><rect x="6" y="6" width="628" height="318" rx="10" fill="#fffdf6" stroke="#b9ab86" stroke-width="2"/><text x="320" y="42" text-anchor="middle" font-size="22" font-weight="700" fill="#1a2433">자동차등록증 (예시)</text><g font-size="16" fill="#1a2433"><rect x="28" y="60" width="286" height="40" fill="#fff" stroke="#cbbf9d"/><text x="40" y="86">자동차등록번호</text><rect x="326" y="60" width="286" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="338" y="86">최초등록일 → 세금·검사</text><rect x="28" y="108" width="286" height="40" fill="#fff" stroke="#cbbf9d"/><text x="40" y="134">차명 · 차종 · 용도</text><rect x="326" y="108" width="286" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="338" y="134">형식 · 모델연도 → 부품</text><rect x="28" y="156" width="584" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="40" y="182">차대번호 (17자리) → 리콜 조회 · 부품 주문</text><rect x="28" y="204" width="286" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="40" y="230">배기량 → 자동차세</text><rect x="326" y="204" width="286" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="338" y="230">연료의 종류 → 주유</text><rect x="28" y="252" width="286" height="40" fill="#fff" stroke="#cbbf9d"/><text x="40" y="278">승차정원 · 최대적재량</text><rect x="326" y="252" width="286" height="40" fill="#fdecc8" stroke="#d9a441"/><text x="338" y="278">검사 유효기간 → 검사일</text></g></svg><p class="sec-sub">실제 서류를 옮긴 것이 아니라 칸의 뜻을 설명하려고 새로 그린 그림입니다. 발급 시기에 따라 칸의 자리와 번호가 다릅니다.</p>
<h2>칸마다 무슨 뜻이고 언제 쓰나요?</h2>{tb([('최초등록일','처음 번호판을 단 날입니다. 자동차세가 해마다 줄어드는 기준이고, 첫 검사 날짜도 여기서 시작합니다.'),('차종·용도','승용, 승합, 화물과 자가용, 영업용을 나눕니다. 세금과 검사 주기가 이 칸에서 갈립니다.'),('형식·모델연도','같은 이름이라도 세대를 구별해 줍니다. 부품을 살 때 차 이름보다 정확합니다.'),('차대번호','차마다 하나뿐인 17자리 번호입니다. 리콜 조회와 부품 주문에 씁니다.'),('원동기형식','엔진 종류를 나타내는 기호입니다. 엔진오일이나 필터를 고를 때 도움이 됩니다.'),('배기량','승용차 자동차세를 정하는 숫자입니다. 전기차에는 없습니다.'),('연료의 종류','휘발유, 경유, LPG, 전기처럼 넣을 연료가 적혀 있습니다.'),('승차정원·최대적재량','11인승부터는 승합차입니다. 화물차는 적재량으로 세금이 정해집니다.'),('검사 유효기간','다음 정기검사를 받아야 하는 날입니다. 요즘은 검사 결과를 전산에만 남기기도 하니, 오래된 날짜만 보이면 자동차365에서 다시 확인하세요.')],('칸 이름','뜻과 쓰임'))}
<h2>상황별로 볼 칸만 골라 보기</h2><h3>자동차세가 궁금할 때 → 배기량과 최초등록일</h3><p>예를 들어 배기량 1,598cc이고 2021년 3월에 처음 등록한 승용차라면, 2027년에는 7년째라 25% 줄어든 세금을 냅니다. 계산하면 1년에 약 <strong>{won(tax(1598,7))}</strong>입니다. 새 차일 때의 {won(tax(1598,1))}보다 7만 원 넘게 적습니다. 내 차는 <a href="../tools/car-tax.html">자동차세 계산기</a>에 두 칸만 옮겨 적으면 됩니다.</p><h3>부품을 살 때 → 모델연도와 차대번호</h3><p>“그랜저 와이퍼 주세요”라고 하면 세대가 여러 개라 틀리기 쉽습니다. 부품점에는 <strong>차대번호 17자리</strong>를 불러 주는 것이 가장 정확합니다. 인터넷에서 살 때는 모델연도를 상품 설명의 적용 연식과 맞춰 보세요. 규격은 <a href="../cars/index.html">차종 목록</a>에서 찾을 수 있습니다.</p><h3>중고차를 볼 때 → 차대번호와 최초등록일</h3><p>등록증의 차대번호가 <strong>차에 새겨진 번호와 같은지</strong> 직접 맞춰 보세요. 보통 앞유리 아래쪽이나 엔진룸, 조수석 바닥에 새겨져 있습니다. 한 글자라도 다르면 계약을 멈추고 이유를 물어야 합니다. 저당이 잡혔는지는 등록증이 아니라 <strong>자동차등록원부(을)</strong>에서 확인합니다.</p><h3>기름을 넣을 때 → 연료의 종류</h3><p>빌린 차나 중고로 막 산 차라면 이 칸부터 보세요. 경유차가 어떤 차인지는 <a href="diesel-car-list.html">경유 넣는 차종 목록</a>에 정리했습니다.</p>
<h2>차대번호로 모델연도 읽기</h2><p>차대번호의 <strong>앞에서 열 번째 글자</strong>가 모델연도입니다. 숫자 1, 0과 헷갈리는 I, O, Q와 U, Z는 쓰지 않습니다.</p>{tb([(f'{a[0]} · {b[0]}',f'{a[0]} = {a[1]}년',f'{b[0]} = {b[1]}년') for a,b in zip(VIN[::2],VIN[1::2])],('열 번째 글자','모델연도','모델연도'),'out-table tight')}<p>제조사와 공장에 따라 모델연도가 아니라 실제 만든 해를 적기도 합니다. 테슬라는 중국 상하이 공장 차에 생산연도를 쓴다고 안내합니다. 그래서 이 글자는 참고로만 쓰고, 정확한 연식은 등록증의 모델연도 칸을 보세요.</p>
<h2>잃어버렸을 때 다시 받는 법</h2>{tb([('자동차365 (car365.go.kr)','무료','소유자 본인만. 집에서 바로 인쇄'),('정부24 인터넷','600원','사본으로 안내됨'),('구청·차량등록사업소 방문','700원','원본. 대리인도 가능')],('받는 곳','수수료','알아 둘 점'),'out-table tight')}<p>먼저 <strong>자동차365에서 무료로</strong> 받아 보고, 원본을 요구하는 곳에 내야 하면 방문해서 받는 순서가 편합니다. 대신 받으러 가는 사람은 위임장과 소유자 신분증 사본이 필요합니다. 지역마다 요구하는 서류가 조금 다르니 전화로 확인하고 가세요. 어느 구청에서 받아도 됩니다.</p>
<h2>옛날과 달라진 점 두 가지</h2><ul><li><strong>차 안에 두지 않아도 됩니다.</strong> 비치 의무는 2015년에 없어졌습니다. 이름과 주소가 적혀 있으니 오히려 집에 두고 사진을 찍어 두는 편이 안전합니다.</li><li><strong>검사받을 때 꼭 내지 않아도 됩니다.</strong> 등록증 없이도 검사를 받을 수 있게 규정이 바뀌었습니다. 검사 날짜 계산은 <a href="car-inspection-guide.html">정기검사 주기 글</a>에서 다룹니다.</li></ul>
<h2>체크리스트</h2>{chk(['등록증 앞면을 휴대폰으로 찍어 두었다.','차대번호 17자리를 메모해 두었다.','검사 유효기간 끝 날짜를 달력에 적었다.','연료의 종류를 확인했다.','이사했다면 주소가 바뀌었는지 확인했다.'])}{faq(F)}<div class="guide-links"><a class="btn-link" href="../tools/car-tax.html">자동차세 계산하기 →</a><a class="btn-link" href="../tools/inspection.html">검사 날짜 계산하기 →</a></div>'''
body+=src([('https://www.law.go.kr/%EB%B2%95%EB%A0%B9/%EC%9E%90%EB%8F%99%EC%B0%A8%EA%B4%80%EB%A6%AC%EB%B2%95','국가법령정보센터 — 자동차관리법 제18조','비치 의무 삭제(2015.8.11), 재발급 신청'),('https://www.law.go.kr/flDownload.do?gubun=&flSeq=94759169&bylClsCd=110202','국가법령정보센터 — 자동차등록증 서식(2010년)','등록증에 들어가는 칸'),('https://opinion.lawmaking.go.kr/gcom/ogLmPp/64144','국민참여입법센터 — 자동차관리법 시행규칙 개정안','검사 때 등록증 제시 의무 폐지'),('https://www.010car.kr/blog/car-registration-reissue/','010car — 등록증 재발급 안내 (2026.12)','받는 곳별 수수료와 서류'),('https://v.daum.net/v/20250716200002632?f=p','다음 자동차 — 연식과 연형 차이','차대번호 열 번째 자리, 쓰지 않는 글자'),('https://service.tesla.com/docs/ModelY/ServiceManual/2025/en-us/GUID-BB4CE449-3F8E-4905-AF4A-96DFA87535B5.html','테슬라 정비 설명서 — 차대번호','공장에 따라 생산연도를 쓰는 예')])
body+=FOOT.format('수수료와 서류는 바뀔 수 있으니 신청 화면이나 관할 구청 안내를 마지막으로 확인하세요.')+rel([('used-car-checklist.html','중고차 살 때 확인할 것, 서류부터 계약서까지'),('car-title-transfer.html','자동차 명의이전 서류와 비용'),('pickup-truck-tax.html','픽업트럭 자동차세 28,500원의 이유와 단점')])
make('car-registration-certificate','자동차등록증 보는 법과 무료 재발급 | 카스펙북','배기량, 차대번호, 최초등록일, 검사 유효기간 칸의 뜻과 언제 쓰는지, 자동차365에서 무료로 다시 받는 법을 정리했어요.','자동차등록증 보는 법, 칸마다 무슨 뜻일까','<strong>결론부터:</strong> 다 외울 필요 없습니다. 세금은 <strong>배기량과 최초등록일</strong>, 부품은 <strong>차대번호와 모델연도</strong>, 검사는 <strong>유효기간</strong>, 주유는 <strong>연료의 종류</strong>만 보면 됩니다. 잃어버렸다면 자동차365에서 본인이 무료로 다시 받을 수 있습니다.',body,F)
# ---------------- 3. 요소수
F=[('요소수는 한 번에 얼마나 넣어야 하나요?','경고문이 “충분히 보충하라”고 안내하므로 조금만 넣으면 경고가 안 꺼질 수 있습니다. 탱크 크기는 차마다 달라 쏘렌토는 14L, 팰리세이드는 15L입니다. 넘치지 않을 만큼만 넣으세요.'),
('휘발유차에도 요소수를 넣나요?','아닙니다. 요소수는 경유차의 배출가스를 줄이는 데 씁니다. 휘발유, LPG, 하이브리드, 전기차에는 주입구가 없습니다.'),
('브랜드가 다른 요소수를 섞어도 되나요?','설명서는 브랜드가 아니라 ISO 22241 규격을 지키라고 안내합니다. 병에 이 표시가 없는 제품은 쓰지 마세요.'),
('넣었는데도 경고등이 안 꺼져요.','시동 버튼을 켠 상태로 두고 경고문이 사라지는지 기다려 보세요. 그래도 남아 있거나 ‘시스템을 점검하십시오’라고 나오면 부품 문제일 수 있으니 서비스센터로 가세요.')]
body=f'''<h2>경고문은 네 단계로 바뀝니다</h2><p>현대 투싼 디젤 설명서를 보면, 남은 요소수로 갈 수 있는 거리가 약 2,400km 아래로 내려갈 때부터 알려 줍니다. 갑자기 멈추는 것이 아니라 여러 번 기회를 줍니다.</p>{tb([('1단계','요소수가 적다는 알림','다음 주유 때 함께 넣기'),('2단계','보충하라는 알림','이번 주 안에 넣기'),('3단계','몇 km 뒤 <strong>재시동 불가</strong> 예고','시동을 끄기 전에 넣을 곳부터 정하기'),('4단계','요소수가 떨어짐','<strong>시동이 다시 걸리지 않음</strong>')],('단계','계기판이 알리는 내용','할 일'),'out-table tight')}<p>처음 알려 주는 거리는 차마다 다릅니다. 기아 모하비는 1,200km부터 알려 준다고 안내됩니다. 표시된 거리도 운전 습관에 따라 달라지니 숫자를 끝까지 믿고 버티지 마세요.</p>
<h3>내 차는 며칠 남았을까?</h3><p>하루에 달리는 거리로 나눠 보면 감이 옵니다.</p>{tb([('하루 30km','80일','40일'),('하루 60km','40일','20일'),('하루 100km','24일','12일')],('달리는 거리','2,400km 남았을 때','1,200km 남았을 때'),'out-table tight')}
<h2>직접 넣는 순서</h2><ol><li><strong>평평한 곳에 세우고 시동을 끕니다.</strong> 주차 브레이크도 겁니다.</li><li>주유구 덮개를 엽니다. 연료 뚜껑 옆의 <strong>파란 뚜껑</strong>이 요소수 자리입니다. 안 보이면 설명서에서 위치를 찾으세요.</li><li>파란 뚜껑을 시계 반대 방향으로 돌려 엽니다.</li><li>병에 든 주입 호스를 끼우고 천천히 붓습니다. 넘치지 않게 합니다.</li><li>뚜껑을 시계 방향으로 끝까지 잠그고, 흘린 것은 물로 닦습니다.</li><li>시동 버튼을 켠 상태로 두고 <strong>경고문이 사라진 뒤에</strong> 시동을 겁니다.</li></ol><p>처음이라 불안하면 요소수 주입기가 있는 주유소를 이용하세요. 주입기로 넣으면 흘릴 일이 적습니다.</p>
<h2>절대 하면 안 되는 네 가지</h2>{tb([('경유 넣는 곳에 붓기','가장 큰 실수입니다. 연료 장치가 녹슬고 시동이 꺼질 수 있습니다. 잘못 부었다면 시동을 걸지 말고 바로 견인을 부르세요.'),('물을 섞기','양이 모자라도 안 됩니다. 묽어지면 더 쉽게 얼고, 차가 불량 요소수로 알아챌 수 있습니다.'),('쓰던 것을 다시 넣기','탱크에서 빼낸 요소수는 먼지와 금속이 섞여 다시 쓸 수 없습니다.'),('아무 통에나 옮겨 담기','알루미늄이나 구리, 아연도금 통은 요소수에 녹아 나옵니다. 플라스틱 전용 통을 쓰세요.')],('하지 말 것','이유'))}<p>규격이 다른 요소수가 들어가면 ‘적합한 요소수가 아닙니다’라는 경고가 뜨고, <strong>50km를 더 달린 뒤에는</strong> 다시 시동이 걸리지 않게 됩니다. 병에 <strong>ISO 22241</strong>이 적힌 제품을 고르세요.</p>
<h2>겨울에는 얼 수 있어요</h2><p>영하 11℃ 아래에 오래 세워 두면 요소수가 얼 수 있습니다. 이때는 남은 양이 엉뚱하게 표시되기도 합니다. 얼었다고 바로 고장은 아닙니다. 현대 상용차 설명서는 시동을 걸면 녹이는 장치가 저절로 작동하고, 달리기 시작해 30~60분쯤 걸린다고 안내합니다. 다만 영하의 날씨에 병을 차 안이나 베란다에 두면 병 속에서 얼 수 있으니 실내에 두세요. 여름에는 50℃가 넘으면 암모니아 냄새가 날 수 있어 햇볕이 드는 트렁크 보관도 좋지 않습니다.</p>
<h2>손이나 차에 묻었다면</h2><ul><li><strong>손과 눈:</strong> 바로 깨끗한 물로 씻습니다.</li><li><strong>옷:</strong> 갈아입고 물로 빱니다.</li><li><strong>차 표면:</strong> 찬물에 적신 헝겊으로 닦습니다. 하얗게 굳은 가루도 찬물로 녹습니다.</li><li><strong>삼켰을 때:</strong> 입을 헹구고 물을 많이 마신 뒤 병원에 가세요. 아이 손이 닿지 않는 곳에 두세요.</li></ul>
<h2>내 차에 요소수가 필요한가요?</h2><p>모든 경유차가 쓰는 것은 아닙니다. 연식이 오래된 차에는 이 장치가 없습니다. 예를 들어 그랜드 스타렉스는 2016년형부터 들어갔습니다. 확인하는 법은 두 가지입니다. 주유구 근처에 파란 뚜껑이 있는지 보고, 취급설명서에서 ‘요소수’를 찾아보세요.</p>{tb([('<a href="../cars/palisade-lx2.html">팰리세이드 LX2</a>','15L','2023년 설명서'),('<a href="../cars/sorento-mq4.html">쏘렌토 MQ4</a>','14L','2022년 설명서')],('차종','요소수 탱크','확인한 자료'),'out-table tight')}<p>다른 차는 설명서로 확인하지 못해 적지 않았습니다. 경유차인지부터 헷갈리면 <a href="diesel-car-list.html">경유 넣는 차종 목록</a>을 먼저 보세요.</p>
<h2>보충 전 체크리스트</h2>{chk(['시동을 껐다.','파란 뚜껑인지 한 번 더 봤다.','병에 ISO 22241 표시가 있다.','물이나 다른 액체를 섞지 않았다.','넣은 뒤 경고문이 사라진 것을 보고 시동을 걸었다.'])}{faq(F)}<div class="guide-links"><a class="btn-link" href="../repair-shops.html">가까운 정비소 찾기 →</a><a class="btn-link" href="../replacement-check.html">소모품 교체 시기 보기 →</a></div>'''
body+=src([('https://ownersmanual.hyundai.com/full_webhelp/NX4/2025/ko_KR/id511f93966a5.html','현대자동차 투싼 취급설명서 (2025)','경고 단계, 2,400km, 넣는 순서, 영하 11℃, 금지 사항'),('https://ownersmanual.hyundai.com/full_webhelp/LX2/2023/ko_KR/ideba832e15c7.html','현대자동차 팰리세이드 취급설명서 (2023)','요소수 15L, ISO 22241'),('https://ownersmanual.kia.com/full_webhelp/MQ4/2022/ko_KR/topics/t01118.html','기아 쏘렌토 취급설명서 (2022)','요소수 14L'),('https://www.010car.kr/blog/urea-solution/','010car — 요소수 보충 안내 (2026.12)','기아 모하비 1,200km 기준'),('https://feed.viewus.co.kr/ai/article/399463/','viewus — 겨울철 요소수 주의점 (2026.12)','얼었을 때 녹는 시간'),('https://www.mt.co.kr/industry/2021/09/26/2021092610545771917','머니투데이 — 요소수 경고등','경고 단계와 규격')])
body+=FOOT.format('경고 문구와 거리는 차종마다 다릅니다. 내 차 취급설명서의 요소수 항목을 먼저 보세요.')+rel([('diesel-car-list.html','경유 넣는 차종 목록과 내 차 연료 확인하는 법'),('warning-light-priority.html','계기판 경고등 색깔별 확인 순서'),('winter-battery.html','겨울 배터리 방전 원인과 시동 거는 법')])
make('adblue-refill-guide','요소수 넣는 법과 경고등 대처 순서 | 카스펙북','요소수 경고가 뜨면 몇 km 더 갈 수 있는지, 직접 넣는 순서, 물을 섞으면 안 되는 이유, 겨울 보관법을 설명서로 정리했어요.','요소수 넣는 법, 경고등이 떴을 때부터 보충까지','<strong>결론부터:</strong> 첫 경고가 떠도 보통 1,000km 넘게 여유가 있습니다. 하지만 바닥나면 <strong>시동이 다시 걸리지 않습니다.</strong> 시동을 끄고 주유구 옆 <strong>파란 뚜껑</strong>에 ISO 22241 표시가 있는 제품을 넣으면 됩니다. 경유 넣는 곳에 부으면 큰 고장으로 이어집니다.',body,F)
# ---------------- 4. 픽업 세금
P=[('rexton-sports',2157),('tasman',2497),('colorado',3649)]
ten=lambda cc:sum(tax(cc,a) for a in range(1,11))
F=[('무쏘 EV 같은 전기 픽업도 28,500원인가요?','화물차로 등록되면 연료와 상관없이 적재량으로 정합니다. 1톤 이하 자가용이면 28,500원입니다. 전기 승용차의 13만 원보다도 적습니다.'),
('픽업트럭도 1월에 연납하면 할인되나요?','네. 다만 1년 세금이 28,500원이라 아끼는 돈은 1,300원쯤입니다.'),
('카니발 11인승을 사면 세금이 싸지나요?','자동차세는 65,000원으로 줄어듭니다. 대신 1종 보통 면허가 필요하고 검사를 더 자주 받습니다. 세금만 보고 고르면 불편할 수 있습니다.'),
('차가 오래되면 픽업트럭 세금도 줄어드나요?','아닙니다. 해마다 5%씩 줄어드는 것은 자가용 승용차뿐입니다. 화물차와 승합차는 10년이 지나도 같은 금액입니다.')]
base=40000000/1.1; a7,a5=math.floor(base*.07/10)*10,math.floor(base*.05/10)*10
body=f'''<h2>왜 28,500원일까?</h2><p>자동차세는 차의 종류마다 매기는 방법이 다릅니다. 승용차는 <strong>배기량</strong>, 화물차는 <strong>짐을 실을 수 있는 무게</strong>, 승합차는 <strong>크기</strong>를 봅니다. 픽업트럭은 짐칸이 나뉘고 위가 열려 있어 화물차로 등록됩니다. 그래서 3,600cc 엔진을 얹어도 1톤 이하면 세금이 같습니다.</p>{tb([('승용차 (1,600cc 초과)','1cc에 200원','30% 더함','3년째부터 줄어듦'),('승합차 (11인승 이상 소형)','65,000원','없음','줄지 않음'),('화물차 1톤 이하','28,500원','없음','줄지 않음'),('화물차 1톤 초과 2톤 이하','34,500원','없음','줄지 않음')],('자가용 기준','1년 세금','지방교육세','오래된 차'),'out-table tight')}
<h2>승용차였다면 얼마였을까?</h2><p>같은 엔진을 승용차 방식으로 계산해 비교했습니다.</p>{tb([(f'<a href="../cars/{s}.html">{M[s]["name"]}</a> ({cc:,}cc)','28,500원',won(tax(cc,1)),won(tax(cc,1)-28500)) for s,cc in P],('차종','실제 세금','승용차였다면 (새 차)','1년 차이'),'out-table tight')}<p>승용차는 해마다 세금이 줄기 때문에 차이도 조금씩 좁혀집니다. <strong>10년을 더하면</strong> 렉스턴 스포츠는 28만 5,000원, 같은 배기량 승용차는 약 {round(ten(2157)/10000):,}만 원입니다. 차이는 약 {round((ten(2157)-285000)/10000):,}만 원입니다.</p>
<h2>살 때 내는 세금도 다릅니다</h2><p>취득세는 승용차가 7%, 화물차와 승합차는 5%입니다. 부가세를 넣은 차값이 4,000만 원이면 이렇게 됩니다. 취득세는 부가세를 뺀 {round(base/10000):,}만 원에 매깁니다.</p>{tb([('승용차 7%',won(a7)),('픽업트럭 5%',won(a5)),('차이',f'<strong>{won(a7-a5)}</strong>')])}<p>픽업트럭에는 개별소비세와 거기에 붙는 교육세도 없습니다. 이 몫은 차값에 이미 반영돼 있어 따로 돌려받는 것은 아닙니다. 내 차값으로 계산하려면 <a href="../tools/acquisition-tax.html">취등록세 계산기</a>에서 ‘화물차’를 고르세요.</p>
<h2>대신 이런 점이 불편합니다</h2><h3>1. 검사를 더 자주 받습니다</h3>{tb([('승용차','5년','2년마다'),('소형 화물차·소형 승합차','2년','4년까지 2년마다, 그 뒤 <strong>1년마다</strong>')],('자가용 기준','새 차 첫 검사','그다음'),'out-table tight')}<p>10년 동안 타면 승용차는 3번, 픽업트럭은 8번쯤 검사를 받습니다. 검사 수수료와 하루의 시간이 더 드는 셈입니다. 날짜는 <a href="car-inspection-guide.html">정기검사 주기 글</a>을 참고하고, 등록증의 유효기간을 꼭 확인하세요.</p><h3>2. 고속도로 1차로를 달릴 수 없습니다</h3><p>화물차는 오른쪽 차로로 다녀야 합니다. 추월하려고 해도 맨 왼쪽 1차로에는 들어갈 수 없습니다. SUV처럼 생겼지만 규칙은 트럭과 같습니다.</p><h3>3. 보험료는 견적을 받아 봐야 압니다</h3><p>자료마다 말이 다릅니다. 2025년 신문 기사는 1톤 이하면 승용차와 같은 보험료를 낸다고 적었고, 실제 견적을 비교한 개인 블로그는 1년에 35만 원쯤 더 나왔다고 썼습니다. 가입 조건에 따라 달라지니 <strong>계약 전에 내 이름으로 견적</strong>을 받으세요. 승용차로 쌓은 할인 등급을 이어 쓸 수 있는지도 함께 물어보세요.</p><h3>4. 주차가 어려울 수 있습니다</h3><p>렉스턴 스포츠는 길이가 약 5.1m, 타스만과 콜로라도는 약 5.4m라 주차 칸 밖으로 나오기 쉽습니다. 화물차 출입을 막는 아파트나 주차장도 있습니다. 사기 전에 관리사무소에 물어보는 편이 안전합니다.</p>
<h2>카니발·스타리아는 몇 인승인지가 중요합니다</h2><p>같은 이름이라도 9인승까지는 승용차, 11인승부터는 승합차입니다.</p>{tb([('<a href="../cars/carnival-yp.html">카니발 YP</a> 2.2 디젤',won(tax(2199,1)),'65,000원'),('<a href="../cars/staria-us4.html">스타리아</a> LPG 3.5',won(tax(3470,1)),'65,000원')],('차종','9인승 이하 (새 차)','11인승'),'out-table tight')}<p>11인승은 1종 보통 면허가 있어야 몰 수 있습니다. 2종 보통은 10인승까지입니다. 가족이 함께 몰 차라면 면허부터 확인하세요.</p>
<h2>이런 분께 맞습니다</h2><ul><li><strong>잘 맞는 경우:</strong> 캠핑이나 낚시 짐을 자주 싣고, 배기량이 큰 차를 오래 탈 사람</li><li><strong>다시 생각할 경우:</strong> 고속도로 출퇴근이 길거나, 좁은 지하 주차장을 쓰거나, 1년에 1만 km도 안 타는 사람. 이때는 연비와 검사 번거로움이 세금 이득을 깎아 먹습니다.</li></ul>
<h2>계약 전 체크리스트</h2>{chk(['등록 구분이 화물인지 승용인지 확인했다.','최대적재량이 1톤 이하인지 봤다.','내 이름으로 보험 견적을 받았다.','집과 회사 주차장에 화물차가 들어갈 수 있는지 물었다.','함께 몰 가족의 면허 종류를 확인했다.'])}{faq(F)}<div class="guide-links"><a class="btn-link" href="../tools/car-tax.html">자동차세 계산하기 →</a><a class="btn-link" href="../tools/acquisition-tax.html">취등록세 계산하기 →</a></div>'''
body+=src([('https://www.gn.go.kr/www/contents.do?key=244','강릉시청 — 자동차세 세율 (지방세법 제127조)','승용차 cc당 세액, 승합차 65,000원, 화물차 28,500원'),('https://www.yangsan.go.kr/portal/contents.do?mid=0205040203','양산시청 — 자동차세','지방교육세와 해마다 줄어드는 세금은 자가용 승용차만'),('https://www.law.go.kr/LSW/flDownload.do?gubun=&flSeq=164702073&bylClsCd=110201','국가법령정보센터 — 자동차검사 유효기간 (별표 15의2)','소형 화물·승합차 검사 주기'),('https://www.khan.co.kr/article/202503162028015','경향신문 — 픽업트럭의 두 얼굴 (2025.3)','취득세 5%, 1차로 금지, 보험료'),('https://namu.wiki/w/%EC%9E%90%EB%8F%99%EC%B0%A8%EC%84%B8','나무위키 — 자동차세','1톤 초과 2톤 이하 34,500원'),('https://repnam.kr/%ED%99%94%EB%AC%BC%EC%B0%A8-%EC%84%B8%EA%B8%88/','개인 블로그 — 픽업트럭 보험료 비교','실제 견적 예시')])
body+=FOOT.format('세금은 자가용 기준으로 직접 계산한 값이며, 실제 고지액은 위택스나 관할 구청에서 확인하세요.')+rel([('car-tax-annual-payment.html','자동차세 연납으로 아끼는 법'),('light-car-benefits.html','경차 혜택 총정리, 유류세 환급과 세금 차이'),('diesel-car-list.html','경유 넣는 차종 목록과 내 차 연료 확인하는 법')])
make('pickup-truck-tax','픽업트럭 자동차세 28,500원과 단점 | 카스펙북','타스만·렉스턴 스포츠는 왜 1년 28,500원일까요? 승용차였을 때와 비교하고 검사 주기, 차로 제한, 보험료 단점도 정리했어요.','픽업트럭 자동차세는 왜 28,500원일까? 승용차와 비교',f'<strong>결론부터:</strong> 픽업트럭은 화물차라 배기량과 상관없이 <strong>1년에 28,500원</strong>만 냅니다. 렉스턴 스포츠가 승용차였다면 새 차일 때 {won(tax(2157,1))}입니다. 대신 4년이 지나면 해마다 검사를 받고, 고속도로 1차로를 달릴 수 없습니다. 세금만 보고 고르면 후회할 수 있어 장단점을 함께 정리했습니다.',body,F)
# ---------------- 등록
p='guides/index.html'; t=open(p,encoding='utf8').read()
li=lambda u,s:f'<li class="guide-item"><a href="{u}"><strong>{s}</strong></a></li>'
def after(a,new):
    global t
    i=t.index(f'<li class="guide-item"><a href="{a}">'); j=t.index('</li>',i)+5; t=t[:j]+new+t[j:]
if 'diesel-car-list' not in t:
    after('light-car-benefits.html',li('pickup-truck-tax.html','픽업트럭 자동차세와 단점')+li('car-registration-certificate.html','자동차등록증 보는 법'))
    after('car-ac-smell.html',li('diesel-car-list.html','경유 넣는 차종 목록')+li('adblue-refill-guide.html','요소수 넣는 법'))
    open(p,'w',encoding='utf8').write(t)
s=open('sitemap.xml',encoding='utf8').read(); r=open('rss.xml',encoding='utf8').read()
for g in ('diesel-car-list','car-registration-certificate','adblue-refill-guide','pickup-truck-tax'):
    u=f'https://carspecbook.com/guides/{g}.html'; x=open(f'guides/{g}.html',encoding='utf8').read()
    if u not in s: s=s.replace('</urlset>',f'<url><loc>{u}</loc><lastmod>{D}</lastmod></url>\n</urlset>')
    r=re.sub(r'<item>(?:(?!</item>).)*'+re.escape(u)+r'.*?</item>\n?','',r,flags=re.S)
    ti=re.search('<h1>(.*?)</h1>',x)[1]; de=re.search('name="description" content="(.*?)"',x)[1]
    r=r.replace('<item>',f'<item><title>{ti} | 카스펙북</title><link>{u}</link><guid>{u}</guid><description>{de}</description><pubDate>Mon, 28 Dec 2026 00:00:00 +0900</pubDate></item>\n<item>',1)
open('sitemap.xml','w',encoding='utf8').write(s); open('rss.xml','w',encoding='utf8').write(r)
# 관련 글 링크
def link(p,a,b):
    t=open(p,encoding='utf8').read()
    if b in t: return
    assert a in t,(p,a[:60]); open(p,'w',encoding='utf8').write(t.replace(a,b,1))
def addrel(p,u,txt):
    t=open(p,encoding='utf8').read()
    if u in t: return
    i=t.index('<h2>다른 글도 읽어 보세요</h2>'); j=t.index('</ul>',i); t=t[:j]+f'<li><a href="{u}">{txt}</a></li>'+t[j:]; open(p,'w',encoding='utf8').write(t)
addrel('guides/fuel-tax-and-saving.html','diesel-car-list.html','경유 넣는 차종 목록과 내 차 연료 확인하는 법')
addrel('guides/warning-light-priority.html','adblue-refill-guide.html','요소수 넣는 법, 경고등이 떴을 때부터 보충까지')
addrel('guides/used-car-checklist.html','car-registration-certificate.html','자동차등록증 보는 법, 칸마다 무슨 뜻일까')
addrel('guides/car-title-transfer.html','car-registration-certificate.html','자동차등록증 보는 법, 칸마다 무슨 뜻일까')
addrel('guides/car-tax-annual-payment.html','pickup-truck-tax.html','픽업트럭 자동차세는 왜 28,500원일까? 승용차와 비교')
addrel('guides/light-car-benefits.html','pickup-truck-tax.html','픽업트럭 자동차세는 왜 28,500원일까? 승용차와 비교')
link('tools/car-tax.html','<strong>자동차세 연납으로 아끼는 법</strong></a>','<strong>자동차세 연납으로 아끼는 법</strong></a> · <a href="../guides/pickup-truck-tax.html"><strong>픽업트럭 자동차세와 단점</strong></a>')
for sl in ('tasman','rexton-sports','colorado'):
    link(f'cars/{sl}.html','대신 해가 지나도 줄지 않아요.</p>','대신 해가 지나도 줄지 않아요. <a href="../guides/pickup-truck-tax.html">픽업트럭 세금과 단점 자세히 보기</a></p>')
k=0
for m in ('현대','기아','제네시스','KG모빌리티','르노코리아','쉐보레'):
    for c,_ in mk[m]:
        q=f'cars/{c["s"]}.html'; x=open(q,encoding='utf8').read()
        if 'diesel-car-list' in x: continue
        a='유류세 인하는 2027년 1월 31일까지예요.'
        if a in x: x=x.replace(a,a+' 엔진별 연료가 헷갈리면 <a href="../guides/diesel-car-list.html">경유 넣는 차종 목록</a>을 보세요.',1); k+=1; open(q,'w',encoding='utf8').write(x)
print('diesel',n,'linked',k)
