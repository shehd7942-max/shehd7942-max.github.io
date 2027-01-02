"""자동차 상식 첫 화면(guides/index.html)을 카드로 만든다. 새 글은 G에 한 줄 추가하고 다시 실행한다.
G: (파일, 분류, 짧은 제목). 설명과 날짜는 각 글에서 읽는다. 그림은 make_guide_art.py가 만든 img/guides/파일이름.svg"""
import re,html
C=[('tax','세금·법규'),('fix','정비·소모품'),('winter','겨울철'),('buy','중고차·사고')]
G=[('seollal-drive-cost-2027','tax','2027 설 통행료 무료 날짜와 귀성길 기름값'),
('fuel-30000-50000-won','tax','기름 3만 원·5만 원이면 몇 km'),
('low-fuel-warning-range','fix','주유 경고등 켜지면 몇 km 더 갈까'),
('car-tax-by-model','tax','2027년 차종별 자동차세 표'),
('emergency-vehicle-yield','tax','구급차 양보 벌점과 비키는 법'),
('ev-hybrid-tax-2027','tax','2027 전기차·하이브리드 세금'),
('car-tax-annual-payment','tax','자동차세 연납으로 아끼는 법'),
('2027-driver-changes','tax','2027년 운전자에게 달라지는 것'),
('car-inspection-guide','tax','자동차 정기검사 주기와 과태료'),
('fuel-tax-and-saving','tax','유류세 인하와 기름값 아끼는 법'),
('full-tank-range','tax','기름 가득 넣으면 몇 km 갈까'),
('drunk-driving-0-03','tax','음주운전 기준과 처벌'),
('traffic-fine-vs-penalty','tax','과태료와 범칙금 차이'),
('driver-license-renewal','tax','운전면허 갱신 준비물과 기간'),
('light-car-benefits','tax','경차 혜택과 유류세 환급'),
('pickup-truck-tax','tax','픽업트럭 자동차세와 단점'),
('car-registration-certificate','tax','자동차등록증 보는 법'),
('pedal-misapplication-device','tax','페달 오조작 방지장치 달라진 점'),
('car-battery-size','fix','차종별 배터리 규격표'),
('engine-oil-interval','fix','엔진오일 교체 주기'),
('engine-oil-capacity-list','fix','엔진오일 4L로 되는 차, 안 되는 차'),
('engine-oil-synthetic-mineral','fix','엔진오일 합성유와 광유 차이'),
('warning-light-priority','fix','경고등 색깔별 확인 순서'),
('tire-replacement-guide','fix','타이어 교체 시기 확인법'),
('run-flat-tire','fix','런플랫 타이어 펑크 났을 때'),
('brake-pad-disc-guide','fix','브레이크 패드·디스크 교체 신호'),
('brake-fluid-change','fix','브레이크액 교체 시기'),
('wiper-guide','fix','와이퍼 고르는 법과 교체 시기'),
('cabin-air-filter-diy','fix','에어컨 필터 직접 바꾸는 법'),
('car-ac-smell','fix','에어컨 냄새 없애는 법'),
('diesel-car-list','fix','경유 넣는 차종 목록'),
('adblue-refill-guide','fix','요소수 넣는 법'),
('winter-battery','winter','겨울철 배터리 방전 대처법'),
('black-ice-driving','winter','블랙아이스 생기는 곳과 운전법'),
('winter-tire-pressure','winter','겨울철 타이어 공기압 맞추기'),
('windshield-frost-fog','winter','앞유리 성에·김서림 없애는 법'),
('winter-coolant','winter','겨울철 부동액·냉각수 점검'),
('ev-winter-range','winter','전기차 겨울 주행거리와 충전 요령'),
('car-seat-winter-padding','winter','겨울 아이 카시트와 패딩'),
('used-car-checklist','buy','중고차 살 때 확인할 것'),
('flood-car-check','buy','침수차 구별하는 법'),
('car-title-transfer','buy','자동차 명의이전 서류와 비용'),
('car-accident-steps','buy','교통사고 났을 때 순서')]
SEASON=('겨울·새해에 챙길 글',['seollal-drive-cost-2027','car-tax-annual-payment','car-tax-by-model'])
name=dict(C); by={g[0]:g for g in G}
def meta(s):
    t=open(f'guides/{s}.html',encoding='utf8').read()
    return re.search('name="description" content="(.*?)"',t)[1],re.search('dateModified": "(.*?)"',t)[1].replace('-','.')
