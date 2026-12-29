"""2026-12-29 새 글 3편. 숫자는 차종 페이지 표에서 그대로 읽어 온다."""
import re,json,html
src0=open('tools-src/make_guides_1228.py',encoding='utf8').read().split('won=lambda')[0].replace("D='2026-12-28'","D='2026-12-29'")
exec(src0)
won=lambda n:f'{int(round(n)):,}'
tx=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('<svg.*?</svg>','',x,flags=re.S)))).strip()
P={c['s']:open(f"cars/{c['s']}.html",encoding='utf8').read() for c in DB}
def spec(t,k):
    m=re.search(r'<th scope="row">'+k+r'</th>\s*<td[^>]*>(.*?)</td>',t,re.S); return tx(m[1]) if m else ''
nm=lambda c:f'<a href="../cars/{c["s"]}.html">{c["name"]}</a>'
# ---------- 1. 런플랫
F=[('런플랫인지 어떻게 알아요?','타이어 옆면 글자를 보세요. BMW용은 동그라미 안에 RSC라고 적혀 있습니다. 상표마다 SSR(콘티넨탈), RFT(브리지스톤), ZP(미쉐린), ROF(굿이어), r-f(피렐리)처럼 다르게 적습니다.'),
('런플랫을 일반 타이어로 바꿔도 되나요?','달 수는 있지만 펑크가 나면 바로 서야 하고, 트렁크에 스페어타이어도 없습니다. 바꾼다면 타이어 수리 키트를 싣고 긴급출동 번호를 저장해 두세요. 네 개를 같은 종류로 맞추는 것이 기본입니다.'),
('경고등이 떴는데 겉으로는 멀쩡해 보여요','런플랫은 옆면이 단단해 바람이 빠져도 눈으로는 티가 잘 나지 않습니다. 눈으로 판단하지 말고 공기압을 재거나 계기판 수치를 보세요.')]
body='''<h2>스페어타이어가 없는 이유</h2><p>런플랫은 옆면을 두껍게 보강한 타이어입니다. 바람이 다 빠져도 옆면이 차 무게를 버텨서, 길가에서 타이어를 갈지 않고 정비소까지 갈 수 있습니다. 그래서 런플랫을 다는 차는 스페어타이어를 싣지 않는 경우가 많습니다.</p>
<h2>펑크가 나면 이 순서대로 하세요</h2><ol><li><strong>속도부터 줄입니다.</strong> 공기압 경고등이 켜지면 급하게 핸들을 꺾거나 브레이크를 세게 밟지 말고 천천히 시속 80km 아래로 내립니다.</li><li><strong>런플랫인지 확인합니다.</strong> 안전한 곳에 세우고 옆면 표시를 봅니다. 런플랫이 아니면 더 달리지 말고 긴급출동을 부릅니다.</li><li><strong>가까운 타이어 가게로 갑니다.</strong> 바람이 빠진 순간부터 80km(벤츠는 50km) 안쪽이 한계라고 생각하세요. 짐이 많거나 고속도로라면 더 짧게 잡으세요.</li><li><strong>옆면이 찢어졌거나 차가 심하게 떨리면 멈춥니다.</strong> 런플랫이라도 옆면이 상하면 버티지 못합니다.</li><li><strong>얼마나 달렸는지 말합니다.</strong> 가게에서 고칠지 바꿀지 정할 때 필요한 정보입니다.</li></ol>'''
body+='<h2>세 가지 방식을 비교하면</h2>'+tb([('런플랫','시속 80km 이하로 약 80km','가까운 가게로 이동'),('수리 키트(액체+공기펌프)','시속 80km 이하로 200km 안쪽(현대차 설명서 기준)','옆면이 찢어지면 못 씀'),('스페어타이어','갈아 끼우면 이동 가능','임시용은 옆면에 적힌 속도를 지킴')],('방식','펑크 뒤 갈 수 있는 거리','기억할 점'))
body+='<h2>벤츠는 거리를 더 짧게 잡으세요</h2><p>같은 런플랫이라도 차 회사가 정한 거리가 다릅니다. 호주 브리지스톤 기술 담당자는 일반적인 런플랫을 시속 80km로 80km까지 쓰도록 만든다고 설명하면서, 벤츠의 ‘익스텐디드 모빌리티’ 타이어는 <strong>50km를 넘기지 않는 것</strong>이 권고라고 예를 들었습니다. 그러니 80km는 모든 차의 약속이 아니라 가장 흔한 기준입니다. 내 차 설명서의 ‘타이어’ 부분에서 숫자를 한 번 찾아 두면 막상 펑크가 났을 때 헤매지 않습니다.</p>'
body+='<h2>좋은 점과 아쉬운 점</h2>'+tb([('안전','갓길에서 타이어를 갈지 않아도 됨','옆면이 찢어지면 일반 타이어처럼 서야 함'),('무게와 공간','스페어타이어 자리가 짐칸이 됨','타이어 하나하나는 더 무거움'),('승차감','바람이 빠져도 핸들이 갑자기 쏠리지 않음','옆면이 단단해 딱딱하고 시끄럽다는 평이 있음'),('값','견인을 부를 일이 줄어듦','같은 크기 일반 타이어보다 비싼 편')],('항목','좋은 점','아쉬운 점'))
body+='<h2>고쳐 쓸까, 새로 살까</h2><p>못이 바닥 한가운데 박혔고 바람이 빠진 채로 거의 달리지 않았다면 고칠 수 있는 경우가 있습니다. 하지만 바람이 빠진 상태로 달린 런플랫은 겉이 멀쩡해도 안쪽이 상했을 수 있습니다. 그래서 가게에서 타이어를 휠에서 떼어 <strong>안쪽을 직접 보고</strong> 정해야 합니다. 얼마나 달렸는지 모르거나 옆면에 상처가 있으면 새 타이어로 바꾸는 쪽이 안전합니다. 한쪽만 새로 끼우면 좌우 높이가 달라질 수 있으니, 같은 축의 두 개를 함께 바꿀지도 물어보세요.</p>'
body+='<h2>공기압 경고 장치가 꼭 있어야 하는 이유</h2><p>일반 타이어는 바람이 빠지면 납작해져서 운전자가 바로 알아챕니다. 런플랫은 버티는 힘이 좋아 펑크가 난 줄 모르고 계속 달릴 수 있습니다. 그래서 타이어 회사도 공기압 경고 장치(TPMS)가 달린 차에만 끼우라고 안내합니다. 경고등이 고장 난 채로 다니고 있다면 런플랫의 장점이 위험으로 바뀝니다.</p>'
body+='<h2>옆면에서 찾을 글자</h2>'+tb([('BMW 승인 표시','동그라미 안에 RSC'),('콘티넨탈','SSR'),('브리지스톤','RFT'),('미쉐린','ZP'),('굿이어','ROF'),('피렐리','r-f')],('상표','런플랫 표시'))
body+='<svg viewBox="0 0 320 120" role="img" aria-label="바람이 빠졌을 때 일반 타이어는 주저앉고 런플랫은 옆면이 버티는 그림" style="max-width:420px;width:100%;height:auto;display:block;margin:16px auto"><g fill="none" stroke="currentColor" stroke-width="3"><path d="M10 100h300"/><path d="M45 100q-14-10 0-24l8-26h44l8 26q14 14 0 24z"/><path d="M212 100l-6-24 6-46h56l6 46-6 24z"/><path d="M212 100l-6-24 6-46M268 100l6-24-6-46" stroke-width="8"/></g><g fill="currentColor" font-size="13" text-anchor="middle"><text x="75" y="118">일반: 주저앉음</text><text x="240" y="118">런플랫: 옆면이 버팀</text></g></svg>'
body+='<h2>수입차를 탄다면 미리 해 둘 일</h2>'+chk(['네 바퀴 옆면을 보고 런플랫인지 확인하기','트렁크 바닥을 열어 스페어타이어나 수리 키트가 있는지 보기','보험사 긴급출동 번호와 가까운 타이어 가게 저장하기','한 달에 한 번 식은 상태에서 공기압 재기','중고로 샀다면 앞 주인이 일반 타이어로 바꿨는지 보기'])
body+='<p>이 사이트에는 '+' · '.join(nm(M[s]) for s in ('bmw-3-g20','bmw-5-g30','bmw-5-g60','benz-e-w213','benz-c-w206','benz-glc-x254'))+' 등의 타이어 규격과 공기압이 정리돼 있습니다.</p>'
body+=faq(F)+src([('https://www.continental-tires.com/kr/ko/products/car/continental-tire-technologies/runflat-tires/','콘티넨탈 코리아 — 런플랫 타이어(SSR)','펑크 뒤 시속 80km 이하로 80km, 빠른 전문가 점검 권고'),('https://www.bridgestone.com.au/learn/run-flat-tyres','브리지스톤 — Run flat tyres','약 80km/h, 약 80km'),('https://www.carsales.com.au/editorial/details/advice-how-far-can-i-drive-on-a-runflat-tyre-115438','carsales — 런플랫으로 얼마나 갈 수 있나','일반 80km, 벤츠 익스텐디드 모빌리티 50km (브리지스톤 호주 설명)'),('https://www.autoview.co.kr/ko-kr/articles/59453','오토뷰 — 런플랫 타이어 시험','가격·무게·소음·승차감 지적'),('https://www.manualslib.com/manual/604312/Bmw-5-Series.html?page=103','BMW 5시리즈 설명서','옆면 RSC 표시'),('https://www.blackcircles.com/tyres/run-flat-tyres/bmw','블랙서클스 — BMW 런플랫 안내','상표별 런플랫 표시'),('https://ownersmanual.hyundai.com/full_webhelp/QT/2026/ko_KR/topic_xh1_twq_t3c.html','현대자동차 취급설명서 — 타이어 응급 처치 키트','봉합 뒤 80km/h 이하, 200km 이내 교체')])
body+=rel([('tire-replacement-guide.html','타이어 교체 시기와 제조일자 보는 법'),('winter-tire-pressure.html','겨울철 타이어 공기압'),('car-accident-steps.html','교통사고가 났을 때 순서')])+FOOT.format('갈 수 있는 거리는 짐, 속도, 도로에 따라 줄어듭니다. 내 차 설명서의 숫자가 다르면 설명서를 따르세요.')
make('run-flat-tire','런플랫 타이어 펑크, 몇 km까지 갈까? | 카스펙북','런플랫은 바람이 빠져도 시속 80km 이하로 약 80km를 갑니다. 옆면 표시 읽는 법과 펑크 났을 때 순서를 정리했어요.','런플랫 타이어 펑크 났을 때, 몇 km까지 갈 수 있을까?','<strong>결론부터:</strong> 런플랫 타이어는 바람이 다 빠져도 <strong>시속 80km 이하로 약 80km</strong>까지 갈 수 있습니다. 멀리 가라는 뜻이 아니라, 위험한 갓길을 벗어나 가까운 타이어 가게까지 가라고 만든 여유입니다. 런플랫이 아닌 타이어라면 바로 세워야 합니다.',body,F)
# ---------- 2. 엔진오일 용량
G={'a':[],'b':[],'c':[],'d':[]}; ne=0; seen=set()
for c in DB:
    m=re.search(r'<caption>(?:(?!</caption>).)*엔진오일.*?</table>',P[c['s']],re.S)
    if not m: continue
    by={}
    for a,b in re.findall(r'<tr><th scope="row">(.*?)</th><td data-label="용량">(.*?)</td>',m[0],re.S):
        a,b=tx(a),tx(b); v=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',b)]
        if not v: continue
        x=max(v); k='a' if x<=4 else 'b' if x<=5 else 'c' if x<=8 else 'd'; by.setdefault(k,[]).append(f'{a} {b}'); ne+=1; seen.add(c['s'])
    for k,v in by.items(): G[k].append((c,v))
