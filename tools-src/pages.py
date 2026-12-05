# -*- coding: utf-8 -*-
# 카스펙북 계산기 페이지 본문 (make_tools.py가 틀을 씌웁니다)

def note(kind, html):
    return '<div class="note note-%s"><div class="note-body"><p>%s</p></div></div>' % (kind, html)

def field(fid, label, inner, hint=''):
    return '<div class="field"><label for="%s">%s</label>%s%s</div>' % (fid, label, inner, ('<span class="hint">%s</span>' % hint) if hint else '')

def num_input(fid, unit, value='', placeholder='', comma=True, step=None):
    attrs = ' data-comma' if comma else ''
    if step: attrs += ' step="%s"' % step
    t = 'text' if comma else 'number'
    im = 'numeric' if comma else 'decimal'
    return '<span class="unit"><input id="%s" type="%s" inputmode="%s" autocomplete="off" value="%s" placeholder="%s"%s><b>%s</b></span>' % (fid, t, im, value, placeholder, attrs, unit)

def seg(name, legend, opts, hint=''):
    h = '<fieldset class="field"><legend>%s</legend><div class="seg">' % legend
    for i, (v, t) in enumerate(opts):
        h += '<label><input type="radio" name="%s" value="%s"%s><span>%s</span></label>' % (name, v, ' checked' if i == 0 else '', t)
    h += '</div>%s</fieldset>' % (('<span class="hint">%s</span>' % hint) if hint else '')
    return h

def select(fid, opts, value=None):
    return '<select id="%s">%s</select>' % (fid, ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if v == value else '', t) for v, t in opts))

BTN = '<button class="btn btn-primary btn-wide" type="submit" style="margin-top:18px">계산하기</button>'

def sources(items):
    return '<h2>계산 기준과 출처</h2><ul class="src-list">' + ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a>%s</li>' % (u, t, (' — ' + d) if d else '') for t, u, d in items) + '</ul><p class="sub" style="color:var(--ink-mute);font-size:.86rem">계산 결과는 참고용 예상치입니다. 실제 금액은 고지서·관할 지자체·판매처에서 꼭 확인하세요. 입력한 값은 서버로 보내지 않습니다.</p>'

PAGES = []

# ---------------------------------------------------------------- 계산기 모음
PAGES.append(dict(
  slug='index', extra_scripts=False,
  title='자동차 계산기 모음 | 전기차 보조금·취등록세·자동차세·유류비 | 카스펙북',
  desc='전기차 보조금, 취등록세, 자동차세, 출퇴근 유류비, 전기차 전비와 내연기관 비교를 한곳에서 계산하세요. 차종을 고르면 배기량과 연비가 자동으로 들어갑니다.',
  h1='자동차 계산기',
  lead='차 살 때, 탈 때 드는 돈을 한곳에서 계산하세요. 카스펙북에 있는 141개 차종은 고르기만 하면 배기량과 연비가 자동으로 들어갑니다.',
  body='''<div class="tool-cards">
<a class="tool-card" href="ev-subsidy.html"><span class="tc-ico" aria-hidden="true">⚡</span><strong>전기차 보조금 계산기</strong><span>차값과 사는 지역 보조금을 넣으면 국고·전환지원금·지자체 보조금과 실제 차값을 보여 줍니다.</span><span class="tc-go">계산하러 가기 →</span></a>
<a class="tool-card" href="acquisition-tax.html"><span class="tc-ico" aria-hidden="true">🧾</span><strong>취등록세 계산기</strong><span>신차·중고차, 경차·전기차 감면, 다자녀 감면까지 넣어 등록할 때 낼 취득세를 계산합니다.</span><span class="tc-go">계산하러 가기 →</span></a>
<a class="tool-card" href="car-tax.html"><span class="tc-ico" aria-hidden="true">📅</span><strong>자동차세 계산기</strong><span>차종과 첫 등록 연도를 고르면 올해 6월·12월에 낼 자동차세와 연납 할인액이 나옵니다.</span><span class="tc-go">계산하러 가기 →</span></a>
<a class="tool-card" href="fuel-cost.html"><span class="tc-ico" aria-hidden="true">⛽</span><strong>유류비 계산기</strong><span>출퇴근 거리와 고속도로 비율을 넣으면 기름값, 걸리는 시간, 한 달·1년 비용을 계산합니다.</span><span class="tc-go">계산하러 가기 →</span></a>
<a class="tool-card" href="ev-efficiency.html"><span class="tc-ico" aria-hidden="true">🔋</span><strong>전비·연료비 비교</strong><span>내 전기차 전비를 구하고, 같은 거리를 휘발유·경유차로 달리면 얼마인지 비교합니다.</span><span class="tc-go">계산하러 가기 →</span></a>
</div>''' + note('info', '<strong>차량 번호로 조회는 왜 없나요?</strong> 차량 번호로 실제 고지된 세금을 보려면 본인 인증이 필요해 <a href="https://www.wetax.go.kr" target="_blank" rel="noopener">위택스</a>에서만 볼 수 있습니다. 카스펙북은 대신 차종과 연식을 고르면 같은 기준으로 계산해 드립니다.'),
))