def card(s,c,t):
    d,u=meta(s)
    return f'<li class="gc" data-c="{c}"><a href="{s}.html"><img class="gc-pic" src="../img/guides/{s}.svg" alt="" width="320" height="180" loading="lazy" decoding="async"><span class="gc-body"><span class="gc-meta"><span class="gc-chip gc-{c}">{name[c]}</span><span class="gc-date">{u}</span></span><strong>{t}</strong><span class="gc-desc">{d}</span></span></a></li>'
import glob
JS='''(function(){var b=document.querySelectorAll(".gt button"),l=[].slice.call(document.querySelectorAll(".gc")),m=document.querySelector(".gm"),q=matchMedia("(max-width:640px)"),c="",n=10;
function d(){var a=l.filter(function(x){return !c||x.dataset.c===c}),k=q.matches?n:999;l.forEach(function(x){x.hidden=true});a.slice(0,k).forEach(function(x){x.hidden=false});m.hidden=a.length<=k;m.textContent="글 더 보기 ("+Math.max(0,a.length-k)+"개 남음)"}
function s(t){c=t;n=10;b.forEach(function(x){x.setAttribute("aria-pressed",String(x.dataset.t===t))});d()}
b.forEach(function(x){x.addEventListener("click",function(){s(x.dataset.t);history.replaceState(null,"",c?"#"+c:location.pathname)})});
m.addEventListener("click",function(){n+=10;d()});if(q.addEventListener)q.addEventListener("change",d);
var h=location.hash.slice(1);s([].some.call(b,function(x){return h&&x.dataset.t===h})?h:"")})();'''
miss={f[7:-5] for f in glob.glob('guides/*.html')}-{'index'}-set(by); assert not miss,miss
import os; assert all(os.path.exists(f'img/guides/{s}.svg') for s in by),'그림 없음'
m=f'<main id="main"><div class="wrap doc guide guide-cards"><p class="crumb"><a href="/">홈</a> › 자동차 상식</p><h1>자동차 상식</h1><p class="guide-lead">정비소에 가기 전, 세금 내기 전에 알아 두면 돈과 시간을 아끼는 이야기를 쉬운 말로 정리했습니다. 모든 글은 제조사 설명서와 공공기관 안내를 확인하고 썼습니다.</p>'
m+=f'<section class="gs" aria-labelledby="gs-t"><h2 id="gs-t"><span>지금 시즌</span>{SEASON[0]}</h2><ul>'+''.join(f'<li><a href="{s}.html"><strong>{by[s][2]}</strong><span class="gc-desc">{meta(s)[0]}</span><em>자세히 보기 →</em></a></li>' for s in SEASON[1])+'</ul></section>'
m+=f'<div class="gt" role="group" aria-label="글 분류"><button type="button" data-t="" aria-pressed="true">전체 <small>{len(G)}</small></button>'+''.join(f'<button type="button" data-t="{k}" aria-pressed="false">{n} <small>{sum(g[1]==k for g in G)}</small></button>' for k,n in C)+'</div><h2 class="sr-only">글 목록</h2><ul class="gl">'
m+=''.join(card(*g) for g in sorted(G,key=lambda g:meta(g[0])[1],reverse=True))+'</ul><button type="button" class="gm" hidden>글 더 보기</button></div><script>'+JS+'</script></main>'
p='guides/index.html'; t=open(p,encoding='utf8').read()
t=re.sub(r'<main id="main">.*?</main>',lambda _:m,t,flags=re.S); t=re.sub(r'style\.css\?v=\d+','style.css?v=45',t)
open(p,'w',encoding='utf8').write(t); print(len(G))