def ot(k,dom):
    r=[(nm(c),' / '.join(v)) for c,v in G[k] if (c['mk'] not in('벤츠','BMW'))==dom]
    return tb(r,('차종','엔진별 교환량'))
n1={k:sum(len(v) for _,v in G[k]) for k in G}
F=[('4L가 딱 떨어지는 차도 4L 통 하나면 되나요?','교환량이 4.0L라면 하나로 됩니다. 다만 다음 교환 때까지 오일이 줄면 채울 것이 없으니, 1L 통을 하나 더 두면 편합니다.'),
('많이 넣으면 더 좋은가요?','아닙니다. 게이지의 F선을 넘으면 거품이 생기거나 오일이 샐 수 있습니다. 표의 양보다 조금 적게 넣고 게이지를 보면서 맞추는 것이 안전합니다.'),
('정비소에서 넣은 양이 표와 달라요','필터를 안 갈았거나 헌 오일이 덜 빠지면 양이 줄어듭니다. 0.3L 안팎의 차이는 흔합니다. 차이가 크면 엔진 이름이 맞는지 먼저 확인하세요.')]
F[2]=(F[2][0],'필터를 안 갈았거나 헌 오일이 덜 빠지면 들어가는 양이 줄어듭니다. 마지막 기준은 표가 아니라 오일 게이지입니다. 차이가 크면 엔진 이름이 맞는지 먼저 확인하세요.')
body=f'<h2>한눈에 보는 통 개수</h2><p>차종 {len(seen)}개, 엔진 {ne}가지의 교환량을 통 개수로 나눴습니다. 양은 오일필터를 함께 갈 때 기준입니다.</p>'+tb([('4.0L 이하',f'{n1["a"]}가지','4L 통 1개'),('4.1~5.0L',f'{n1["b"]}가지','4L 통 1개 + 1L 통 1개'),('5.1~8.0L',f'{n1["c"]}가지','4L 통 2개'),('8.0L 초과',f'{n1["d"]}가지','4L 통 3개')],('교환량','해당 엔진','필요한 통'))
body+='<h2>4L 통 하나로 되는 차</h2>'+ot('a',True)
body+='<h2>4L에 1L를 더 사야 하는 차</h2><p>여기서 실수가 가장 많이 나옵니다. 4.3L 차에 4L만 넣으면 처음부터 0.3L가 부족한 채로 다니게 됩니다.</p>'+ot('b',True)
body+='<h2>4L 통 두 개가 필요한 차</h2><p>터보, 디젤, 6기통 엔진이 대부분입니다.</p>'+ot('c',True)
body+='<h2>4L 통 세 개가 필요한 차</h2>'+tb([(nm(c),' / '.join(v)) for c,v in G['d']],('차종','엔진별 교환량'))
body+='<h2>벤츠·BMW</h2><p>가솔린 2.0도 5L를 넘는 엔진이 많습니다. 숫자보다 먼저 제조사 승인 규격(벤츠 MB, BMW LL)이 통에 적혀 있는지 보세요.</p>'+tb([(nm(c),' / '.join(v)) for k in 'bc' for c,v in G[k] if c['mk'] in('벤츠','BMW')],('차종','엔진별 교환량'))
body+='<h2>오일을 사기 전에</h2>'+chk(['자동차등록증에서 배기량과 연료 확인하기','같은 차라도 터보인지 아닌지 확인하기','교환량과 점도(0W-20 등)를 함께 적어 가기','오일필터를 같이 갈지 정하기','시동을 끄고 몇 분 뒤 게이지로 마지막 확인하기'])
body+=faq(F)+'<h2>참고한 자료</h2><p>숫자는 카스펙북 차종 페이지의 엔진오일 표에서 그대로 가져왔습니다. 차종마다 본 자료와 다시 확인하지 못한 항목은 각 차종 페이지 맨 아래 “이 숫자는 어디서 보고 적었나요?”에 적어 두었습니다. 자료를 찾지 못해 ‘확인 필요’로 둔 엔진은 이 목록에서 뺐습니다.</p>'
body+=rel([('engine-oil-interval.html','엔진오일 교체 주기, 몇 km마다 갈까?'),('engine-oil-synthetic-mineral.html','엔진오일 합성유와 광유 차이'),('diesel-car-list.html','경유 넣는 차종 목록')])+FOOT.format('같은 차라도 연식에 따라 엔진이 바뀔 수 있으니, 내 차 설명서의 숫자가 다르면 설명서를 따르세요.')
top=max(G['d'],key=lambda x:1)
make('engine-oil-capacity-list','엔진오일 4L로 될까? 차종별 용량표 | 카스펙북',f'차종 {len(seen)}개의 엔진오일 교환량을 4L 통 개수로 나눴어요. 한 통으로 되는 차와 1L를 더 사야 하는 차를 확인하세요.','엔진오일 4L 한 통으로 될까? 차종별 교환량 한눈에',f'<strong>결론부터:</strong> 엔진 {ne}가지 가운데 4L 통 하나로 되는 것은 <strong>{n1["a"]}가지</strong>뿐입니다. 요즘 2.0 가솔린은 4.3L, 1.6 터보는 4.8L가 많아 1L가 더 필요하고, 디젤과 6기통은 두 통을 사야 합니다. 아래에서 내 차 엔진을 찾아보세요.',body,F)
# ---------- 3. 가득 넣으면 몇 km
R=[]
for c in DB:
    if c['y0']<2015: continue
    t=P[c['s']]; tk=re.match(r'(?:가솔린 |디젤 )?(\d+(?:\.\d+)?)L',spec(t,'연료탱크')); ef=re.match(r'(\d+(?:\.\d+)?)km/L(?: \(([^)]*)\))?',spec(t,'복합연비'))
    if not tk or not ef: continue
    en=spec(t,'엔진 형식'); note=(ef[2] or '')
    fu='하이브리드' if '하이브리드' in en+note else '경유' if '디젤' in en+note else '휘발유'
    a,b=float(tk[1]),float(ef[1]); R.append((a*b,c,a,b,fu,note))
