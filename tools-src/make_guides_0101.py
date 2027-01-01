"""2027-01-01 새 글 3편 + 달력 파일. 세금은 car-db.js의 배기량으로 계산한다."""
import re,json,html,math,os
exec(open('tools-src/make_guides_1228.py',encoding='utf8').read().split('# ---------------- 1. 경유')[0].replace("D='2026-12-28'","D='2027-01-01'"))
nm=lambda c:f'<a href="../cars/{c["s"]}.html">{c["name"]}</a>'
LAW='https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=001649&chrClsCd=010202'
LAW2='https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=011178'
# ---------- 1. 차종별 자동차세 표
TR={'porter2','bongo3','rexton-sports','colorado','tasman'}
T=2027; order=[]; G={}; EV=[]; TK=[]; n=0
for c in DB:
    if c['s'] in TR: TK.append(c); continue
    ccs={}
    for e in c['e']:
        if e['f'] not in('ev','h2') and e.get('cc'): ccs[e['cc']]=ccs.get(e['cc'],0) or e.get('ax',0)
    if not ccs: EV.append(c); continue
    new=min(c['y1'],2026); old=max(c['y0'],1995)
    for cc,ax in sorted(ccs.items()):
        a,b=tax(cc,T-new+1),tax(cc,T-old+1); n+=1
        if c['mk'] not in G: G[c['mk']]=[]; order.append(c['mk'])
        f=lambda v,y:f'<strong>{won(v)}</strong> <small>({y}년 등록)</small>'
        G[c['mk']].append((nm(c),('약 ' if ax else '')+f'{cc:,}cc',f(a,new),f(b,old) if b!=a else '같음',won(round(a*.0457,-2))))
