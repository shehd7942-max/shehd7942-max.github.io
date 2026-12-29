"""2026-12-29 차종별 12V 배터리 규격. 회사별 자료를 대조한 표(B)에서 차종 페이지 칸, 새 글, 내 차 카드 자료를 만든다."""
import re,json,html
src0=open('tools-src/make_guides_1228.py',encoding='utf8').read().split('won=lambda')[0].replace("D='2026-12-28'","D='2026-12-29'")
exec(src0)
# 확인한 곳: D 델코 배터리 찾기, R 로케트배터리 대리점, A 아트라스BX 차종표(2023-10), S 쏠라이트 가이드(2021), X 엑스프로 차종표, C 코스트코의 델코 표
N={'D':'델코','R':'로케트','A':'아트라스BX','S':'쏠라이트','X':'엑스프로','C':'코스트코(델코)'}
U={'D':'https://www.delkor.com/ko-kr/%EB%B0%B0%ED%84%B0%EB%A6%AC-%EC%B0%BE%EA%B8%B0','R':'https://rocketbattery.kr/product/list.html?cate_no=67','A':'https://cdn.hankook-atlasbx.com/PRD/CUSTOMER/20231106/4a289a88-d8f4-4b25-996d-1fff65480ba0/%EC%A0%81%EC%9A%A9%EC%B0%A8%EC%A2%85%ED%91%9C_2310.pdf','S':'https://www.hdswjournal.com/Upload/c0d7b1ec-2ac2-41e1-9bc1-e7ac52eff0d7.pdf','X':'https://www.x-probattery.co.kr/M/vehicle/vehicle01.asp','C':'https://www.costco.co.kr/Automotive-batteries-Kia'}
I='통합형 12V (따로 교체하지 않음)'
# (엔진, 규격, 확인한 곳, 상태 o=둘 이상 일치 1=한 곳 x=갈림 m=설명서, 내 차 카드의 엔진 순번)
B={
'avante-ad':([('가솔린 · LPG 1.6','DIN 60~62Ah · L','DRA','o',[0,1,2,4]),('디젤 1.6','AGM 70Ah · L','DRX','o',[3])],'가솔린과 LPG는 회사마다 60Ah 또는 62Ah로 적지만 같은 자리에 쓰는 규격입니다.'),
'avante-cn7':([('가솔린 1.6','AGM 60Ah · L','DR','o',[0]),('LPG 1.6','DIN 60~62Ah · L','DR','o',[1]),('N Line 1.6 터보','DIN 74Ah · L','D','1',[2])],'같은 CN7이라도 가솔린만 AGM입니다. LPG 차에 달린 60Ah와 이름이 비슷하니 AGM 글자가 있는지부터 보세요. 하이브리드와 N은 확인하지 못했습니다.'),
'sonata-dn8':([('가솔린 2.0 · 1.6 터보','AGM 70Ah · L','DRA','o',[0,2]),('2.5 터보 N Line','AGM 70Ah · L','D','1',[3]),('LPG 2.0','DIN 72~78Ah · L','DRA','o',[1]),('하이브리드',I,'M','m',[4])],'LPG는 델코 74Ah, 로케트 78Ah, 아트라스BX 72Ah로 숫자가 조금씩 다릅니다. 지금 달린 것과 길이가 같은지 보고 고르세요.'),
'grandeur-ig':([('더 뉴 그랜저 2.5','AGM 70Ah · L','DR','o',[0]),('2.4 · 3.0 · 3.3 · 디젤 2.2','AGM 80Ah · L','DRA','o',[1,3,4]),('LPG 3.0','DIN 90Ah · L','DR','o',[2]),('하이브리드 2.4','72~74Ah, 단자 방향이 자료마다 다름','DRA','x',[5])],'하이브리드는 델코가 R, 아트라스BX가 L로 적습니다. 방향이 반대인 배터리는 케이블이 닿지 않으니 라벨을 꼭 확인하세요.'),
'grandeur-gn7':([('가솔린 2.5','AGM 70Ah · L','DA','o',[0]),('가솔린 3.5','AGM 80Ah · L','DA','o',[1]),('LPG 3.5','DIN 74Ah 또는 80Ah · L','DA','x',[])],'아트라스BX 표는 GN7에 70·80Ah 두 가지를 함께 적어 두었고, 델코 조회에서 2.5와 3.5로 나뉩니다. 하이브리드는 확인하지 못했습니다.'),
'tucson-tl':([('가솔린 1.6 터보','DIN 74~78Ah · L (스탑앤고는 AGM 70Ah)','DR','o',[0]),('디젤 2.0 · 1.7','AGM 80Ah · L','DA','o',[1,2]),('디젤 2.0 사륜','AGM 80Ah 또는 일반 90Ah','DA','x',[])],'신호 대기 때 시동이 꺼지는 스탑앤고가 있는지에 따라 배터리가 달라지는 차입니다. 보닛 안 라벨에 AGM이 있으면 AGM으로 바꾸세요.'),
'tucson-nx4':([('가솔린 1.6 터보','AGM 70Ah · L','DA','o',[0]),('디젤 2.0','AGM 80Ah · L','DA','o',[2]),('하이브리드',I,'M','m',[1])],'부품 검색에서 하이브리드에 AGM 70Ah가 나오기도 하지만, 설명서에는 고전압 배터리와 한 몸이라고 적혀 있습니다. 하이브리드는 주문 전에 서비스센터에 물어보세요.'),
'santafe-dm':([('더 프라임 디젤 2.0 · 2.2 (2015년 6월~)','AGM 95Ah · L','DRSA','o',[0,1])],'스탑앤고가 없는 초기형은 아트라스BX 표에 일반 90Ah(L)로 나옵니다. 가솔린은 확인하지 못했습니다.'),
'santafe-tm':([('더 뉴 싼타페 2.5 터보','AGM 70Ah · L','DR','o',[2]),('더 뉴 싼타페 디젤 2.2','AGM 80Ah · L','DR','o',[]),('2020년 6월 이전 디젤','AGM 95Ah · L','RS','o',[]),('2020년 6월 이전 가솔린 2.0 터보','AGM 80Ah · L','R','1',[1])],'디젤은 2020년 부분변경 앞뒤로 95Ah에서 80Ah로 바뀝니다. 길이가 약 4cm 다르니 등록증에서 연식을 먼저 보세요.'),
'santafe-mx5':([('가솔린 2.5 터보','AGM 70Ah · L','DA','o',[0]),('하이브리드','트렁크 바닥 아래, 일반 교체 규격 없음','M','m',[1])],'하이브리드를 델코에서 조회하면 AGM 60Ah가 나오지만 설명서 내용과 다릅니다. 하이브리드는 서비스센터에서 확인하고 맡기는 것이 안전합니다.'),
'palisade-lx2':([('가솔린 3.8 · 디젤 2.2','AGM 80Ah · L','DRAS','o',[0,1])],'네 회사 자료가 모두 같은 값이고, 이륜과 사륜도 차이가 없습니다.'),
'palisade-lx3':([('가솔린 2.5 터보','AGM 80Ah · L','D','1',[0])],'나온 지 얼마 안 된 차라 델코 자료 한 곳에서만 확인했습니다. 하이브리드도 같은 값으로 나오지만 설명서로 확인하지 못해 적지 않았습니다.'),
'casper-ax1':([('가솔린 1.0 · 1.0 터보','DIN 44~50Ah · L','DA','o',[0,1])],'델코는 50Ah, 아트라스BX는 44Ah를 권합니다. 터보인지 아닌지는 배터리에 영향을 주지 않습니다.'),
'staria-us4':([('디젤 2.2','AGM 80Ah · R','DA','o',[0]),('LPG 3.5','DIN 90Ah 또는 일반 80Ah · R','DA','x',[2])],'국산차 가운데 드물게 R 방향입니다. 흔한 AGM 80Ah L을 사면 케이블이 맞지 않습니다. 하이브리드는 확인하지 못했습니다.'),
'porter2':([('디젤 2.5','일반 90Ah · R','DRAX','o',[0]),('LPG 2.5 터보 (2024년식)','일반 90Ah · R','D','1',[1])],'네 회사가 똑같이 90R로 적습니다. 봉고3는 100L이라 용량도 방향도 다르니, 같은 1톤 트럭이라고 바꿔 달면 안 됩니다.'),
'k3-bd':([('가솔린 1.6','DIN 62Ah 또는 74Ah · L','RAD','x',[0])],'로케트와 아트라스BX는 62Ah, 델코는 74Ah로 갈립니다. 두 규격은 길이가 다르니 지금 달린 배터리 숫자를 그대로 따르세요. GT는 확인하지 못했습니다.'),
'k5-dl3':([('가솔린 2.0 · 1.6 터보','AGM 70Ah · L','DR','o',[0,2]),('LPG 2.0','DIN 72~90Ah · L, 자료마다 다름','DRA','x',[1]),('하이브리드',I,'M','m',[3])],'LPG는 델코 90Ah, 로케트 78Ah, 아트라스BX 72Ah로 차이가 큽니다. 아트라스BX는 가솔린도 80Ah로 적어 두었으니 라벨을 기준으로 삼으세요.'),
'k8-gl3':([('가솔린 2.5','AGM 70Ah · L','DRA','o',[0]),('가솔린 3.5','AGM 80Ah · L','DRA','o',[1]),('LPG 3.5','DIN 90Ah · L','DR','o',[]),('하이브리드',I,'M','m',[2])],'엔진이 세 가지면 배터리도 세 가지입니다. 2.5용 70Ah를 3.5에 달면 순정보다 10Ah 작아집니다.'),
'sorento-um':([('디젤 2.0 · 2.2, 가솔린 2.0 터보','AGM 95Ah · L','DRAS','o',[0,1])],'승용 SUV 가운데 큰 편에 드는 95Ah입니다. 후속인 MQ4는 70~80Ah라 서로 바꿔 쓰지 않습니다.'),
'sorento-mq4':([('가솔린 2.5 터보','AGM 70Ah · L','DRA','o',[1]),('디젤 2.2','AGM 80Ah · L','DRA','o',[0]),('하이브리드',I,'M','m',[2])],'2026년식 디젤은 델코 조회에서 AGM 70Ah로 나와 2021년식(80Ah)과 다릅니다. 부분변경 뒤 디젤이라면 라벨을 먼저 보세요.'),
'carnival-yp':([('디젤 2.2','일반 90Ah · L','DRAC','o',[0]),('가솔린 3.3','일반 80Ah · L','DRA','o',[1]),('스탑앤고 장착차','AGM 95Ah · L','ACS','o',[])],'2019년식부터는 AGM 95Ah가 달린 차가 있습니다. 라벨에 AGM이 있으면 일반 90Ah로 낮추지 마세요.'),
'carnival-ka4':([('디젤 2.2 · 가솔린 3.5','AGM 80Ah · L','DR','o',[0,1]),('하이브리드',I,'M','m',[2])],'디젤과 가솔린이 같은 배터리를 씁니다. 하이브리드는 부품 검색에 AGM 60Ah가 나와도 설명서에는 통합형으로 적혀 있습니다.'),
'sportage-nq5':([('가솔린 1.6 터보','AGM 70Ah · L','DRA','o',[0]),('디젤 2.0','AGM 80Ah · L','DRA','o',[3]),('LPG 2.0','AGM 80Ah · L','D','1',[2]),('하이브리드','45Ah AGM (아래 관리 팁 참고)','M','m',[1])],'같은 뼈대를 쓰는 투싼 NX4도 가솔린 70Ah, 디젤 80Ah로 똑같이 나뉩니다. 하이브리드만 따로 확인하세요.'),
'seltos-sp2':([('가솔린 1.6 터보','AGM 60Ah 또는 70Ah · L','RAD','x',[0]),('디젤 1.6','AGM 70Ah 또는 80Ah · L','RAD','x',[]),('가솔린 2.0','AGM 70Ah · L','D','1',[1])],'로케트와 아트라스BX는 한 단계 작게, 델코는 한 단계 크게 적습니다. 배터리 받침에 들어가는 길이가 정해져 있으니 지금 달린 규격을 따르세요.'),
'morning-ja':([('가솔린 1.0','일반 40Ah · L (40AL)','DR','o',[0,3])],'아트라스BX 표는 DIN 44Ah로 적혀 있습니다. 두 배터리는 단자 모양이 달라, 튀어나온 단자인지 들어간 단자인지 보고 고르면 됩니다. 터보는 확인하지 못했습니다.'),
'ray-tam':([('가솔린 1.0','50Ah 또는 60Ah · L, 자료마다 다름','DRA','x',[0])],'순정은 45Ah(BCI 규격)이고 위 숫자는 배터리 회사가 권하는 교체용입니다. 받침에 들어가는지 길이를 재 보고 사세요.'),
'bongo3':([('디젤 · LPG 2.5','일반 100Ah · L','DRAX','o',[0,1])],'네 회사가 모두 100L로 적습니다. 포터2(90R)와 단자 방향이 반대입니다.'),
'niro-de':([('하이브리드 1.6','DIN 50Ah · L','RC','o',[0])],'아트라스BX 표는 44Ah(L)로 적혀 있습니다. 후속인 SG2부터는 리튬 방식이라 이 배터리를 쓰지 않습니다.'),
'g80-rg3':([('2.5 터보 · 3.5 터보 · 디젤 2.2','AGM 95Ah · R','DRS','o',[0,1,2])],'앞 세대 G80과 단자 방향이 다를 수 있습니다. 중고 배터리나 온라인 주문이라면 끝 글자가 R인지 확인하세요.'),
'gv70':([('2.5 터보 · 3.5 터보 · 디젤 2.2','AGM 80Ah · R','DRA','o',[0,1,2])],'엔진 세 가지가 모두 같습니다. 싼타페나 쏘렌토에 쓰는 AGM 80Ah는 L이라 이 차에 맞지 않습니다.'),
}
lk=lambda k:f'<a href="{U[k]}" rel="noopener" target="_blank">{N[k]}</a>'
who=lambda s:'취급설명서' if s=='M' else ' · '.join(N[k] for k in s)
ST={'o':'','1':'<br><small>한 곳에서만 확인</small>','x':'<br><small>자료가 갈림, 라벨 확인</small>','m':''}
ico='<svg aria-hidden="true" class="ico" fill="none" focusable="false" height="20" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.9" viewbox="0 0 24 24" width="20"><rect height="11" rx="2" width="19" x="2.5" y="7.5"></rect><path d="M6.5 7.5v-2.500h3v2.500M14.500 7.500v-2.500h3v2.500M6.500 13h3.500M14 13h3.500M15.750 11.250v3.500"></path></svg>'
card=json.load(open('data/my-card.json',encoding='utf8'))
for s,(rows,note) in B.items():
    p=f'cars/{s}.html'; t=open(p,encoding='utf8').read(); name=M[s]['name']
    t=re.sub(r'\n<!-- 배터리 -->.*?<!-- /배터리 -->','',t,flags=re.S); t=re.sub(r'<li><a href="#battery">.*?</li>\n','',t,flags=re.S)
    ks=[k for k in 'DRASXC' if any(k in r[2] for r in rows)]
    b='\n<!-- 배터리 -->\n<h3 class="sub-head" id="battery">'+ico+f'{name} 배터리 규격</h3>\n<div class="table-wrap"><table class="spec"><thead><tr><th scope="col">엔진</th><th scope="col">규격 · 단자</th><th scope="col">확인한 곳</th></tr></thead><tbody>'
    b+=''.join(f'<tr><th scope="row">{e}</th><td data-label="규격 · 단자"><strong>{v}</strong>{ST[c]}</td><td data-label="확인한 곳">{who(w)}</td></tr>' for e,v,w,c,_ in rows)
    b+=f'</tbody></table></div>\n<p class="sec-sub">{note}</p>\n<p class="sec-sub">자료: {" · ".join(lk(k) for k in ks)} (2026-12-29 확인). <a href="../guides/car-battery-size.html">배터리 글자 읽는 법</a></p>\n<!-- /배터리 -->'
    i=t.index('id="cycle"',t.index('<section aria-labelledby="cycle-title"')); j=t.index('</section>',i); k=t.rindex('</div>',i,j)+6
    t=t[:j].rstrip()+b+'\n'+t[j:]
    m=re.search(r'<li><a href="#cycle">.*?</li>\n',t,re.S); t=t[:m.end()]+f'<li><a href="#battery">{ico}<span>배터리</span></a></li>\n'+t[m.end():]
    open(p,'w',encoding='utf8').write(t)
    b2=['']*len(card[s]['oil'])
    for e,v,w,c,ix in rows:
        for q in ix: b2[q]=[v,{'o':'배터리 회사 자료 두 곳 이상 확인','1':'한 곳에서만 확인. 라벨도 보세요','x':'자료가 갈립니다. 지금 달린 라벨을 보세요','m':'취급설명서 기준. 서비스센터에 문의하세요'}[c]]
    card[s]['b']=b2