R.sort(key=lambda x:-x[0]); pr={'휘발유':1811,'하이브리드':1811,'경유':1803}
g=lambda x:f'{x:g}'
js=lambda w,a,b:w+(a if (ord(w[-1])-0xAC00)%28 else b)
rows=[(nm(c),fu,f'{g(a)}L × {g(b)}km/L',f'<strong>약 {won(round(r,-1))}km</strong>',f'약 {won(round(a*pr[fu],-3))}원') for r,c,a,b,fu,_ in R]
hd=('차종','연료','탱크 × 공인연비','계산한 거리','가득 채우는 값')
hi,lo=R[0],R[-1]
F=[('계산한 거리만큼 정말 달릴 수 있나요?','거의 못 달립니다. 공인연비는 정해진 조건에서 잰 값이고, 탱크를 바닥까지 쓰면 연료펌프에 무리가 갑니다. 이 표는 차끼리 비교하는 용도로 보고, 실제로는 계기판 평균 연비로 다시 계산하세요.'),
('기름을 항상 가득 넣는 게 좋나요?','주유소에 자주 가기 번거롭다면 가득이 편합니다. 기름값이 내리는 중이라면 반만 넣고 다음에 싸게 넣는 방법도 있습니다. 주유기가 멈춘 뒤 억지로 더 넣지는 마세요.'),
('하이브리드는 왜 탱크가 작은데 멀리 가나요?','연비가 높아서입니다. 탱크를 줄여 무게와 공간을 아끼고도 같은 거리를 달릴 수 있습니다.')]
D3=sum(1 for x in R if x[0]>=700)
body='<h2>계산은 이렇게 했어요</h2><p>연료탱크 용량에 공인 복합연비를 곱했습니다. 예를 들어 '+f'{js(hi[1]["name"],"은","는")} {g(hi[2])}L × {g(hi[3])}km/L = 약 {won(round(hi[0],-1))}km입니다. 2012년에 연비 재는 법이 바뀌어 예전 차 숫자와 섞이면 불공평하므로, <strong>2015년 이후에 나온 {len(R)}개 차종</strong>만 넣었습니다. 가득 채우는 값은 2026년 12월 넷째 주 전국 평균(휘발유 1,811원, 경유 1,803원)으로 계산했습니다.</p>'
body+='<h2>멀리 가는 차부터 순서대로</h2>'+tb(rows,hd)
body+=f'<p class="note">엔진이 여러 가지인 차는 차종 페이지의 대표 엔진 하나로 계산했습니다. 이 가운데 700km를 넘는 차는 {D3}개입니다.</p>'
body+='<h2>내 차 숫자로 다시 계산하기</h2><ol><li>계기판에서 평균 연비를 봅니다. 예: 10.5km/L</li><li>차종 페이지에서 연료탱크 용량을 찾습니다. 예: 50L</li><li>탱크의 80%만 쓴다고 보고 곱합니다. 50 × 0.8 × 10.5 = <strong>420km</strong></li></ol><p>한 달 기름값까지 알고 싶으면 <a href="../tools/fuel-cost.html">유류비 계산기</a>에 출퇴근 거리를 넣어 보세요.</p>'
body+='<h2>장거리 떠나기 전에</h2>'+chk(['계기판의 주행 가능 거리와 목적지까지 거리 비교하기','겨울에는 평소보다 연비가 떨어진다고 보고 여유 두기','경고등이 켜지기 전, 4분의 1쯤 남았을 때 넣기','휴게소보다 싼 주유소가 있는지 출발 전에 찾아보기'])
body+=faq(F)+src([('https://www.opinet.co.kr/','오피넷 (한국석유공사)','휘발유·경유 전국 평균 가격'),('../cars/index.html','카스펙북 차종 목록','연료탱크와 공인 복합연비. 출처는 차종 페이지마다 적혀 있음')]).replace('<a href="../cars/index.html" rel="noopener" target="_blank">','<a href="../cars/index.html">')
body+=rel([('fuel-tax-and-saving.html','유류세 인하와 기름값 아끼는 습관'),('ev-winter-range.html','전기차 겨울 주행거리가 줄어드는 이유'),('diesel-car-list.html','경유 넣는 차종 목록')])+FOOT.format('계산값은 비교용이며 실제 주행거리를 보장하지 않습니다.')
make('full-tank-range','기름 가득 넣으면 몇 km 갈까? 차종별 비교 | 카스펙북',f'연료탱크 용량에 공인연비를 곱해 {len(R)}개 차종의 주행거리를 계산했어요. 가득 채우는 값도 함께 비교해 보세요.','기름 가득 넣으면 몇 km 갈까? 차종별 비교표',f'<strong>결론부터:</strong> 계산으로는 {js(hi[1]["name"],"이","가")} 약 {won(round(hi[0],-1))}km로 가장 멀고, {lo[1]["name"]}가 약 {won(round(lo[0],-1))}km로 가장 짧습니다. 탱크가 크다고 멀리 가는 것이 아니라 <strong>탱크와 연비를 곱한 값</strong>이 중요합니다. 실제로는 이보다 짧으니 아래 계산법으로 내 차 숫자를 구해 보세요.',body,F)
print(hi[1]['name'],hi[0],lo[1]['name'],lo[0],len(R))
# ---------- 등록
p='guides/index.html'; t=open(p,encoding='utf8').read()
li=lambda u,s:f'<li class="guide-item"><a href="{u}"><strong>{s}</strong></a></li>'
def after(a,new):
    global t
    i=t.index(f'<li class="guide-item"><a href="{a}">'); j=t.index('</li>',i)+5; t=t[:j]+new+t[j:]