hd=('차종','배기량','가장 최근 등록한 차','가장 오래된 차','1월에 내면 줄어드는 돈')
F=[('같은 차종인데 내 고지서와 금액이 달라요','표는 그해 상반기(1~6월)에 등록한 자가용을 기준으로 계산했습니다. 하반기에 등록한 차는 상반기분 경감이 1년 늦어 조금 더 나옵니다. 장애인·국가유공자 감면을 받거나 연납했다면 금액이 줄어듭니다.'),
('하이브리드는 자동차세를 깎아 주나요?','아니요. 자동차세는 엔진 배기량으로 매깁니다. 1.6 하이브리드는 1.6 휘발유차와 같습니다. 대신 2.5 휘발유차보다는 훨씬 적게 냅니다.'),
('중고로 산 차는 새로 계산하나요?','아니요. 산 날이 아니라 그 차를 처음 등록한 날로 나이를 셉니다. 그래서 오래된 차를 중고로 사도 경감을 그대로 받습니다.')]
body='<h2>내 차 찾기</h2><p><label for="ct-q"><strong>차 이름을 넣으면 그 차만 보입니다.</strong></label><br><input id="ct-q" type="search" placeholder="예: 쏘렌토, 그랜저, 1,598" autocomplete="off" style="width:100%;max-width:420px;min-height:48px;font-size:1.05rem;padding:8px 14px;margin-top:8px;border:2px solid var(--line,#c9d5e2);border-radius:10px"></p><p id="ct-n" role="status" class="sub"></p>'
body+='<p>금액은 2027년 1년 치이고 지방교육세 30%를 더했습니다. 6월과 12월에 절반씩 나눠 냅니다. 배기량 앞에 ‘약’이 붙은 차는 대표 배기량으로 계산했으니 자동차등록증 숫자를 확인하세요.</p><div id="ct">'
for k in order: body+=f'<section><h2>{k}</h2>'+tb(G[k],hd)+'</section>'
body+='</div><script>(function(){var q=document.getElementById("ct-q"),n=document.getElementById("ct-n"),s=[].slice.call(document.querySelectorAll("#ct section"));q.addEventListener("input",function(){var v=q.value.replace(/[\\s,]/g,"").toLowerCase(),c=0;s.forEach(function(x){var k=0;[].forEach.call(x.querySelectorAll("tbody tr"),function(r){var h=v&&r.textContent.replace(/[\\s,]/g,"").toLowerCase().indexOf(v)<0;r.hidden=!!h;if(!h)k++});x.hidden=!k;c+=k});n.textContent=!v?"":c?c+"줄을 찾았어요":"표에 없는 차예요. 아래 계산기에 배기량을 넣어 보세요."})})();</script>'
body+='<h2>전기차와 수소차</h2><p>배기량이 없어서 차값이나 크기와 상관없이 <strong>1년 13만 원</strong>(자동차세 10만 원 + 교육세 3만 원)입니다. 오래돼도 줄지 않습니다.</p><p>해당 차종: '+' · '.join(nm(c) for c in EV)+'</p>'
body+='<h2>화물차와 11인승</h2>'+tb([('1톤 이하 화물차','28,500원',' · '.join(nm(c) for c in TK)),('11인승 이상 소형 승합차','65,000원','스타리아·스타렉스·카니발의 11인승 모델')],('종류','1년 세금','차종'))+'<p>같은 이름의 차라도 9인승은 승용차라 위 표의 배기량 세금을 내고, 11인승은 65,000원을 냅니다. 등록증의 ‘차종’ 칸에 승용인지 승합인지 적혀 있습니다.</p>'
body+='<h2>“자동차세 10배 인상”, 내 차도 오르나요?</h2><p><strong>내 이름으로 등록한 자가용은 오르지 않습니다.</strong> 2026년 12월 31일 공포된 지방세법 개정은 <strong>장기렌터카</strong>에 자가용과 같은 세율을 매기는 내용입니다. 2,000cc 렌터카는 1년 3만 8천 원을 내던 것이 자가용 수준이 되니 ‘10배’라는 말이 나왔습니다.</p>'
body+=tb([('내 명의 자가용','변화 없음'),('리스 차','변화 없음 (이미 자가용 세율)'),('장기렌터카','법은 2027년 7월 1일 시행. 세금은 대여 회사가 대기업·중견이면 2029년 7월, 중소기업이면 2031년 7월부터 단계적으로 바뀜'),('2027년 7월 전에 맺은 장기렌트 계약','처음 정한 계약 기간에는 지금 세율 유지. 연장한 기간은 제외')],('내 차는','자동차세'))
body+='<p>세금은 렌터카 회사가 내지만 대여료에 얹힐 수 있으니, 2029년 이후까지 이어지는 계약을 할 때는 “세금이 오르면 대여료도 오르는지”를 계약서에서 확인하세요.</p>'
body+='<h2>세금은 이렇게 계산해요</h2><ol><li>배기량에 단가를 곱합니다. 1,000cc 이하 80원, 1,600cc 이하 140원, 그보다 크면 200원입니다.</li><li>3년차부터 해마다 5%씩 뺍니다. 12년차에 50%가 되면 거기서 멈춥니다.</li><li>지방교육세 30%를 더합니다.</li></ol>'
body+=f'<p>예를 들어 1,598cc 새 차는 1,598 × 140 = 223,720원이고, 교육세를 더하면 {won(tax(1598,1))}입니다. 1,598cc와 1,999cc는 배기량이 400cc 차이지만 단가가 바뀌어 세금은 {won(tax(1999,1)-tax(1598,1))}이나 벌어집니다.</p>'
body+='<h2>1월에 할 일</h2>'+chk(['표에서 내 차의 1년 세금을 확인한다','1월 16일~2월 1일에 위택스(서울은 ETAX)에서 연납한다. 약 4.57%가 줄어든다','차를 팔 계획이 있어도 연납해도 된다. 남은 기간은 돌려받는다','등록증에서 최초등록일과 배기량을 확인해 둔다'])
body+='<div class="guide-links"><a class="btn-link" href="../tools/car-tax.html">내 차 세금 정확히 계산하기 →</a><a class="btn-link" href="car-tax-annual-payment.html">연납하는 법 보기 →</a></div>'
body+=faq(F)+src([('https://www.law.go.kr/법령/지방세법/제127조','국가법령정보센터 — 지방세법 제127조','배기량별 세율, 전기차·화물차·승합차 세액, 차령 경감'),(LAW,'국가법령정보센터 — 지방세법 개정문 (법률 제22177호, 2026.12.31)','장기렌터카 세율 변경, 2027.7.1 시행, 2029·2031년 적용'),('https://weekly.khan.co.kr/article/202612122314001','주간경향 — 자동차세 10배 인상? (2026.12.12)','자가용이 아니라 장기렌터카 이야기라는 확인'),('../cars/index.html','카스펙북 차종 목록','차종별 배기량')]).replace('<a href="../cars/index.html" rel="noopener" target="_blank">','<a href="../cars/index.html">')
body+=rel([('car-tax-annual-payment.html','자동차세 연납으로 아끼는 법'),('pickup-truck-tax.html','픽업트럭 자동차세는 왜 28,500원일까?'),('car-registration-certificate.html','자동차등록증 보는 법')])+FOOT.format('10원 단위에서 실제 고지서와 차이가 날 수 있으니, 정확한 금액은 위택스나 구청 세무부서에서 확인하세요.')
s1=tax(1598,1); g3=tax(3470,1)
make('car-tax-by-model','2027 차종별 자동차세 표, 내 차는 얼마? | 카스펙북',f'국산·수입 {len(DB)}개 차종의 2027년 자동차세를 등록 연도별로 계산했어요. 내 차 이름으로 바로 찾아보세요.','2027년 차종별 자동차세 표, 내 차는 1년에 얼마?',f'<strong>결론부터:</strong> 2027년 자가용 세율은 그대로입니다. 새 차 기준으로 1,598cc는 1년 <strong>{won(s1)}</strong>, 1,999cc는 <strong>{won(tax(1999,1))}</strong>, 전기차는 <strong>130,000원</strong>입니다. 인터넷에 도는 ‘자동차세 10배 인상’은 장기렌터카 이야기입니다.',body,F)
print('세금표',n,'줄',len(EV),'전기')
# ---------- 2. 긴급차 양보
F=[('구급차를 비켜 주다 신호위반 카메라에 찍히면 어떻게 하나요?','고지서가 오면 의견 제출 기간 안에 긴급차를 비켜 주다 생긴 일이라고 알리세요. 도로교통법 시행규칙에 부득이한 사유를 인정하는 조항이 있습니다. 블랙박스 영상이 있으면 설명하기 쉽습니다. 인정 여부는 경찰이 상황을 보고 정하니 영상을 바로 저장해 두세요.'),
('사이렌을 켜지 않은 구급차에도 비켜야 하나요?','법은 긴급한 용도로 쓰이고 있는 긴급자동차를 우선하게 합니다. 사이렌과 경광등이 그 표시입니다. 켜지 않았더라도 급히 지나가려는 것이 보이면 안전한 범위에서 길을 내주면 됩니다.'),
('반대편 차로에서 오는 구급차에도 멈춰야 하나요?','중앙분리대가 있으면 내 쪽 흐름을 그대로 유지하면 됩니다. 좁은 길이나 교차로에서는 내 앞으로 넘어올 수 있으니 속도를 줄이고 오른쪽으로 붙으세요. 이 부분은 카스펙북이 안전을 위해 권하는 내용입니다.')]
lane=lambda x,w:f'<rect x="{x}" y="0" width="{w}" height="150" fill="#5c6878"/>'
def box(x,y,c,t=''): return f'<rect x="{x}" y="{y}" width="20" height="34" rx="5" fill="{c}"/>'+(f'<text x="{x+10}" y="{y+22}" font-size="13" text-anchor="middle" fill="#fff" font-weight="700">{t}</text>' if t else '')
arr=lambda x,y,d:f'<path d="M{x} {y}l{d*16} -12m0 0l{-d*9} 0m{d*9} 0l{-d*2} 9" stroke="#ffd766" stroke-width="3" fill="none" stroke-linecap="round"/>'
svg='<figure style="margin:16px 0"><svg viewBox="0 0 330 190" role="img" aria-label="편도 1차로는 오른쪽 끝으로, 2차로는 2차로로, 3차로는 1차로와 3차로로 비켜서 긴급차 길을 만드는 그림" style="width:100%;max-width:560px;height:auto;display:block;margin:auto">'
svg+=lane(10,46)+box(32,20,'#5b9bd5')+box(22,104,'#e8574a','+')+lane(84,76)+'<path d="M122 4V146" stroke="#fff" stroke-width="2" stroke-dasharray="10 9"/>'+box(131,24,'#5b9bd5')+box(131,72,'#5b9bd5')+box(94,104,'#e8574a','+')+arr(106,70,1)
svg+=lane(188,112)+'<path d="M225 4V146M263 4V146" stroke="#fff" stroke-width="2" stroke-dasharray="10 9"/>'+box(196,24,'#5b9bd5')+box(272,24,'#5b9bd5')+box(196,72,'#5b9bd5')+box(272,72,'#5b9bd5')+box(234,104,'#e8574a','+')+arr(240,70,-1)+arr(248,70,1)
svg+=''.join(f'<text x="{x}" y="174" font-size="14" text-anchor="middle" fill="currentColor" font-weight="700">{t}</text>' for x,t in((33,'1차로'),(122,'2차로'),(244,'3차로')))+'</svg><figcaption class="sub" style="text-align:center">빨간 차가 구급차, 파란 차가 일반 차입니다.</figcaption></figure>'
body='<h2>언제부터, 얼마나 세지나요?</h2>'+tb([('지금 (2월 24일까지)','6만 원','없음'),('2월 25일부터','6만 원','<strong>10점</strong>')],('승용차 기준','범칙금','벌점'))
body+='<p>범칙금은 승합차 7만 원, 이륜차 4만 원입니다. 금액은 그대로이고 벌점이 새로 붙습니다. 경광등이나 사이렌을 급하지 않은 일에 켠 긴급차 운전자도 벌점 10점을 받습니다.</p>'
body+='<div class="note"><div class="note-body"><p>1월 1일부터라고 적은 글도 있습니다. 바뀐 시행규칙의 본문은 1월 1일에 시행되지만, 벌점표(별표 28)는 공포하고 6개월이 지난 날부터라고 따로 정해져 있어 <strong>2월 25일</strong>이 맞습니다.</p></div></div>'
body+='<h2>차로 수에 따라 비키는 방향</h2>'+svg+tb([('편도 1차로','오른쪽 끝으로 붙어 천천히 가거나 잠깐 멈춤'),('편도 2차로','모두 2차로로. 긴급차가 1차로로 지나감'),('편도 3차로 이상','1차로와 3차로로 나눠서. 긴급차가 2차로로 지나감'),('일방통행 길','오른쪽 끝에 멈춤. 오른쪽이 막히면 왼쪽도 가능')],('길','이렇게 비켜요'))
body+='<h2>교차로에서는 순서가 달라요</h2><ol><li><strong>아직 들어가기 전:</strong> 교차로에 들어가지 말고 오른쪽 가장자리에 멈춥니다.</li><li><strong>이미 들어갔다면:</strong> 교차로 안에 서지 말고 빠져나간 다음 오른쪽 가장자리에 멈춥니다.</li><li><strong>지나간 뒤:</strong> 바로 출발하지 마세요. 소방차는 여러 대가 이어서 올 수 있습니다.</li></ol>'
body+='<p>법에서도 둘을 나눠 적었습니다. 교차로와 그 근처에서는 ‘피해서 <strong>일시정지</strong>’, 그 밖의 곳에서는 ‘진로를 <strong>양보</strong>’입니다. 그래서 막힌 길에서 모두가 그 자리에 서 버리면 오히려 길이 막힙니다.</p>'
body+='<h2>당황했을 때 기억할 네 가지</h2><ol><li>거울로 어느 쪽에서 오는지 먼저 봅니다.</li><li>급브레이크 대신 속도를 천천히 줄입니다.</li><li>방향지시등을 켜고 비킬 쪽으로 천천히 움직입니다.</li><li>지나간 뒤 구급차 뒤를 바짝 따라가지 않습니다. 따라가다 사고가 나면 내 잘못이 됩니다.</li></ol>'
body+='<h2>막힌 도로에서 비킬 틈이 없다면</h2><p>앞차와 붙어 있으면 혼자서는 못 비킵니다. 평소에 앞차 뒷바퀴가 보일 만큼 간격을 두면 이런 때 핸들을 꺾을 자리가 생깁니다. 앞뒤 차가 조금씩 비스듬히 비키면 가운데에 길이 열립니다. 이때도 사람이 건너는 횡단보도 쪽으로는 차를 밀어 넣지 마세요.</p>'
body+='<h2>벌점 10점, 어느 정도인가요?</h2><p>벌점이 40점이 되면 면허가 정지됩니다. 속도위반 20km/h 초과(범칙금으로 낼 때 15점)와 합치면 25점입니다. 한 번으로 정지되지는 않지만, 다른 위반이 있는 사람에게는 부담이 됩니다. 마지막 위반 뒤 1년 동안 사고와 위반이 없으면 40점 미만의 벌점은 사라집니다.</p><p>소방차는 기준이 하나 더 있습니다. 불을 끄러 가거나 구조하러 가는 소방차를 일부러 막으면 소방기본법에 따라 <strong>200만 원 이하 과태료</strong>를 낼 수 있습니다.</p>'
body+='<h2>출발 전 체크리스트</h2>'+chk(['블랙박스가 켜져 있고 저장 공간이 남았는지 봤다','음악 소리를 사이렌이 들릴 만큼으로 줄였다','룸미러와 옆거울이 뒤를 잘 비추는지 맞췄다','집 앞 소방차 전용구역에 차를 세우지 않았다'])
body+='<div class="guide-links"><a class="btn-link" href="2027-driver-changes.html">2027년 달라지는 것 모두 보기 →</a><a class="btn-link" href="traffic-fine-vs-penalty.html">과태료와 범칙금 차이 →</a></div>'
body+=faq(F)+src([('https://www.law.go.kr/LSW/lsRvsDocInfoR.do?lsiSeq=289009','국가법령정보센터 — 도로교통법 시행규칙 개정문 (행정안전부령 제636호)','벌점표는 공포 6개월 뒤 시행'),('https://www.newspim.com/news/view/20261230000717','뉴스핌 — 2027 달라지는 것 (경찰청)','2월 25일, 벌점 10점, 범칙금 금액'),('https://www.gangnam.go.kr/board/article/7033/view.do?mid=ID01_0501','강남구 — 올바른 길 터주기','차로별·교차로별 방법'),('https://mediahub.seoul.go.kr/archives/1250016','서울시 — 소방차 길 터주기 방법 5가지','일방통행 예외, 소방기본법 200만 원 이하 과태료'),('https://dotkeypress.kr/drivertip/article/58422/','닷키프레스 — 2월 25일 벌점 (2027.1.1)','교차로와 일반 도로의 차이')])
body+=rel([('2027-driver-changes.html','2027년 운전자에게 달라지는 것'),('traffic-fine-vs-penalty.html','과태료와 범칙금 차이'),('car-accident-steps.html','교통사고 났을 때 무엇부터?')])+FOOT.format('실제 도로에서는 안전이 먼저입니다. 무리하게 비키다 사고가 나지 않게 천천히 움직이세요.')
make('emergency-vehicle-yield','구급차 양보 벌점 10점, 비키는 방법 | 카스펙북','2027년 2월 25일부터 구급차·소방차에 안 비키면 벌점 10점입니다. 차로별로 비키는 방향을 그림으로 봐요.','구급차 안 비키면 벌점 10점, 차로별로 이렇게 비키세요','<strong>결론부터:</strong> 2027년 <strong>2월 25일</strong>부터 구급차나 소방차에 길을 내주지 않으면 범칙금 6만 원에 <strong>벌점 10점</strong>이 붙습니다. 1차로 길은 오른쪽 끝으로, 2차로 길은 2차로로, 3차로 길은 양옆으로 나눠 비키면 됩니다.',body,F)
# ---------- 3. 전기차·하이브리드 세금
mw=lambda v:(f'{v:,.1f}'.rstrip('0').rstrip('.') if v%1 else f'{int(v):,}')+'만 원'
F=[('2026년에 계약했는데 1월에 차를 받으면요?','계약한 날은 상관없습니다. 개별소비세는 차가 공장에서 나온 날, 취득세는 차를 취득한 날로 정합니다. 12월에 공장에서 나온 차를 1월에 받았다면 개별소비세는 2026년 기준, 취득세는 2027년 기준이 될 수 있으니 영업 담당자에게 반출일을 물어보세요.'),
('하이브리드는 이제 혜택이 하나도 없나요?','차를 살 때 깎아 주던 세금은 모두 끝났습니다. 공영주차장 할인 같은 저공해차 혜택은 지역 조례에 따라 남아 있을 수 있으니 사는 곳의 시·군·구에서 확인하세요.'),
('중고 전기차도 취득세를 깎아 주나요?','조건에 맞으면 중고 전기차도 취득세 감면 대상으로 안내됩니다. 이미 감면을 받은 적이 있는 차인지와 상관없는지까지는 확인하지 못했으니 등록 전에 구청에 물어보세요.')]
F=F[:2]+[('전기차 보조금도 줄었나요?','2027년 차종별 보조금은 2027년 1월 1일 현재 아직 나오지 않았습니다. 지원 대수는 30만 대에서 43만 대로 늘었고, 100% 지원 가격 기준은 5,300만 원에서 5,000만 원으로 낮추겠다고 예고했습니다. 이달 나올 지침에서 정해집니다.')]
body='<h2>무엇이 얼마나 바뀌었나요?</h2>'+tb([('하이브리드','100만 1천 원','<strong>0원</strong>','100만 1천 원'),('전기차','569만 원','<strong>376만 원</strong>','193만 원'),('수소차','712만 원','<strong>569만 원</strong>','143만 원')],('새 차','2026년 최대 감면','2027년 최대 감면','줄어든 돈'))
body+='<p>개별소비세, 거기에 따라붙는 교육세와 부가가치세, 취득세 감면을 모두 더한 가장 큰 금액입니다. 누구나 이만큼 받던 것은 아니고, 한도를 꽉 채우던 비싼 차의 이야기입니다.</p>'
body+='<h2>감면 한도를 나눠 보면</h2>'+tb([('하이브리드 개별소비세','70만 원','없음','없음','없음'),('전기차 개별소비세','300만 원','200만 원','100만 원','없음'),('수소차 개별소비세','400만 원','300만 원','150만 원','없음'),('전기차 취득세','140만 원','90만 원','70만 원','70만 원'),('수소차 취득세','140만 원','140만 원','미정','미정')],('세금','2026년','2027년','2028년','2029년'))
body+='<p>개별소비세가 1만 원 줄면 교육세(30%)와 부가가치세(10%)가 함께 줄어 차값은 1만 4,300원 내려갑니다. 그래서 한도 200만 원은 실제로 286만 원의 차이가 됩니다.</p>'
rows=[]
for X in (2500,3500,4000,4500,5000,6000):
    ex=X*.05; d=(min(ex,300)-min(ex,200))*1.43
    bp=X+max(0,ex-200)*1.3
    at=min(bp*.07,140)-min(bp*.07,90); rows.append((mw(X),mw(round(d,1)) if d else '0원',mw(round(at,1)),f'<strong>약 {mw(round(d+at))}</strong>'))
