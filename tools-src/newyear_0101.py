"""2027-01-01 해가 바뀌어 낡은 문구 고치기 (한 번만 실행)"""
import re
D='2027-01-01'
def ed(p,reps,date=True):
    t=open(p,encoding='utf8').read()
    for a,b in reps:
        assert t.count(a)>=1,(p,a[:60]); t=t.replace(a,b)
    if date:
        t,n=re.subn(r'(작성·최종 확인) (20\d\d-\d\d-\d\d)',lambda m:f'작성 {m[2]} · 최종 확인 {D}',t)
        if not n: t,n=re.subn(r'최종 확인 20\d\d-\d\d-\d\d','최종 확인 '+D,t,count=1)
        assert n,p
        t=re.sub(r'("dateModified": ")[^"]*',r'\g<1>'+D,t)
    open(p,'w',encoding='utf8').write(t)
def sect(t,start,end,new):
    i=t.index(start); j=t.index(end,i); return t[:i]+new+t[j:]
# 2027 글
p='guides/2027-driver-changes.html'; t=open(p,encoding='utf8').read()
t=sect(t,'<p class="checked-line">','<h2>1. ',f'<p class="checked-line">작성 2026-12-22 · 최종 확인 {D} · 카스펙북</p><p class="guide-lead"><strong>결론부터:</strong> 2027년 1월 1일부터 새 하이브리드는 세금 감면이 없어졌고, 전기차 감면도 줄었습니다. <strong>2월 25일</strong>부터는 구급차에 안 비키면 벌점 10점, <strong>6월 3일</strong>부터는 술 취한 사람에게 차를 내주면 처벌받습니다. 이미 시행된 것, 날짜가 정해진 것, 아직 정해지지 않은 것을 나눠 적었습니다.</p><h2>한눈에 보기</h2><table class="out-table"><tr><th scope="row">1월 1일 (시행 중)</th><td>하이브리드 개별소비세 감면 끝, 전기차 개별소비세 감면 300만→200만 원, 전기차 취득세 감면 140만→90만 원, 전기·수소차 고속도로 할인 30→20%</td></tr><tr><th scope="row">1월 16일~2월 1일</th><td>자동차세 연납 (약 4.57% 할인)</td></tr><tr><th scope="row">1월 31일</th><td>유류세 인하 기한</td></tr><tr><th scope="row">2월 25일</th><td>구급차·소방차에 길을 내주지 않으면 벌점 10점</td></tr><tr><th scope="row">4월 14일</th><td>고속도로 정차·주차 위반 무인단속, 음주운전 방지장치 조건부 면허 대상 확대</td></tr><tr><th scope="row">6월 3일</th><td>상습 위반 과태료 가중, 술 취한 사람에게 차 내주기 금지</td></tr><tr><th scope="row">10월 14일</th><td>경찰이나 가족이 수시 적성검사를 요청할 수 있음</td></tr><tr><th scope="row">상반기 (날짜 미정)</th><td>중고차 인터넷 광고에 수수료까지 더한 총액 표시</td></tr></table><div class="note note-info"><div class="note-body"><p><strong>📅 내 휴대폰 달력에 한 번에 넣기</strong></p><p>자동차세 내는 날과 법이 바뀌는 날 9개를 담은 달력 파일입니다. 내려받아 열면 달력 앱이 추가할지 물어봅니다. 회원가입은 없습니다.</p><p><a class="btn-link" href="../data/car-calendar-2027.ics" download="2027-자동차일정.ics">2027 자동차 일정 달력에 넣기 →</a></p></div></div>')
t=sect(t,'<h2>1. ','<h2>2. ','<h2>1. 하이브리드차 세금 혜택이 끝났어요 (시행 중)</h2><p>하이브리드차 개별소비세를 최대 70만 원까지 깎아 주던 혜택은 <strong>2026년 12월 31일</strong>에 끝났습니다. 12월 22일 공포된 조세특례제한법 개정에도 연장 내용은 들어가지 않았습니다. 교육세와 부가가치세까지 더하면 차값이 최대 약 100만 원 오르는 셈입니다.</p><p><strong>계약한 날이 아니라 차가 공장에서 나온 날이 기준입니다.</strong> 12월에 공장에서 나온 차를 1월에 받았다면 감면 대상일 수 있으니 영업 담당자에게 반출일을 확인하세요.</p>')
i=t.index('<h2>2. '); i2=t.index('<h2>3. ',i)
t=t[:i]+'<h2>2. 전기차·수소차 세금 혜택이 줄었어요 (시행 중)</h2><ul><li><strong>개별소비세:</strong> 감면 한도가 전기차는 300만 원에서 200만 원으로, 수소차는 400만 원에서 300만 원으로 줄었습니다. 2028년에는 각각 100만 원, 150만 원이 됩니다. 세금을 깎기 전 개별소비세가 200만 원 이하인 전기차는 달라지지 않습니다.</li><li><strong>전기차 취득세:</strong> 2026년 12월 31일 공포된 지방세특례제한법(법률 제22178호)에 따라 <strong>2027년은 최대 90만 원</strong>, 2028~2029년은 최대 70만 원을 깎아 줍니다. 2026년에는 140만 원이었으니 최대 50만 원을 더 냅니다.</li><li><strong>수소차 취득세:</strong> 최대 140만 원 감면이 2027년 말까지 그대로입니다.</li></ul><p>내가 살 차는 얼마를 더 내는지 <a href="ev-hybrid-tax-2027.html">가격대별로 계산한 표</a>를 따로 만들었습니다.</p>'+t[i2:]
t=sect(t,'<h2>3. ','<h2>4. ','<h2>3. 전기차 보조금은 이달 정해집니다 (확정 전)</h2><p>지원 대수는 2026년 30만 대에서 <strong>43만 대</strong>로 늘었고 예산도 국회를 통과했습니다. 하지만 차 한 대당 얼마를 주는지는 2027년 1월 1일 현재 나오지 않았습니다. 정부는 보조금을 100% 주는 가격 기준을 5,300만 원에서 <strong>5,000만 원 미만</strong>으로 낮추겠다고 예고했습니다. 2026년에는 1월 2일에 예고가 나오고 13일에 확정됐으니, 비슷한 때에 발표될 수 있습니다.</p>')
a='2027년 연납 공제율이 5%'
i=t.index('<h2>4. '); j=t.index('<h2>5. ',i)
t=t[:i]+'<h2>4. 1월에 챙길 돈</h2><ul><li><strong>자동차세 연납 (1월 16일~2월 1일):</strong> 1년 치를 한꺼번에 내면 약 4.57%가 줄어듭니다. <a href="car-tax-by-model.html">차종별 자동차세 표</a>에서 내 차 금액을 먼저 보고, <a href="car-tax-annual-payment.html">연납하는 법</a>을 따라 하세요.</li><li><strong>유류세 인하 (1월 31일까지):</strong> 휘발유는 15%(1L에 122원), 경유와 LPG는 25%(경유 145원, 부탄 51원) 싸게 팔리고 있습니다. 2월부터 이어질지는 1월 말 정부 발표를 봐야 합니다.</li><li><strong>휘발유 최고가격제 해제 (1월 1일):</strong> 정부가 정하던 휘발유 공급가격 상한이 없어졌습니다. 경유(1L 1,713원)와 등유의 상한은 남아 있습니다. 첫날 전국 평균은 1,802원으로 거의 그대로였습니다.</li><li><strong>경차 기름값 환급:</strong> 2026년에 끝날 예정이었지만 2029년 말까지 이어집니다.</li></ul><h2>2월 25일부터: 구급차에 안 비키면 벌점 10점</h2><p>지금까지는 범칙금(승용차 6만 원)만 냈지만, 여기에 벌점이 붙습니다. 차로 수에 따라 비키는 방향이 다릅니다. <a href="emergency-vehicle-yield.html">그림으로 정리한 글</a>을 한 번 봐 두세요.</p>'+t[j:]
t=t.replace('<strong>수시 적성검사 요청:</strong> 운전에','<strong>수시 적성검사 요청 (10월 14일):</strong> 운전에') if '<strong>수시 적성검사 요청:</strong> 운전에' in t else t
i=t.index('<h2>7. '); t=t[:i]+'<h2>자동차세가 10배 오른다는 말, 사실인가요?</h2><p>내 이름으로 된 자가용은 그대로입니다. 장기렌터카의 세율을 자가용과 맞추는 지방세법 개정이 와전된 것입니다. 장기렌터카도 대기업·중견 회사는 2029년 7월, 중소기업은 2031년 7월부터 단계적으로 바뀝니다. <a href="car-tax-by-model.html">자세한 내용</a></p>'+t[i:]
L=lambda u,n,d:f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a> — {d}</li>'
k=t.index('<h2>참고한 자료</h2>'); k=t.index('>',t.index('<ul',k))+1
t=t[:k]+L('https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=011178','국가법령정보센터 — 지방세특례제한법 개정문 (법률 제22178호)','2026.12.31 공포, 2027.1.1 시행, 전기차 취득세 90만·70만 원')+L('https://www.etnews.com/20261231000196','전자신문 — 임시 국무회의, 일몰법 5건 의결 (2026.12.31)','지방세특례제한법 공포안 의결')+L('https://www.law.go.kr/LSW/lsRvsDocInfoR.do?lsiSeq=289009','국가법령정보센터 — 도로교통법 시행규칙 개정문','벌점표는 공포 6개월 뒤(2월 25일) 시행')+L('https://www.newspim.com/news/view/20261230000717','뉴스핌 — 2027 달라지는 것 (경찰청)','긴급차 양보 벌점, 음주운전 조장 처벌')+L('https://www.newsworks.co.kr/news/articleView.html?idxno=908789','뉴스웍스 — 2027 이렇게 바뀐다 (국토교통부)','중고차 광고 총액표시, 상반기 시행 계획')+L('https://news.jkn.co.kr/post/1218015','재경일보 — 휘발유 최고가격제 해제 (2027.1.1)','경유 1,713원 상한 유지')+t[k:]
t=t.replace('확정 전으로 표시한 내용은 국회 의결이나 정부 발표가 나오면 이 글에 다시 반영하겠습니다.','아직 정해지지 않은 내용은 정부 발표가 나오면 이 글에 다시 반영하겠습니다.')
de='2027년 1월 1일부터 바뀐 하이브리드·전기차 세금과 2월·4월·6월에 바뀌는 교통법규를 날짜순으로 정리했어요.'; assert len(de)<=80
t=re.sub(r'(<meta name="description" content=")[^"]*',r'\g<1>'+de,t); t=re.sub(r'(og:description" content=")[^"]*',r'\g<1>'+de,t); t=re.sub(r'("description": ")2027년 운전자에게[^"]*',r'\g<1>'+de,t); t=re.sub(r'("dateModified": ")[^"]*',r'\g<1>'+D,t)
open(p,'w',encoding='utf8').write(t)
# 취등록세
ed('tools/acquisition-tax.html',[('<small>2026년 12월 31일 등록분까지</small>','<small>2026년 12월 31일까지 취득</small>'),('<small>2027년부터 (국회 통과)</small>','<small>2027년 1월 1일부터 (시행 중)</small>'),('2027년 최대 90만 원, 2028~2029년 최대 70만 원 (개정안이 2026년 12월 29일 국회 본회의 통과, 정부 공포 절차만 남음)','<strong>최대 90만 원 감면</strong> · 2028~2029년은 최대 70만 원'),('4. 등록하는 때','4. 차를 취득한 때'),('전기차 감면 한도가 달라집니다.','보통 차를 받고 잔금을 낸 날입니다. 전기차만 감면 한도가 다릅니다.'),('전기차는 등록하는 날이 2026년이냐 2027년이냐에 따라 최대 50만 원이 달라집니다. 계약한 날이 아니라 <strong>등록하는 날</strong>이 기준입니다.','전기차는 2026년에 취득했느냐 2027년에 취득했느냐에 따라 최대 50만 원이 달라집니다. 계약한 날이 아니라 <strong>차를 취득한 날</strong>(보통 차를 받고 잔금을 낸 날)이 기준입니다. 가격대별로 얼마를 더 내는지는 <a href="../guides/ev-hybrid-tax-2027.html">2027년 전기차·하이브리드 세금</a>에 정리했습니다.'),('2026년 등록</th>','2026년 취득</th>'),('2027년 등록</th>','2027년 취득</th>'),('data-label="2026년 등록"','data-label="2026년 취득"'),('data-label="2027년 등록"','data-label="2027년 취득"'),('<li><a href="https://edaily.co.kr/News/Read?mediaCodeNo=257&amp;newsId=04067206645683440"','<li><a href="https://www.law.go.kr/LSW/lsRvsDocListP.do?lsId=011178" target="_blank" rel="noopener">국가법령정보센터 — 지방세특례제한법 개정문 (법률 제22178호, 2026.12.31)</a> — 2027년 90만 원, 2028~2029년 70만 원, 2027.1.1 시행</li><li><a href="https://edaily.co.kr/News/Read?mediaCodeNo=257&amp;newsId=04067206645683440"')])
# 전기차 보조금
ed('tools/ev-subsidy.html',[('2026 전기차 보조금 계산기 | 실구매가 | 카스펙북','2027 전기차 보조금 계산기 | 실구매가 | 카스펙북'),('<option value="2026">2026년 기준 (확정)</option><option value="2027">2027년 예정안</option>','<option value="2026">2026년 기준 (지난해)</option><option value="2027">2027년 예정안 (1월 발표 전)</option>'),('<h2>2026년 보조금 구간</h2>','<h2>2026년 보조금 구간 (지난해)</h2>'),('140만 → 2027년 90만 원 → 2028~2029년 70만 원 (개정안이 12월 29일 국회 본회의 통과)','140만 → 2027년 90만 원 → 2028~2029년 70만 원 (1월 1일부터 시행 중)'),('300만 → 200만 원 (확정)','300만 → 200만 원 (1월 1일부터 시행 중)'),('<p>세금 감면은 12월에 국회를 통과했고, 차종별 보조금은 1월 공고 뒤에 정해집니다</p>','<p><strong>2027년 차종별 보조금은 2027년 1월 1일 현재 발표 전입니다.</strong> 국고 금액은 2026년 최대값으로 계산하니 참고로만 보세요. 발표되면 이 계산기에 바로 반영하겠습니다. 지원 대수는 30만 대에서 43만 대로 늘었습니다. <a href="../guides/ev-hybrid-tax-2027.html">세금은 얼마나 더 내는지 보기</a></p>')])
ed('tools/toll.html',[('광안대교는 평일 오전 6~9시와 오후 6~8시에 무료이고, 2026년 12월 30일부터 저녁 무료 시간이 오후 5시로 당겨질 예정입니다.','광안대교도 평일 오전 6~9시와 오후 5~8시에 무료입니다. 저녁 무료는 2026년 12월 30일부터 1시간 늘었습니다(부산시의회 조례 개정 발표 기준).'),('</strong> 2026년 30%, <strong>2027년에는 20%</strong>로 줄고','</strong> 2027년 1월 1일부터 <strong>20%</strong>입니다(2026년은 30%). 이 할인은')])
ed('tools/used-car.html',[('<select id="uc-year"><option value="2026">','<select id="uc-year"><option value="2027">2027년</option><option value="2026">')],False)
ed('guides/light-car-benefits.html',[('12월 2일 국회 본회의를 통과한 조세특례제한법 개정안에 <strong>2029년 12월 31일까지 연장</strong>하는 내용이 들어갔다고 보도됐습니다. 이 글을 쓴 12월 26일까지 공포된 법 조문은 직접 확인하지 못했으니, 1월에 카드사나 국세청 안내를 한 번 더 보세요.','<strong>네, 계속 받습니다.</strong> 2026년 12월 22일 조세특례제한법 개정이 공포되면서 <strong>2029년 12월 31일까지</strong> 3년 늘었습니다. 한도는 1년 30만 원 그대로입니다.'),('<h2>참고한 자료</h2><ul class="src-list">','<h2>참고한 자료</h2><ul class="src-list"><li><a href="https://www.banksalad.com/articles/%EA%B2%BD%EC%B0%A8-%ED%95%84%EC%88%98-%ED%98%9C%ED%83%9D-%EA%B2%BD%EC%B0%A8-%EC%9C%A0%EB%A5%98%EC%84%B8-%ED%99%98%EA%B8%89%EB%B0%9B%EB%8A%94-%EA%B2%BD%EC%B0%A8%EC%82%AC%EB%9E%91%EC%B9%B4%EB%93%9C%EB%9E%80" target="_blank" rel="noopener">뱅크샐러드 — 경차사랑카드 2029년까지 연장</a> — 2026.12.22 공포로 3년 연장</li>')])
ed('guides/diesel-car-list.html',[('<strong>2026년을 끝으로 종료</strong>된다고 정부가 밝혔습니다. 4등급 경유차 지원은 이어질 예정이지만 금액과 조건은 해마다 바뀝니다.','<strong>2026년으로 끝났습니다</strong>. 4등급 경유차 조기폐차 지원은 이어집니다. 2027년 금액과 신청 날짜는 아직 나오지 않았고, 지난해에는 정부 지침이 2월, 서울시 접수가 3월이었습니다. 지원금을 신청하기 전에 먼저 폐차하면 받을 수 없으니 공고를 기다리세요.')])
ed('guides/tire-replacement-guide.html',[('올해(2026년) 12월 기준으로 뒤 2자리가 20이면 6년이 된 타이어입니다.','2027년 1월에 뒤 2자리가 20이면 2020년에 만든, 6년이 넘은 타이어입니다.')])
ed('guides/traffic-fine-vs-penalty.html',[('<h2>2027년에 바뀌는 것</h2><p>','<h2>2027년에 바뀌는 것</h2><p>2027년 2월 25일부터는 구급차나 소방차에 길을 내주지 않으면 범칙금 6만 원에 <strong>벌점 10점</strong>이 더해집니다. <a href="emergency-vehicle-yield.html">차로별로 비키는 법</a>을 확인하세요.</p><p>')])
ed('guides/fuel-tax-and-saving.html',[('(2026년 12월 22일 기준)','(2027년 1월 1일 기준)'),('<h2>어떻게 여기까지 왔나요? 연장 흐름</h2>','<h2>1월 1일, 휘발유 최고가격제가 풀렸어요</h2><p>정부가 2026년 기름값 급등 때 도입한 석유 최고가격 가운데 <strong>휘발유 상한이 2027년 1월 1일 0시에 없어졌습니다</strong>. 경유(1L 1,713원)와 등유(1,320원)의 상한은 그대로입니다. 이 상한은 주유소에 공급하는 가격이라 우리가 내는 값과는 다릅니다. 첫날 오전 6시 전국 평균은 휘발유 1,802원, 경유 1,795원으로 휘발유는 전날보다 1원쯤 내려 거의 그대로였습니다. 앞으로는 주유소마다 차이가 커질 수 있으니 넣기 전에 가격을 비교해 보세요.</p><h2>어떻게 여기까지 왔나요? 연장 흐름</h2>'),('<ul class="src-list"><li>','<ul class="src-list"><li><a href="https://news.jkn.co.kr/post/1218015" target="_blank" rel="noopener">재경일보 — 휘발유 최고가격제 해제 (2027.1.1)</a> — 경유 1,713원·등유 1,320원 상한 유지</li><li><a href="https://view.asiae.co.kr/article/2027010109410406694" target="_blank" rel="noopener">아시아경제 — 1월 1일 전국 평균 기름값</a> — 휘발유 1,802.08원, 경유 1,794.72원</li><li>')])
# 홈
p='index.html'; t=open(p,encoding='utf8').read(); i=t.index('<ul class="season-list">'); j=t.index('</ul>',i)
li=lambda u,a,b:f'\n        <li><a href="{u}"><strong>{a}</strong><span>{b}</span></a></li>'
t=t[:i]+'<ul class="season-list">'+li('guides/car-tax-by-model.html','2027 차종별 자동차세 표','내 차 이름을 넣으면 올해 낼 세금이 나와요')+li('guides/car-tax-annual-payment.html','자동차세 연납','1월 16일~2월 1일에 1년 치를 한 번에 내면 약 4.6% 할인')+li('guides/2027-driver-changes.html','2027년 달라지는 제도','1월 1일부터 바뀐 세금과 2월·4월·6월 법규, 달력에 한 번에 넣기')+li('guides/emergency-vehicle-yield.html','구급차 양보 벌점 10점','2월 25일부터 시행. 차로별로 비키는 방향을 그림으로')+li('guides/ev-hybrid-tax-2027.html','전기차·하이브리드 세금','새해부터 얼마나 더 내는지 차값별로 계산')+li('guides/black-ice-driving.html','블랙아이스 조심할 곳','다리 위와 그늘진 길, 얼마나 줄여서 가야 하나')+'\n      '+t[j:]
open(p,'w',encoding='utf8').write(t)
# 계산기 스크립트
p='js/tools.js'; t=open(p,encoding='utf8').read()
for a,b in [('<p class="note note-warn">2027년 한도 90만 원은 2026년 12월 29일 국회 본회의를 통과한 개정안 기준입니다. 정부 공포를 거쳐 시행되니, 1월 초에 등록한다면 관할 구청에 한 번 더 확인하세요.</p>','<p class="hint">2027년 한도 90만 원은 2027년 1월 1일부터 시행 중인 지방세특례제한법(법률 제22178호) 기준입니다.</p>'),
("    var size = $('ev-size'), nat = $('ev-nat');","    var size = $('ev-size'), nat = $('ev-nat');\n    if (new Date().getFullYear() >= 2027) $('ev-rule').value = '2027'; // 해가 바뀌면 기본값도 바뀐다"),
("Math.min(2026, Math.round((c.y0 + Math.min(c.y1, 2026)) / 2))","Math.min(2027, Math.round((c.y0 + Math.min(c.y1, 2026)) / 2))"),
("+yearSel.value > c.y1)","(+yearSel.value > c.y1 && c.y1 < 2026))")]:
    assert t.count(a)==1,a[:50]; t=t.replace(a,b)
open(p,'w',encoding='utf8').write(t)
import glob
for f in glob.glob('**/*.html',recursive=True):
    s=open(f,encoding='utf8').read()
    if 'tools.js?v=26' in s: open(f,'w',encoding='utf8').write(s.replace('tools.js?v=26','tools.js?v=27'))
s=open('sitemap.xml',encoding='utf8').read()
import subprocess
for f in subprocess.check_output("git status --short | awk '{print $2}' | grep html$",shell=True,text=True).split():
    u='https://carspecbook.com/'+('' if f=='index.html' else f)
    s=re.sub(r'(<loc>'+re.escape(u)+r'</loc><lastmod>)[^<]*',r'\g<1>'+D,s)
open('sitemap.xml','w',encoding='utf8').write(s)