if 'run-flat-tire' not in t:
    after('tire-replacement-guide.html',li('run-flat-tire.html','런플랫 타이어 펑크 났을 때'))
    after('engine-oil-interval.html',li('engine-oil-capacity-list.html','엔진오일 4L로 되는 차, 안 되는 차'))
    after('fuel-tax-and-saving.html',li('full-tank-range.html','기름 가득 넣으면 몇 km 갈까'))
    open(p,'w',encoding='utf8').write(t)
s=open('sitemap.xml',encoding='utf8').read(); r=open('rss.xml',encoding='utf8').read()
for k in ('full-tank-range','engine-oil-capacity-list','run-flat-tire'):
    u=f'https://carspecbook.com/guides/{k}.html'; x=open(f'guides/{k}.html',encoding='utf8').read()
    if u not in s: s=s.replace('</urlset>',f'<url><loc>{u}</loc><lastmod>{D}</lastmod></url>\n</urlset>')
    r=re.sub(r'<item>(?:(?!</item>).)*'+re.escape(u)+r'.*?</item>\n?','',r,flags=re.S)
    ti=re.search('<h1>(.*?)</h1>',x)[1]; de=re.search('name="description" content="(.*?)"',x)[1]
    r=r.replace('<item>',f'<item><title>{ti} | 카스펙북</title><link>{u}</link><guid>{u}</guid><description>{de}</description><pubDate>Tue, 29 Dec 2026 00:00:00 +0900</pubDate></item>\n<item>',1)
open('sitemap.xml','w',encoding='utf8').write(s); open('rss.xml','w',encoding='utf8').write(r)
def addrel(p,u,txt):
    t=open(p,encoding='utf8').read()
    if u in t: return
    i=t.index('<h2>다른 글도 읽어 보세요</h2>'); j=t.index('</ul>',i); t=t[:j]+f'<li><a href="{u}">{txt}</a></li>'+t[j:]; open(p,'w',encoding='utf8').write(t)
for a,b,c in (('tire-replacement-guide','run-flat-tire','런플랫 타이어 펑크 났을 때, 몇 km까지 갈 수 있을까?'),('winter-tire-pressure','run-flat-tire','런플랫 타이어 펑크 났을 때, 몇 km까지 갈 수 있을까?'),('engine-oil-interval','engine-oil-capacity-list','엔진오일 4L 한 통으로 될까? 차종별 교환량'),('engine-oil-synthetic-mineral','engine-oil-capacity-list','엔진오일 4L 한 통으로 될까? 차종별 교환량'),('fuel-tax-and-saving','full-tank-range','기름 가득 넣으면 몇 km 갈까? 차종별 비교표')):
    addrel(f'guides/{a}.html',b+'.html',c)