body+='<h2>내가 살 전기차는 얼마를 더 낼까?</h2><p>모두가 193만 원을 더 내는 것은 아닙니다. 세금을 매기는 기준 금액이 4,000만 원 이하인 차는 개별소비세가 200만 원을 넘지 않아 <strong>취득세 50만 원만</strong> 늘어납니다.</p>'+tb(rows,('세금 매기는 기준 금액','개별소비세 쪽에서 더 내는 돈','취득세에서 더 내는 돈','합계'))
body+='<p class="note">카스펙북이 개별소비세율 5%, 취득세율 7%로 계산한 예시입니다. 기준 금액은 세금을 붙이기 전 금액이라 가격표의 판매가보다 작습니다. 정확한 금액은 견적서의 세금 칸을 보세요.</p>'
body+='<h2>하이브리드, 그래도 살 만할까?</h2><p>사라진 100만 원을 기름값으로 되찾는 데 걸리는 시간을 계산해 봤습니다. 같은 차의 휘발유 모델이 12km/L, 하이브리드가 18km/L라고 가정하고, 휘발유는 1,802원(2027년 1월 1일 전국 평균)으로 잡았습니다.</p>'
def pay(km): s=(km/12-km/18)*1802; return s,1001000/s
body+=tb([(f'{k:,}km',f'약 {round(pay(k)[0]/10000,1):g}만 원',(lambda m:f'약 {int(m//12)}년'+(f' {int(m%12)}개월' if m%12 else '') if m>=12 else f'약 {round(m)}개월')(round(pay(k)[1]*12))) for k in(10000,15000,20000,30000)],('1년 주행거리','1년에 아끼는 기름값','100만 원을 되찾는 시간'))
body+='<p>많이 타는 사람이라면 1년 안팎이면 메워집니다. 다만 하이브리드는 휘발유 모델보다 차값 자체가 더 비싸니, 그 차이까지 더해서 봐야 합니다. 연비는 <a href="../cars/index.html">차종 페이지</a>에서 내 차 숫자로 바꿔 보세요.</p>'
body+='<h2>기준이 되는 날짜가 달라요</h2>'+tb([('개별소비세','차가 공장이나 세관에서 나온 날(반출일)'),('취득세','차를 취득한 날. 새 차는 보통 차를 받은 날과 잔금을 낸 날을 봄'),('전기차 보조금','지자체 공고와 남은 대수, 출고·등록 순서')],('항목','기준'))
body+='<h2>계약 전 체크리스트</h2>'+chk(['견적서에 개별소비세 감면액이 2027년 기준으로 적혀 있는지 봤다','공장에서 나온 날(반출일)을 물어봤다','전기차라면 취득세 감면을 90만 원으로 계산했다','차종별 보조금 공고가 나왔는지 무공해차 통합누리집에서 확인했다','하이브리드라면 휘발유 모델과 차값 차이를 비교했다'])
body+='<div class="guide-links"><a class="btn-link" href="../tools/acquisition-tax.html">취등록세 계산하기 →</a><a class="btn-link" href="../tools/ev-subsidy.html">전기차 보조금 계산하기 →</a></div>'
body+=faq(F)+src([(LAW2,'국가법령정보센터 — 지방세특례제한법 개정문 (법률 제22178호, 2026.12.31)','전기차 취득세 2027년 90만 원, 2028~2029년 70만 원, 2027.1.1 시행'),('https://hankyung.com/article/2027010152821','한국경제 — 올해 전기차 사면 최대 193만원 더 내야 (2027.1.1)','최대 혜택 569만→376만 원, 1월 1일 시행'),('https://news.jkn.co.kr/post/1217781','재경일보 — 전기차 세제 혜택 줄고 보조금은 늘어난다 (2027.1.1)','하이브리드 감면 종료, 국세 429만→286만 원'),('https://www.senmoney.co.kr/news/100281','센머니 — 새해 친환경차 개소세 감면 축소 (2026.12)','조세특례제한법 12월 22일 공포, 반출일 기준'),('https://web.getcha.kr/articles/rent-2027-car-tax-changes','겟차 — 2027 자동차 세금 달라지는 것','개별소비세율 5%, 수소차 취득세 140만 원 2027년 말까지'),('https://view.asiae.co.kr/article/2027010109410406694','아시아경제 — 1월 1일 휘발유 평균 1,802원','기름값 계산에 쓴 가격')])
body+=rel([('2027-driver-changes.html','2027년 운전자에게 달라지는 것'),('light-car-benefits.html','경차 혜택과 유류세 환급'),('ev-winter-range.html','전기차 겨울 주행거리가 줄어드는 이유')])+FOOT.format('표의 최대 금액은 한도를 모두 채웠을 때입니다. 실제 금액은 판매처 견적서와 관할 구청에서 확인하세요.')
make('ev-hybrid-tax-2027','2027 전기차·하이브리드 세금 얼마나 늘었나 | 카스펙북','하이브리드 감면은 끝났고 전기차는 최대 193만 원 더 냅니다. 내가 살 차는 얼마인지 표로 계산했어요.','2027년 전기차·하이브리드 세금, 내가 살 차는 얼마나 더 낼까?','<strong>결론부터:</strong> 2027년 1월 1일부터 새 하이브리드는 세금 감면이 없어져 약 <strong>100만 원</strong>, 전기차는 최대 <strong>193만 원</strong>을 더 냅니다. 하지만 가격이 낮은 전기차는 <strong>취득세 50만 원</strong>만 늘어납니다.',body,F)
# ---------- 달력
ev=[('20270116','20270117','자동차세 연납 시작 (위택스)','1년 치를 한 번에 내면 약 4.57% 할인. 2월 1일까지'),('20270131','20270201','유류세 인하 끝나는 날(예정)','연장 여부는 1월 말 정부 발표 확인'),('20270201','20270202','자동차세 1월 연납 마지막 날','신고만 하지 말고 납부까지'),('20270225','20270226','구급차·소방차 양보 위반 벌점 10점 시작','승용차 범칙금 6만 원 + 벌점 10점'),('20270316','20270401','자동차세 3월 연납 기간','1월을 놓쳤다면. 약 3.8% 할인'),('20270414','20270415','고속도로 정차·주차 무인단속 시작','음주운전 방지장치 조건부 면허 대상도 확대'),('20270603','20270604','상습 위반 과태료 가중·음주운전 조장 처벌 시작','술 취한 사람에게 차를 내주면 처벌'),('20270616','20270701','자동차세 상반기분 내는 기간','연납했다면 안 내도 됨'),('20271216','20280101','자동차세 하반기분 내는 기간','연납했다면 안 내도 됨')]
def fold(l):
    o=[];b=''
    for ch in l:
        if len((b+ch).encode())>73: o.append(b); b=' '+ch
        else: b+=ch
    return '\r\n'.join(o+[b])