# ---------------------------------------------------------------- 자동차세
PAGES.append(dict(
  slug='car-tax',
  title='자동차세 계산기 2026 | 차종·연식 고르면 6월·12월 세금과 연납 할인 | 카스펙북',
  desc='차종과 첫 등록 연도만 고르면 2026·2027년 자동차세를 계산합니다. 배기량별 세율, 차령 경감(최대 50%), 지방교육세, 6월·12월 납부액, 1월 연납 할인까지 한 번에 보여 줍니다.',
  h1='자동차세 계산기',
  lead='차종을 고르면 배기량이 자동으로 들어갑니다. 첫 등록 연도만 맞추면 올해 6월과 12월에 낼 돈이 나옵니다. (비영업용 승용차 기준)',
  body='<form class="checker calc-form" id="tax-form" novalidate><div class="field-grid">' +
    field('tx-car', '1. 차종 (선택)', '<select id="tx-car"></select>', '목록에 없으면 비워 두고 배기량만 넣으세요.') +
    field('tx-eng', '2. 엔진', '<select id="tx-eng" disabled></select>') +
    '</div><div class="field-grid" style="margin-top:18px">' +
    seg('tx-kind', '3. 연료', [('ice', '휘발유·경유·LPG·하이브리드'), ('ev', '전기·수소')]) +
    '<div id="tx-cc-wrap">' + field('tx-cc', '배기량', num_input('tx-cc', 'cc', placeholder='예: 1,999'), '자동차등록증 ⑫번 칸에 적혀 있습니다.') + '</div>' +
    '</div><div class="field-grid" style="margin-top:18px">' +
    field('tx-year', '4. 처음 등록한 해', '<select id="tx-year"></select>', '중고차라도 처음 등록한 해를 고르세요.') +
    field('tx-half', '처음 등록한 달', select('tx-half', [('h1', '1월 ~ 6월'), ('h2', '7월 ~ 12월')]), '하반기에 등록한 차는 6월분 경감이 1년 늦게 시작됩니다.') +
    field('tx-taxyear', '5. 세금 낼 해', '<select id="tx-taxyear"></select>') +
    '</div>' + BTN + '<div class="calc-out" id="tx-out" aria-live="polite"></div></form>' +
    '<h2>자동차세는 이렇게 정해집니다</h2>' +
    '<table class="out-table"><tr><th scope="row">1,000cc 이하 (경차)</th><td>cc당 80원</td></tr><tr><th scope="row">1,600cc 이하</th><td>cc당 140원</td></tr><tr><th scope="row">1,600cc 초과</th><td>cc당 200원</td></tr><tr><th scope="row">전기·수소차</th><td>1년 10만 원</td></tr><tr><th scope="row">지방교육세</th><td>자동차세의 30%</td></tr></table>' +
    '<p>처음 등록하고 3년째 되는 해부터 해마다 5%씩 줄어 12년째부터는 절반만 냅니다. 전기차는 줄어들지 않습니다.</p>' +
    note('info', '<strong>차량 번호로 실제 고지액을 보고 싶다면</strong> <a href="https://www.wetax.go.kr" target="_blank" rel="noopener">위택스</a>에 본인 인증으로 로그인하면 조회와 연납 신청을 함께 할 수 있습니다.') +
    sources([
      ('지방세법 시행령 제123조 (차령 계산)', 'https://law.go.kr/LSW/lsLinkCommonInfo.do?lspttninfSeq=120289', '상반기·하반기 등록 차의 차령 계산식'),
      ('수원시 자동차세 안내', 'https://www.suwon.go.kr/sw-www/deptHome/dep_tax/tax01/eco04_03_03/eco04_03_03_09.jsp', 'cc당 세액, 차령 경감식, 10만 원 이하 6월 전액 고지'),
      ('서울시 자동차세 자주 묻는 질문', 'https://news.seoul.go.kr/gov/archives/200212', '1월 연납 시 연간 약 4.57% 할인'),
      ('현대자동차 자동차 세금 안내', 'https://www.hyundai.com/kr/ko/e/customer/guide/system/tax-car', '전기·수소차 자동차세'),
    ]),
  faq=[('중고차를 샀는데 자동차세가 줄어드나요?', '네. 차령 경감은 차를 산 날이 아니라 처음 등록한 날을 기준으로 하므로, 오래된 중고차는 처음부터 줄어든 세금을 냅니다.'),
       ('1월에 연납하면 얼마나 아끼나요?', '1월에 1년치를 미리 내면 2월~12월분의 5%가 빠져 1년 세금이 약 4.57% 줄어듭니다. 3월·6월·9월에도 남은 기간만큼 할인받을 수 있습니다.'),
       ('하이브리드차도 배기량으로 내나요?', '네. 하이브리드차는 엔진 배기량을 기준으로 일반 승용차와 같은 세율이 적용됩니다.')],
))