json.dump(card,open('data/my-card.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
# ---------- 새 글
nm=lambda s:f'<a href="../cars/{s}.html#battery">{M[s]["name"]}</a>'
ok=[(nm(s),e,v) for s,(r,_) in B.items() for e,v,w,c,_i in r if c=='o']; df=[(nm(s),e,v) for s,(r,_) in B.items() for e,v,w,c,_i in r if c=='x']; one=[(nm(s),e,v) for s,(r,_) in B.items() for e,v,w,c,_i in r if c=='1']; hy=[nm(s) for s,(r,_) in B.items() if any(v==I for _,v,_,_,_ in r)]
grp=lambda f:[x for x in ok if f(x[2])]
F=[('AGM 자리에 값싼 일반 배터리를 달아도 되나요?','신호 대기 때 시동이 꺼지는 차라면 안 됩니다. 한국배터리 제품 자료에도 일반(AMF) 배터리는 이 기능이 있는 차를 지원하지 않는다고 적혀 있습니다.'),
('용량이 더 큰 배터리를 달면 좋은가요?','받침에 들어가지 않으면 고정이 안 됩니다. AGM은 70Ah와 80Ah의 길이가 약 37mm 차이 납니다. 순정과 같은 크기로 고르는 것이 가장 쉽습니다.'),
('L과 R을 잘못 사면 어떻게 되나요?','더하기와 빼기 자리가 반대라 케이블이 닿지 않습니다. 억지로 반대로 이으면 전장품이 고장 날 수 있으니 반드시 교환하세요.')]
H=['차종','엔진','규격 · 단자']
body='<h2>교체 전에 라벨에서 볼 글자 세 가지</h2><p>표를 보기 전에 보닛을 열어 지금 달린 배터리 윗면을 사진으로 찍어 두세요. 아래 세 가지만 읽을 수 있으면 됩니다.</p>'+tb([('종류','AGM인지 아닌지','AGM이면 AGM으로만 교체'),('용량','60, 70, 80 같은 숫자(Ah)','클수록 길이도 김'),('단자 방향','맨 끝 글자 L 또는 R','반대 방향은 케이블이 안 맞음')],('글자','어떻게 적혀 있나','왜 중요한가'))
body+='<p>L과 R은 배터리를 어느 쪽에서 보느냐에 따라 좌우가 뒤집혀 헷갈립니다. 델코는 L을 (−,+), R을 (+,−)로 적습니다. 눈으로 방향을 따지지 말고 <strong>라벨에 적힌 글자</strong>를 그대로 따르세요.</p>'
body+='<h2>AGM이 달리는 차</h2><p>배터리 회사 자료 두 곳 이상에서 같은 값이 나온 것만 모았습니다.</p>'+tb(grp(lambda v:v.startswith('AGM')),H)
body+='<h2>DIN·일반 배터리가 달리는 차</h2><p>DIN은 단자가 배터리 윗면보다 안쪽으로 들어간 모양입니다. 포터2처럼 단자가 위로 튀어나온 것은 ‘일반’으로 적었습니다.</p>'+tb(grp(lambda v:not v.startswith('AGM')),H)
body+='<h2>회사마다 말이 다른 차</h2><p>아래 차는 배터리 회사 자료가 서로 맞지 않습니다. 한 곳만 보고 주문하면 반품하기 쉬운 차들이니, 지금 달린 배터리 라벨을 기준으로 고르세요.</p>'+tb(df,H)
body+='<h2>한 곳에서만 확인한 차</h2>'+tb(one,H)
body+='<h2>하이브리드는 검색 결과를 그대로 믿지 마세요</h2><p>이번에 자료를 맞춰 보면서 가장 조심해야겠다고 본 부분입니다. '+' · '.join(hy)+'의 하이브리드 가운데 일부는 배터리 회사 조회에서 AGM 같은 교체용 제품이 나옵니다. 그런데 자동차 취급설명서에는 12V 배터리가 고전압 배터리와 <strong>한 몸이라 일반 배터리처럼 갈지 않는다</strong>고 적혀 있습니다. 이런 차는 배터리를 먼저 사지 말고 제조사 서비스센터에 문의하세요.</p>'
W=[('60Ah',241),('70Ah',277),('80Ah',314),('95Ah',352)]
body+='<h2>AGM 용량별 길이</h2><p>높이와 폭은 같고 길이만 다릅니다. 용량을 바꾸면 받침에 들어가지 않는 이유입니다. 아래는 델코 제품 기준입니다.</p>'+tb([('AGM 60Ah','241mm','640A'),('AGM 70Ah','277mm','760A'),('AGM 80Ah','314mm','800A'),('AGM 95Ah','352mm','900A')],('용량','길이','저온 시동 전류(CCA)'))
body+='<svg viewBox="0 0 400 176" role="img" aria-label="AGM 배터리 60Ah 241mm, 70Ah 277mm, 80Ah 314mm, 95Ah 352mm 길이 비교 그림" style="max-width:460px;width:100%;height:auto;display:block;margin:16px auto">'+''.join(f'<rect x="6" y="{8+n*42}" width="{w}" height="32" rx="5" fill="none" stroke="currentColor" stroke-width="2.500"/><text x="18" y="{30+n*42}" font-size="15" fill="currentColor">{a} · {w}mm</text>' for n,(a,w) in enumerate(W))+'</svg>'
body+='<h2>주문하기 전에</h2>'+chk(['지금 달린 배터리 윗면을 사진으로 찍기','AGM 글자가 있는지 보기','용량 숫자와 끝 글자 L·R 적기','등록증에서 연식과 연료 확인하기','제조 날짜가 최근인 제품인지 묻기','다 쓴 배터리 반납 조건 확인하기'])
body+='<h2>직접 갈아도 될까</h2><p>요즘 차는 배터리 상태를 재는 센서가 붙어 있고, 배터리를 떼면 창문이나 시계를 다시 맞춰야 하는 경우가 많습니다. G80과 GV70처럼 배터리가 트렁크 아래에 있는 차도 있습니다. 처음이라면 출장 교체를 부르고, 규격만 내가 확인해서 말해 주는 방법이 편합니다. 교체 뒤에 할 일은 <a href="winter-battery.html">겨울 배터리 글</a>에 적어 두었습니다.</p>'
body+=faq(F)+src([(U['D'],'델코 배터리 찾기','연식·차종·엔진별 추천 규격(2026-12-29 조회), AGM 크기와 CCA'),(U['A'],'한국아트라스비엑스 적용 차종표','국산차 차종별 규격(2023년 10월판)'),(U['R'],'로케트배터리 온라인 공식대리점','차종별 규격. 이 대리점은 검색 결과에 3.5~5% 오차가 있을 수 있다고 안내합니다'),(U['S'],'쏠라이트 배터리 제품 가이드','AGM 규격별 대표 차종(2021년)'),(U['X'],'엑스프로 배터리 제원·적용 차종','포터2·봉고3·아반떼 등(최근 신차는 표에 없음)'),('https://cdn.hankook-atlasbx.com/PRD/CUSTOMER/20250212/5df32b28-5212-41a3-9e55-24b3606202e6/HK_AMF_Technology_kor_W_F.pdf','한국배터리 AMF 제품 자료','공회전 정지 차 미지원 안내(2025년 2월)')])
body+=rel([('winter-battery.html','겨울철 배터리 방전, 점검과 시동 거는 법'),('engine-oil-capacity-list.html','엔진오일 4L 한 통으로 될까? 차종별 교환량'),('../tools/my-car-card.html','내 차 소모품 카드 만들기')])+FOOT.format('같은 차라도 연식과 옵션에 따라 다를 수 있습니다. 표와 라벨이 다르면 라벨을 따르세요.')
make('car-battery-size','차종별 배터리 규격표, AGM·DIN 한눈에 | 카스펙북',f'아반떼부터 GV70까지 {len(B)}개 차종의 배터리 규격과 단자 방향을 배터리 회사 자료로 맞춰 봤어요.','차종별 자동차 배터리 규격표: AGM·DIN, L·R 한눈에',f'<strong>결론부터:</strong> 배터리는 <strong>종류(AGM인지), 용량, 단자 방향</strong> 세 가지가 맞아야 합니다. 인기 차종 {len(B)}개를 델코, 로케트, 아트라스BX, 쏠라이트, 엑스프로 자료로 서로 맞춰 봤습니다. 같은 값이 나온 차와 회사마다 다른 차를 나눠 적었으니, 내 차가 ‘다른 차’에 있으면 라벨을 꼭 확인하세요.',body,F)
print(len(B),len(ok),len(df),len(one),len(hy))
p='guides/index.html'; t=open(p,encoding='utf8').read()
if 'car-battery-size' not in t:
    i=t.index('<li class="guide-item"><a href="winter-battery.html">'); t=t[:i]+'<li class="guide-item"><a href="car-battery-size.html"><strong>차종별 배터리 규격표</strong></a></li>'+t[i:]; open(p,'w',encoding='utf8').write(t)
u='https://carspecbook.com/guides/car-battery-size.html'; s=open('sitemap.xml',encoding='utf8').read(); r=open('rss.xml',encoding='utf8').read(); x=open('guides/car-battery-size.html',encoding='utf8').read()
if u not in s: s=s.replace('</urlset>',f'<url><loc>{u}</loc><lastmod>{D}</lastmod></url>\n</urlset>')
for c in B: s=re.sub(r'(<loc>https://carspecbook\.com/cars/'+c+r'\.html</loc>\s*<lastmod>)[^<]*',r'\g<1>'+D,s)
r=re.sub(r'<item>(?:(?!</item>).)*'+re.escape(u)+r'.*?</item>\n?','',r,flags=re.S); de=re.search('name="description" content="(.*?)"',x)[1]; ti=re.search('<h1>(.*?)</h1>',x)[1]
r=r.replace('<item>',f'<item><title>{ti} | 카스펙북</title><link>{u}</link><guid>{u}</guid><description>{de}</description><pubDate>Tue, 29 Dec 2026 00:00:00 +0900</pubDate></item>\n<item>',1)
open('sitemap.xml','w',encoding='utf8').write(s); open('rss.xml','w',encoding='utf8').write(r)
p='guides/winter-battery.html'; t=open(p,encoding='utf8').read()
if 'car-battery-size' not in t:
    a='내 차 규격으로'; i=t.index('용량과 규격을 확인하세요.'); t=t[:i]+'<a href="car-battery-size.html">차종별 배터리 규격표</a>에서 '+t[i:]; open(p,'w',encoding='utf8').write(t)