L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//carspecbook//2027//KO','CALSCALE:GREGORIAN','X-WR-CALNAME:2027 자동차 일정 (카스펙북)']
for i,(a,b,t,d) in enumerate(ev): L+=['BEGIN:VEVENT',f'UID:2027-{i+1}@carspecbook.com','DTSTAMP:20270101T000000Z',f'DTSTART;VALUE=DATE:{a}',f'DTEND;VALUE=DATE:{b}','SUMMARY:🚗 '+t,'DESCRIPTION:'+d.replace(',','\\,')+'\\nhttps://carspecbook.com/guides/2027-driver-changes.html','TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+t,'TRIGGER:PT9H','END:VALARM','END:VEVENT']
L.append('END:VCALENDAR'); open('data/car-calendar-2027.ics','w',encoding='utf8',newline='').write('\r\n'.join(fold(x) for x in L)+'\r\n')
# ---------- 사이트맵·RSS·관련 글
s=open('sitemap.xml',encoding='utf8').read(); r=open('rss.xml',encoding='utf8').read()
for k in ('ev-hybrid-tax-2027','emergency-vehicle-yield','car-tax-by-model'):
    u=f'https://carspecbook.com/guides/{k}.html'; x=open(f'guides/{k}.html',encoding='utf8').read()
    if u not in s: s=s.replace('</urlset>',f'<url><loc>{u}</loc><lastmod>{D}</lastmod></url>\n</urlset>')
    r=re.sub(r'<item>(?:(?!</item>).)*'+re.escape(u)+r'.*?</item>\n?','',r,flags=re.S)
    ti=re.search('<h1>(.*?)</h1>',x)[1]; de=re.search('name="description" content="(.*?)"',x)[1]
    r=r.replace('<item>',f'<item><title>{ti} | 카스펙북</title><link>{u}</link><guid>{u}</guid><description>{de}</description><pubDate>Fri, 01 Jan 2027 00:00:00 +0900</pubDate></item>\n<item>',1)
open('sitemap.xml','w',encoding='utf8').write(s); open('rss.xml','w',encoding='utf8').write(r)
def addrel(p,u,txt):
    t=open(p,encoding='utf8').read()
    if f'href="{u}"' in t[t.index('<h2>다른 글도 읽어 보세요</h2>'):]: return
    i=t.index('<h2>다른 글도 읽어 보세요</h2>'); j=t.index('</ul>',i); open(p,'w',encoding='utf8').write(t[:j]+f'<li><a href="{u}">{txt}</a></li>'+t[j:])
A='2027년 차종별 자동차세 표'; B='구급차 안 비키면 벌점 10점, 차로별로 비키는 법'; C='2027년 전기차·하이브리드 세금, 얼마나 더 낼까'
for p,u,x in (('car-tax-annual-payment','car-tax-by-model',A),('light-car-benefits','car-tax-by-model',A),('pickup-truck-tax','car-tax-by-model',A),('car-registration-certificate','car-tax-by-model',A),('traffic-fine-vs-penalty','emergency-vehicle-yield',B),('2027-driver-changes','emergency-vehicle-yield',B),('car-accident-steps','emergency-vehicle-yield',B),('2027-driver-changes','ev-hybrid-tax-2027',C),('2027-driver-changes','car-tax-by-model',A),('ev-winter-range','ev-hybrid-tax-2027',C),('fuel-tax-and-saving','ev-hybrid-tax-2027',C)): addrel(f'guides/{p}.html',u+'.html',x)