# ---------------------------------------------------------------- 취등록세
PAGES.append(dict(
  slug='acquisition-tax',
  title='취등록세 계산기 2026 | 신차·중고차 취득세, 전기차·경차·다자녀 감면 | 카스펙북',
  desc='신차와 중고차 취득세(취등록세)를 계산합니다. 승용차 7%, 경차 4% 세율과 전기차 140만 원·경차 75만 원·다자녀 감면, 2027년 전기차 감면 축소안까지 반영했습니다.',
  h1='취등록세 계산기',
  lead='차를 등록할 때 한 번 내는 취득세를 계산합니다. 신차는 부가세를 뺀 금액, 중고차는 실제 산 값과 시가표준액 중 큰 금액이 기준입니다.',
  body='<form class="checker calc-form" id="acq-form" novalidate><div class="field-grid">' +
    seg('aq-new', '1. 새 차인가요?', [('new', '신차'), ('used', '중고차')]) +
    field('aq-kind', '2. 차 종류', select('aq-kind', [('car', '승용차 (일반)'), ('light', '경차 (1,000cc 미만)'), ('van', '승합차'), ('truck', '화물차')])) +
    '</div><div class="field-grid" style="margin-top:18px">' +
    seg('aq-fuel', '3. 연료', [('ice', '휘발유·경유·LPG·하이브리드'), ('ev', '전기'), ('h2', '수소')]) +
    field('aq-when', '4. 등록하는 때', select('aq-when', [('2026', '2026년 12월 31일까지'), ('2027', '2027년 1월 1일부터')]), '전기차 감면 한도가 달라집니다.') +
    '</div><div class="field-grid" style="margin-top:18px">' +
    '<div class="field"><label for="aq-price" id="aq-price-label">차량 가격</label>' + num_input('aq-price', '만원', placeholder='예: 3,500') + '</div>' +
    '<div id="aq-std-wrap">' + field('aq-std', '시가표준액 (모르면 비워 두세요)', num_input('aq-std', '만원'), '위택스·자동차365에서 확인할 수 있습니다.') + '</div>' +
    field('aq-kids', '5. 자녀 (18세 미만)', select('aq-kids', [('0', '해당 없음'), ('2', '2명'), ('3', '3명 이상')])) +
    field('aq-bond', '공채 할인 비용 (선택)', num_input('aq-bond', '만원'), '지역마다 달라 직접 넣으세요. 모르면 비워 두세요.') +
    '</div>' + BTN + '<div class="calc-out" id="acq-out" aria-live="polite"></div></form>' +
    '<h2>취득세 세율과 감면 한눈에 보기</h2>' +
    '<table class="out-table"><tr><th scope="row">승용차 (비영업용)</th><td>7%</td></tr><tr><th scope="row">경차</th><td>4%, 최대 75만 원 감면</td></tr><tr><th scope="row">승합·화물차</th><td>5%</td></tr>' +
    '<tr><th scope="row">전기차<small>2026년 12월 31일 등록분까지</small></th><td>최대 140만 원 감면</td></tr><tr><th scope="row">전기차<small>2027년부터 (개편안)</small></th><td>최대 70만 원 감면</td></tr>' +
    '<tr><th scope="row">수소차<small>2027년 12월 31일까지</small></th><td>최대 140만 원 감면</td></tr><tr><th scope="row">다자녀<small>6인승 이하 승용 기준</small></th><td>2자녀 50%(70만 원 한도) · 3자녀 140만 원 한도</td></tr></table>' +
    note('warn', '감면은 겹쳐서 받을 수 없는 경우가 많아 이 계산기는 <strong>가장 큰 감면 하나만</strong> 넣습니다. 7인승 이상 다자녀 차량, 장애인·국가유공자 감면 등은 관할 구청에 꼭 확인하세요.') +
    sources([
      ('기아 구입 단계 세금 안내', 'https://www.kia.com/kr/customer-service/purchase-guide', '차종별 취득세율'),
      ('수원시 하이브리드·전기자동차 감면', 'https://www.suwon.go.kr/sw-www/deptHome/dep_traffic/traffic05/traffic05-04/traffic05-04-04/traffic05-04-04-03.jsp', '전기차 140만 원(2026년 말), 수소차(2027년 말)'),
      ('경북매일 — 2026년 지방세제 개편안', 'https://kbmaeil.com/article/20260826500358', '2027년부터 전기차 감면 70만 원 축소안'),
      ('현대자동차 세금 안내', 'https://www.hyundai.com/kr/ko/e/customer/guide/system/tax-car', '다자녀 가구 취득세 감면'),
    ]),
  faq=[('신차 가격 그대로 7%를 곱하면 되나요?', '아니요. 신차는 부가세(10%)를 뺀 공급가액이 기준이라 견적서 금액에 그대로 7%를 곱하면 실제보다 많이 나옵니다.'),
       ('전기차 보조금을 받아도 취득세 감면을 받나요?', '네. 보조금과 취득세 감면은 따로 적용됩니다.'),
       ('공채는 꼭 사야 하나요?', '등록할 때 지역별로 정해진 공채를 사야 하지만, 보통 바로 할인해 팔고 그 차액만 부담합니다. 금액은 지역마다 다릅니다.')],
))

# ---------------------------------------------------------------- 전기차 보조금
PAGES.append(dict(
  slug='ev-subsidy',
  title='전기차 보조금 계산기 2026 | 국고·전환지원금·지자체 합산 실구매가 | 카스펙북',
  desc='2026년 전기차 보조금을 계산합니다. 차량 기본가격 5,300만·8,500만 원 구간, 국고 최대 580만 원, 내연차 전환지원금 최대 100만 원, 지자체 보조금을 합쳐 실제 차값을 보여 줍니다.',
  h1='전기차 보조금 계산기',
  lead='차량 기본가격과 사는 지역의 보조금을 넣으면 받을 수 있는 보조금과 실제 차값을 계산합니다.',
  body='<form class="checker calc-form" id="ev-form" novalidate><div class="field-grid">' +
    field('ev-rule', '1. 적용 기준', select('ev-rule', [('2026', '2026년 기준 (확정)'), ('2027', '2027년 예정안')])) +
    field('ev-size', '2. 차 크기', select('ev-size', [('mid', '중형·대형 승용 (최대 580만 원)'), ('small', '소형·경형 승용 (최대 530만 원)')])) +
    '</div><div class="field-grid" style="margin-top:18px">' +
    field('ev-price', '3. 차량 기본가격 (옵션 제외)', num_input('ev-price', '만원', placeholder='예: 4,800'), '옵션을 뺀 기본가격이 기준입니다.') +
    field('ev-nat', '4. 차종별 국고 보조금', num_input('ev-nat', '만원', value='580'), '모르면 최대값 그대로 두세요. 정확한 값은 무공해차 누리집에 차종별로 나옵니다.') +
    field('ev-local', '5. 우리 지역 지자체 보조금', num_input('ev-local', '만원', placeholder='예: 200'), '시·군·구마다 다르고 남은 대수도 매일 바뀝니다.') +
    '</div><label class="check-line" style="margin-top:18px"><input type="checkbox" id="ev-conv"><span>3년 넘은 휘발유·경유차를 팔거나 폐차하고 삽니다<small>내연차 전환지원금 최대 100만 원 (하이브리드·가족 간 거래는 제외)</small></span></label>' +
    BTN + '<div class="calc-out" id="ev-out" aria-live="polite"></div></form>' +
    note('info', '<strong>남은 보조금 대수는 실시간으로 바뀝니다.</strong> 우리 지역 지자체 보조금과 남은 대수는 <a href="https://ev.or.kr" target="_blank" rel="noopener">무공해차 통합누리집</a>에서 매일 확인하세요. 카스펙북은 그 금액으로 계산만 도와드립니다.') +
    '<h2>2026년 보조금 구간</h2><table class="out-table"><tr><th scope="row">기본가격 5,300만 원 미만</th><td>보조금 100%</td></tr><tr><th scope="row">5,300만 원 이상 ~ 8,500만 원 미만</th><td>보조금 50%</td></tr><tr><th scope="row">8,500만 원 이상</th><td>보조금 없음</td></tr><tr><th scope="row">중형·대형 / 소형·경형 최대</th><td>580만 / 530만 원</td></tr><tr><th scope="row">내연차 전환지원금</th><td>최대 100만 원</td></tr></table>' +
    '<p>2027년에는 경계선을 5,000만 원과 8,000만 원으로 낮출 계획이 발표되어 있습니다. 차종별 금액은 해마다 1월 공고 뒤 바뀝니다.</p>' +
    sources([
      ('뉴스트리 — 2026 보조금 기준', 'https://www.newstree.kr/newsView/ntr202601020024', '가격 구간 100%·50%·0%, 최대 580만 원, 전환 시 680만 원'),
      ('시사프리즘 — 5,300만 원의 선', 'https://www.giprism.com/news/articleView.html?idxno=12616', '2027년 경계 5,000만·8,000만 원 계획, 전환지원금'),
      ('닷키프레스 — 2026 보조금 개편', 'https://dotkeypress.kr/drivertip/article/53712/', '소형 최대 530만 원, 전환지원금 조건'),
      ('무공해차 통합누리집', 'https://ev.or.kr', '차종별 국고 보조금, 지자체 보조금과 남은 대수'),
    ]),
  faq=[('전환지원금은 누구나 받나요?', '처음 출고 후 3년이 넘은 휘발유·경유차를 폐차하거나 팔고 전기차를 사는 경우에 받습니다. 하이브리드차나 가족 사이 거래는 빠집니다.'),
       ('옵션을 넣어 5,300만 원을 넘으면 보조금이 줄어드나요?', '구간은 옵션을 뺀 기본가격으로 정해집니다. 다만 판매 조건은 차종마다 다를 수 있어 계약 전에 판매처에 확인하세요.'),
       ('보조금은 언제 정해지나요?', '정부가 해마다 1월쯤 차종별 금액을 공고하고, 지자체는 그 뒤 예산에 맞춰 공고합니다.')],
))

# ---------------------------------------------------------------- 유류비
PAGES.append(dict(
  slug='fuel-cost',
  title='유류비 계산기 | 출퇴근 기름값, 고속도로·일반도로 비율과 시간까지 | 카스펙북',
  desc='차종을 고르고 출퇴근 거리와 고속도로 비율만 넣으면 기름값, 걸리는 시간, 통행료, 한 달·1년 유류비를 계산합니다. 2026년 11월 넷째 주 전국 평균 유가 기준.',
  h1='유류비 계산기',
  lead='내 차 연비와 길 구성(고속도로·일반도로)을 함께 따져 출퇴근 기름값과 걸리는 시간을 계산합니다.',
  body='<form class="checker calc-form" id="fuel-form" novalidate><div class="field-grid">' +
    field('fu-car', '1. 차종 (선택)', '<select id="fu-car"></select>') +
    field('fu-eng', '2. 엔진', '<select id="fu-eng" disabled></select>') +
    '</div><div class="field-grid" style="margin-top:18px">' +
    field('fu-dist', '3. 편도 거리', num_input('fu-dist', 'km', placeholder='예: 25', comma=False), '네이버·카카오 지도 길찾기에 나오는 거리를 넣으세요.') +
    field('fu-days', '한 달에 가는 날', num_input('fu-days', '일', value='22', comma=False)) +
    field('fu-toll', '편도 통행료 (선택)', num_input('fu-toll', '원'), '길찾기 화면에 함께 나옵니다.') +
    '</div><label class="check-line" style="margin-top:14px"><input type="checkbox" id="fu-round" checked><span>왕복으로 계산 (출근 + 퇴근)</span></label>' +
    '<div class="field" style="margin-top:18px"><label for="fu-hw">4. 고속도로·자동차전용도로 비율</label><div class="range-row"><input type="range" id="fu-hw" min="0" max="100" step="5" value="40"><output id="fu-hw-out" for="fu-hw"></output></div><span class="hint">고속도로에서는 연비가 좋아지고, 막히는 시내에서는 나빠집니다.</span></div>' +
    '<div class="field-grid" style="margin-top:18px">' +
    field('fu-type', '5. 연료', select('fu-type', [('gas', '휘발유'), ('diesel', '경유'), ('lpg', 'LPG')])) +
    field('fu-price', '연료 가격', num_input('fu-price', '원/L', value='1,854'), '휘발유 1,854원·경유 1,841원 (2026년 11월 넷째 주 전국 평균). LPG는 약 1,150원(최근 전국 평균 수준)이에요. 사는 곳 가격으로 바꾸면 더 정확해요.') +
    field('fu-eff', '복합 연비', num_input('fu-eff', 'km/L', placeholder='예: 12.6', comma=False), '차종을 고르면 공인 복합연비가 들어갑니다.') +
    '</div><details style="margin-top:14px"><summary style="font-weight:800;cursor:pointer;min-height:44px;display:flex;align-items:center">더 정확하게: 도로별 연비와 평균 속도 직접 넣기</summary><div class="field-grid" style="margin-top:12px">' +
    field('fu-eff-hw', '고속도로 연비', num_input('fu-eff-hw', 'km/L', comma=False), '비워 두면 복합연비 × 1.15로 계산') +
    field('fu-eff-city', '일반도로 연비', num_input('fu-eff-city', 'km/L', comma=False), '비워 두면 복합연비 × 0.88로 계산') +
    field('fu-v-hw', '고속도로 평균 속도', num_input('fu-v-hw', 'km/h', value='80', comma=False)) +
    field('fu-v-city', '일반도로 평균 속도', num_input('fu-v-city', 'km/h', value='30', comma=False), '출퇴근 정체를 생각해 30km/h로 잡았습니다.') +
    '</div></details>' + BTN + '<div class="calc-out" id="fu-out" aria-live="polite"></div></form>' +
    note('info', '<strong>출발지·도착지만 넣으면 자동으로 계산되나요?</strong> 지금은 지도 앱에서 확인한 거리를 넣는 방식입니다. 지도 회사의 길찾기 서비스는 광고가 붙는 사이트에서 쓰려면 별도 계약이 필요해, 준비가 되면 이 화면에 바로 붙이겠습니다.') +
    sources([
      ('연합뉴스(한민족센터 게재) — 11월 넷째 주 유가', 'https://www.koreancenter.or.kr/news/articleView.html?idxno=1446210', '휘발유 1,854.1원, 경유 1,841.1원'),
      ('오피넷 (한국석유공사)', 'https://www.opinet.co.kr', '오늘의 지역별 유가'),
    ]),
  faq=[('도로별 연비는 어떻게 정했나요?', '차종 제원표의 공인 복합연비를 바탕으로 고속도로는 15% 좋게, 일반도로는 12% 나쁘게 잡은 대략값입니다. 계기판 연비를 알면 직접 넣는 것이 가장 정확합니다.'),
       ('한 달 비용에 통행료도 들어가나요?', '네. 편도 통행료를 넣으면 왕복 여부에 맞춰 한 번 비용과 한 달 비용에 함께 더합니다.')],
))

# ---------------------------------------------------------------- 전비
PAGES.append(dict(
  slug='ev-efficiency',
  title='전기차 전비 계산기 | 내연기관으로 치면 연비 몇 km/L? 충전비 비교 | 카스펙북',
  desc='달린 거리와 충전량으로 전기차 전비(km/kWh)를 구하고, 같은 거리를 휘발유·경유차로 달릴 때 기름값과 비교합니다. 전기차를 내연기관 연비로 환산한 값도 보여 줍니다.',
  h1='전비 계산과 연료비 비교',
  lead='내 전기차 전비를 구하고, 같은 돈으로 휘발유차라면 리터당 몇 km를 달리는 셈인지 바꿔 보여 줍니다.',
  body='<form class="checker calc-form" id="eff-form" novalidate>' +
    seg('ef-mode', '1. 전비를 어떻게 넣을까요?', [('direct', '전비를 알고 있어요'), ('measure', '달린 거리와 충전량으로 계산')]) +
    '<div id="ef-direct"><div class="field-grid" style="margin-top:18px">' +
    field('ef-car', '차종 (선택)', '<select id="ef-car"></select>') +
    field('ef-eng', '모델', '<select id="ef-eng" disabled></select>') +
    field('ef-eff', '전비', num_input('ef-eff', 'km/kWh', placeholder='예: 5.0', comma=False), '계기판 평균 전비나 공인 전비') +
    '</div></div><div id="ef-measure" hidden><div class="field-grid" style="margin-top:18px">' +
    field('ef-km', '달린 거리', num_input('ef-km', 'km', comma=False)) +
    field('ef-kwh', '충전한(쓴) 전기량', num_input('ef-kwh', 'kWh', comma=False), '충전 영수증이나 앱에 나옵니다.') +
    '</div></div><div class="field-grid" style="margin-top:18px">' +
    field('ef-unit', '2. 충전 단가', num_input('ef-unit', '원/kWh', value='300'), '집 충전은 싸고 고속도로 급속은 비쌉니다. 내 단가를 넣으세요.') +
    field('ef-month', '한 달 주행거리', num_input('ef-month', 'km', value='1,250'), '1년 15,000km면 한 달 1,250km') +
    '</div><h2 style="margin-top:22px;font-size:1.02rem">3. 비교할 내연기관차</h2><div class="field-grid">' +
    field('ef-ice-type', '연료', select('ef-ice-type', [('gas', '휘발유'), ('diesel', '경유'), ('lpg', 'LPG')])) +
    field('ef-ice-price', '연료 가격', num_input('ef-ice-price', '원/L', value='1,854')) +
    field('ef-ice-eff', '비교할 차 연비', num_input('ef-ice-eff', 'km/L', value='12', comma=False), '비슷한 크기의 휘발유차 복합연비') +
    '</div>' + BTN + '<div class="calc-out" id="ef-out" aria-live="polite"></div></form>' +
    '<h2>계산 방법</h2><ul><li>전비 = 달린 거리 ÷ 쓴 전기량</li><li>1km 충전비 = 충전 단가 ÷ 전비</li><li>내연기관으로 치면 연비 = (기름값 ÷ 충전 단가) × 전비 — 기름 1L 값으로 전기를 사서 달릴 수 있는 거리입니다.</li></ul>' +
    note('info', '겨울에는 히터 때문에 전비가 20~30% 떨어질 수 있습니다. 1년 평균을 보려면 계절마다 따로 계산해 보세요.') +
    sources([
      ('오피넷 (한국석유공사)', 'https://www.opinet.co.kr', '휘발유·경유 가격'),
      ('연합뉴스(한민족센터 게재) — 11월 넷째 주 유가', 'https://www.koreancenter.or.kr/news/articleView.html?idxno=1446210', '기본값 1,854원(휘발유)'),
    ]),
  faq=[('전비 5km/kWh면 좋은 편인가요?', '중형 전기 SUV 기준으로 보통 수준입니다. 소형 전기차는 6km/kWh 이상, 대형 SUV는 4km/kWh 안팎이 많습니다.'),
       ('충전 단가는 얼마로 넣어야 하나요?', '집 완속 충전, 아파트 공용 충전, 고속도로 급속 충전의 단가가 모두 다릅니다. 주로 쓰는 충전기의 단가를 넣으세요.')],
))
