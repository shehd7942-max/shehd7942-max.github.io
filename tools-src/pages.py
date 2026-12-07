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
CHECKED = '2026-12-05'
TOOLS = [  # (slug, 아이콘, 이름, 설명, 분류, 새것)
  ('car-tax','📅','자동차세 계산기','차종·연식으로 6월·12월 세금과 연납 할인','세금',False),
  ('acquisition-tax','🧾','취등록세 계산기','신차·중고차, 전기차·경차·다자녀 감면','세금',False),
  ('loan','💳','자동차 할부 계산기','선수금·기간·금리로 매달 내는 돈과 총 이자','차 살 때',True),
  ('ev-subsidy','⚡','전기차 보조금 계산기','국고·전환지원금·지자체 합산과 실제 차값','차 살 때',False),
  ('fuel-cost','⛽','유류비 계산기','고속도로 비율·시간까지 따진 출퇴근 기름값','타고 다닐 때',False),
  ('ev-efficiency','🔋','전비·연료비 비교','전기차를 휘발유 연비로 치면 얼마일까','타고 다닐 때',False),
  ('inspection','🔧','자동차 검사 시기 계산기','등록일로 정기검사 기간·D-day·과태료','일정 챙기기',True),
  ('license','🪪','운전면허 갱신 시기 계산기','생년월일로 갱신 기간, 65·75세 주기','일정 챙기기',True),
  ('used-car','💰','내 차 팔면 얼마? 중고차 시세 계산기','신차 가격·연식·주행거리로 예상 시세','차 팔 때',True),
]
def checked(src):
    return '<p class="checked-line">최종 확인 %s · 기준: %s</p>' % (CHECKED, src)
def related(slug):
    cards=''.join('<a class="tool-card" href="%s.html"><span class="tc-ico" aria-hidden="true">%s</span><strong>%s</strong><span>%s</span></a>'%(t[0],t[1],t[2],t[3]) for t in TOOLS if t[0]!=slug)
    return '<h2>다른 계산기도 써 보세요</h2><div class="tool-cards compact">'+cards+'</div>'


# ---------------------------------------------------------------- 계산기 모음
PAGES.append(dict(
  slug='index', extra_scripts=False,
  title='자동차 계산기 모음 %d종 - 자동차세·취등록세·할부·유류비·검사 시기 (2026) | 카스펙북' % len(TOOLS),
  desc='전기차 보조금, 취등록세, 자동차세, 출퇴근 유류비, 전기차 전비와 내연기관 비교를 한곳에서 계산하세요. 차종을 고르면 배기량과 연비가 자동으로 들어갑니다.',
  h1='자동차 계산기 모음 %d종' % len(TOOLS),
  lead='차 살 때, 탈 때 드는 돈을 한곳에서 계산하세요. 카스펙북에 있는 141개 차종은 고르기만 하면 배기량과 연비가 자동으로 들어갑니다.',
  body=(lambda: (lambda groups: '<nav class="cat-chips" aria-label="계산기 분류">'+''.join('<a href="#g%d">%s</a>'%(i,g) for i,g in enumerate(groups))+'</nav>'+''.join('<h2 id="g%d">%s</h2><div class="tool-cards">'%(i,g)+''.join('<a class="tool-card" href="%s.html"><span class="tc-ico" aria-hidden="true">%s</span><strong>%s%s</strong><span>%s</span><span class="tc-go">계산하러 가기 →</span></a>'%(t[0],t[1],t[2],' <em class="new-badge">NEW</em>' if t[5] else '',t[3]) for t in TOOLS if t[4]==g)+'</div>' for i,g in enumerate(groups)))(['차 살 때','차 팔 때','세금','타고 다닐 때','일정 챙기기']))() + note('info', '<strong>차량 번호로 조회는 왜 없나요?</strong> 차량 번호로 실제 고지된 세금을 보려면 본인 인증이 필요해 <a href="https://www.wetax.go.kr" target="_blank" rel="noopener">위택스</a>에서만 볼 수 있습니다. 카스펙북은 대신 차종과 연식을 고르면 같은 기준으로 계산해 드립니다.'),
))

# ---------------------------------------------------------------- 자동차세
PAGES.append(dict(
  slug='car-tax',
  title='자동차세 계산기 2026 | 차종·연식 고르면 6월·12월 세금과 연납 할인 | 카스펙북',
  desc='차종과 첫 등록 연도만 고르면 2026·2027년 자동차세를 계산합니다. 배기량별 세율, 차령 경감(최대 50%), 지방교육세, 6월·12월 납부액, 1월 연납 할인까지 한 번에 보여 줍니다.',
  h1='자동차세 계산기',
  lead='차종을 고르면 배기량이 자동으로 들어갑니다. 첫 등록 연도만 맞추면 올해 6월과 12월에 낼 돈이 나옵니다. (비영업용 승용차 기준)',
  body=checked('지방세법·지방세법 시행령') + '<form class="checker calc-form" id="tax-form" novalidate><div class="field-grid">' +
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
    ]) + related('car-tax'),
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
  body=checked('지방세법·지방세특례제한법, 행정안전부 개편안') + '<form class="checker calc-form" id="acq-form" novalidate><div class="field-grid">' +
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
    ]) + related('acquisition-tax'),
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
  body=checked('기후에너지환경부 2026년 보조금 지침') + '<form class="checker calc-form" id="ev-form" novalidate><div class="field-grid">' +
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
    '<div class="note note-info"><div class="note-body"><p><strong>2027년 바뀔 예정인 것 (아직 확정 전)</strong></p><ul style="margin:0 0 .6em;padding-left:1.2em"><li>보조금 100% 기준 5,300만 → 5,000만 원 미만</li><li>50% 구간 5,000만~8,000만 원</li><li>전기차 취득세 감면 한도 140만 → 70만 원</li><li>개소세 감면 한도 300만 → 200만 원</li></ul><p>세금 감면은 12월 국회 통과 뒤 확정, 차종별 보조금은 1월 공고 뒤 결정</p></div></div>' +
    sources([
      ('뉴스트리 — 2026 보조금 기준', 'https://www.newstree.kr/newsView/ntr202601020024', '가격 구간 100%·50%·0%, 최대 580만 원, 전환 시 680만 원'),
      ('시사프리즘 — 5,300만 원의 선', 'https://www.giprism.com/news/articleView.html?idxno=12616', '2027년 경계 5,000만·8,000만 원 계획, 전환지원금'),
      ('닷키프레스 — 2026 보조금 개편', 'https://dotkeypress.kr/drivertip/article/53712/', '소형 최대 530만 원, 전환지원금 조건'),
      ('토스뱅크 — 전기차 보조금 2027 달라지는 점', 'https://www.tossbank.com/articles/electric-car-2027', '2027년 보조금 구간, 취득세·개소세 감면 한도 축소 예정'),
      ('무공해차 통합누리집', 'https://ev.or.kr', '차종별 국고 보조금, 지자체 보조금과 남은 대수'),
    ]) + related('ev-subsidy'),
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
  body=checked('오피넷 2026년 11월 넷째 주 전국 평균') + note('info', '<strong>유류세 인하 2027년 1월 31일까지:</strong> 휘발유 15%, 경유·LPG(부탄) 25% 인하가 이어져요(리터당 휘발유 약 122원, 경유 약 145원 싸짐). 2월부터 기름값이 오를 수 있으니 그때 계산기를 다시 돌려 보세요.') + '<form class="checker calc-form" id="fuel-form" novalidate><div class="field-grid">' +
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
      ('대한민국 정책브리핑 — 유류세 인하 2개월 연장', 'https://www.korea.kr/news/policyNewsView.do?newsId=148975482', '2027년 1월 31일까지, 휘발유 15%·경유 25%'),
      ('연합뉴스(한민족센터 게재) — 11월 넷째 주 유가', 'https://www.koreancenter.or.kr/news/articleView.html?idxno=1446210', '휘발유 1,854.1원, 경유 1,841.1원'),
      ('오피넷 (한국석유공사)', 'https://www.opinet.co.kr', '오늘의 지역별 유가'),
    ]) + related('fuel-cost'),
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
  body=checked('오피넷 유가') + '<form class="checker calc-form" id="eff-form" novalidate>' +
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
    ]) + related('ev-efficiency'),
  faq=[('전비 5km/kWh면 좋은 편인가요?', '중형 전기 SUV 기준으로 보통 수준입니다. 소형 전기차는 6km/kWh 이상, 대형 SUV는 4km/kWh 안팎이 많습니다.'),
       ('충전 단가는 얼마로 넣어야 하나요?', '집 완속 충전, 아파트 공용 충전, 고속도로 급속 충전의 단가가 모두 다릅니다. 주로 쓰는 충전기의 단가를 넣으세요.')],
))

# ---------------------------------------------------------------- 할부
PAGES.append(dict(
  slug='loan',
  title='자동차 할부 계산기 2026 | 선수금·기간·금리로 월 납입금과 총 이자 | 카스펙북',
  desc='차량 가격, 선수금, 할부 기간, 금리만 넣으면 매달 내는 돈과 총 이자를 계산합니다. 원리금균등·원금균등·유예(잔존가) 할부를 비교하고 월별 상환표도 볼 수 있습니다.',
  h1='자동차 할부 계산기',
  lead='차값에서 선수금을 빼고 남은 돈을 몇 개월, 몇 %로 나눠 내면 매달 얼마인지 계산합니다.',
  body=checked('원리금균등·원금균등 상환 공식') + '<form class="checker calc-form" id="loan-form" novalidate><div class="field-grid">' +
    field('ln-price', '1. 차량 가격', num_input('ln-price', '만원', placeholder='예: 3,500'), '옵션·할인을 반영한 최종 차값') +
    field('ln-down', '2. 선수금 (먼저 내는 돈)', num_input('ln-down', '만원', value='0'), '없으면 0') +
    field('ln-months', '3. 할부 기간', num_input('ln-months', '개월', value='36', comma=False), '보통 36·48·60개월') +
    field('ln-rate', '4. 연 금리', num_input('ln-rate', '%', value='5.5', comma=False), '견적서·캐피탈 안내의 연 이율 (무이자면 0)') +
    '</div><div style="margin-top:18px">' +
    seg('ln-type', '5. 갚는 방식', [('equal', '매달 같은 금액 (원리금균등)'), ('equal-principal', '원금을 똑같이 (원금균등)'), ('balloon', '마지막에 몰아서 (유예 할부)')]) +
    '</div><div id="ln-balloon-wrap" class="field-grid" style="margin-top:14px">' +
    field('ln-balloon', '마지막에 낼 비율 (유예금)', num_input('ln-balloon', '%', value='30', comma=False), '빌린 돈의 몇 %를 마지막 달에 낼지') +
    '</div>' + BTN + '<div class="calc-out" id="ln-out" aria-live="polite"></div></form>' +
    '<h2>갚는 방식 쉽게 비교</h2><table class="out-table"><tr><th scope="row">원리금균등<small>대부분의 자동차 할부</small></th><td>매달 같은 금액</td></tr><tr><th scope="row">원금균등<small>처음에 많이, 갈수록 적게</small></th><td>총 이자가 가장 적음</td></tr><tr><th scope="row">유예(잔존가) 할부<small>마지막 달에 큰 금액</small></th><td>월 부담은 작고 총 이자는 큼</td></tr></table>' +
    note('info', '금리는 신용점수, 선수금 비율, 할부 기간, 판매사 프로모션에 따라 달라집니다. 실제 금리는 판매처나 캐피탈 견적서로 확인하세요. 등록할 때 내는 <a href="acquisition-tax.html">취등록세</a>는 따로 계산해 보세요.') +
    sources([
      ('금융감독원 금융상품통합비교공시', 'https://finlife.fss.or.kr', '금융회사별 대출 금리 비교'),
    ]) + related('loan'),
  faq=[('선수금을 많이 내면 얼마나 아끼나요?', '빌리는 돈이 줄어드는 만큼 이자도 줄어듭니다. 계산기에서 선수금만 바꿔 총 이자를 비교해 보세요.'),
       ('유예 할부는 어떤 경우에 쓰나요?', '매달 부담을 줄이고 마지막에 차를 팔거나 다시 할부로 갈아탈 계획일 때 씁니다. 마지막 달에 큰돈이 필요하고 총 이자가 늘어난다는 점을 꼭 생각하세요.'),
       ('무이자 할부도 계산되나요?', '금리에 0을 넣으면 됩니다. 이 경우 빌린 돈을 개월 수로 나눈 금액이 매달 내는 돈입니다.')],
))

# ---------------------------------------------------------------- 검사 시기
PAGES.append(dict(
  slug='inspection',
  title='자동차 검사 시기 계산기 2026 | 정기검사 기간·D-day·과태료 계산 | 카스펙북',
  desc='처음 등록한 날짜나 검사 유효기간 만료일로 자동차 정기검사 받을 기간과 남은 날짜, 늦었을 때 과태료를 계산합니다. 만료일 90일 전부터 31일 후까지 검사할 수 있습니다.',
  h1='자동차 검사 시기 계산기',
  lead='새 차는 처음 등록하고 4년 뒤 첫 검사, 그다음부터는 2년마다 검사받습니다. 날짜만 넣으면 검사 기간과 남은 날을 알려 드립니다. (비영업용 승용차 기준)',
  body=checked('자동차관리법 시행규칙, 찾기쉬운 생활법령정보') + '<form class="checker calc-form" id="insp-form" novalidate>' +
    seg('in-mode', '1. 무엇을 알고 있나요?', [('reg', '처음 등록한 날짜'), ('exp', '검사 유효기간 만료일')]) +
    '<div class="field-grid" style="margin-top:18px"><div id="in-reg-wrap">' + field('in-reg', '처음 등록한 날짜 (최초 등록일)', '<input id="in-reg" type="date" min="1990-01-01" max="2030-12-31">', '자동차등록증 ⑥ 최초등록일') + '</div>' +
    '<div id="in-exp-wrap">' + field('in-exp', '검사 유효기간 만료일', '<input id="in-exp" type="date" min="2000-01-01" max="2035-12-31">', '자동차등록증 뒷면 검사 기록 맨 아래 날짜') + '</div></div>' +
    BTN + '<div class="calc-out" id="in-out" aria-live="polite"></div></form>' +
    '<h2>검사 주기와 과태료</h2><table class="out-table"><tr><th scope="row">새 차 첫 검사<small>비영업용 승용</small></th><td>등록 후 4년</td></tr><tr><th scope="row">그다음부터</th><td>2년마다</td></tr><tr><th scope="row">검사받을 수 있는 기간</th><td>만료일 90일 전 ~ 31일 후</td></tr><tr><th scope="row">늦은 지 30일 이내</th><td>과태료 4만 원</td></tr><tr><th scope="row">31일째부터</th><td>3일마다 2만 원 더</td></tr><tr><th scope="row">115일 이상</th><td>60만 원</td></tr></table>' +
    note('warn', '사는 지역과 연료에 따라 배출가스 검사가 더해진 <strong>종합검사</strong> 대상일 수 있습니다. 정확한 만료일과 검사 종류는 자동차등록증이나 TS 사이버검사소에서 확인하세요. 영업용·승합·화물차는 주기가 다릅니다.') +
    sources([
      ('찾기쉬운 생활법령정보 — 정기검사 대상과 주기', 'https://www.easylaw.go.kr/CSA/template/hwp/csm/675/2-2-1-30/parsed/content.view.html', '만료일 전 90일 ~ 후 31일'),
      ('찾기쉬운 생활법령정보 — 정기검사 과태료', 'https://www.easylaw.go.kr/CSA/template/hwp/csm/1454/2-2-1-12/parsed/content.view.html', '4만 원부터 최대 60만 원'),
      ('경주시 — 검사 유효기간표', 'https://gyeongju.go.kr/open_content/ko/page.do?mnu_uid=231', '비영업용 승용 2년, 신차 4년'),
      ('TS 사이버검사소', 'https://www.cyberts.kr', '검사 예약과 내 차 검사일 조회'),
    ]) + related('inspection'),
  faq=[('만료일이 지났는데 바로 과태료가 나오나요?', '아니요. 만료일 뒤 31일까지는 검사 기간이라 과태료가 없습니다. 그 뒤부터 과태료가 붙습니다.'),
       ('일찍 받으면 다음 검사도 당겨지나요?', '검사 기간 안에 받으면 원래 만료일에 받은 것으로 봐서 다음 만료일은 그대로 2년 뒤입니다.'),
       ('전기차도 검사를 받나요?', '네. 전기차도 같은 주기로 정기검사를 받습니다. 배출가스 검사는 없습니다.')],
))

# ---------------------------------------------------------------- 면허 갱신
PAGES.append(dict(
  slug='license',
  title='운전면허 갱신 시기 계산기 2026 | 적성검사 기간, 65세·75세 주기 | 카스펙북',
  desc='생년월일과 마지막 갱신일만 넣으면 운전면허 갱신(적성검사) 기간을 계산합니다. 2026년부터 바뀐 생일 앞뒤 6개월 기준, 65세 이상 5년·75세 이상 3년 주기를 반영했습니다.',
  h1='운전면허 갱신 시기 계산기',
  lead='2026년부터 운전면허 갱신 기간은 "갱신하는 해 생일 앞뒤 6개월"로 바뀌었습니다. 생년월일과 마지막 갱신일만 넣으세요.',
  body=checked('도로교통법 제87조, 경찰청 2026년 달라지는 도로교통법령') + '<form class="checker calc-form" id="lic-form" novalidate><div class="field-grid">' +
    field('li-birth', '1. 생년월일', '<input id="li-birth" type="date" min="1920-01-01" max="2010-12-31" value="1965-01-01">') +
    field('li-base', '2. 마지막 갱신일 (처음이면 면허 합격일)', '<input id="li-base" type="date" min="1990-01-01" max="2030-12-31">', '면허증 앞면 발급일') +
    '</div><div style="margin-top:18px">' + seg('li-kind', '3. 면허 종류', [('1', '1종 (보통·대형)'), ('2', '2종 (보통·소형)')]) + '</div>' +
    BTN + '<div class="calc-out" id="li-out" aria-live="polite"></div></form>' +
    '<h2>나이별 갱신 주기</h2><table class="out-table"><tr><th scope="row">65세 미만</th><td>10년마다</td></tr><tr><th scope="row">65세 ~ 74세</th><td>5년마다</td></tr><tr><th scope="row">75세 이상</th><td>3년마다 + 교통안전교육</td></tr><tr><th scope="row">갱신 기간</th><td>그해 생일 앞뒤 6개월</td></tr></table>' +
    '<p>나이는 마지막 갱신일(처음이면 합격일) 기준입니다. 2종 면허도 70세 이상이면 신체검사가 들어간 적성검사를 받아야 합니다.</p>' +
    note('info', '정확한 갱신 기간은 면허증 뒷면이나 <a href="https://www.safedriving.or.kr" target="_blank" rel="noopener">도로교통공단 안전운전 통합민원</a>에서 본인 인증 후 확인할 수 있습니다. 2025년 이전에 갱신 대상이었던 분은 종전 기간이 적용될 수 있어요.') +
    sources([
      ('찾기쉬운 생활법령정보 — 정기적성검사 대상', 'https://www.easylaw.go.kr/CSA/template/hwp/csm/668/3-2-1-22/parsed/content.view.html', '10년·5년·3년 주기, 생일 앞뒤 6개월'),
      ('경찰청 — 2026년 달라지는 도로교통법령', 'https://jincci.korcham.net/file/dext5uploaddata/2026/[경찰청] 2026년 달라지는 도로교통법령.pdf', '갱신 기간을 생일 기준으로 변경'),
      ('쿠키뉴스 — 고령 운전자 적성검사 안내', 'https://www.kukinews.com/article/view/kuk202602010037', '70세 이상 2종 적성검사'),
    ]) + related('license'),
  faq=[('기간을 넘기면 어떻게 되나요?', '1종 적성검사는 과태료 3만 원, 2종 갱신은 2만 원입니다. 적성검사 기간을 1년 넘게 넘기면 면허가 취소될 수 있습니다.'),
       ('온라인으로도 갱신할 수 있나요?', '도로교통공단 안전운전 통합민원에서 온라인 신청이 됩니다. 75세 이상처럼 교육이 필요한 경우는 제한될 수 있습니다.'),
       ('부모님 면허 갱신 시기도 확인할 수 있나요?', '부모님 생년월일과 면허증 발급일을 넣으면 됩니다. 65세가 넘었다면 주기가 5년으로 짧아졌을 수 있어요.')],
))

# ---------------------------------------------------------------- 중고차 예상 시세
PAGES.append(dict(
  slug='used-car',
  title='내 차 팔면 얼마? 중고차 시세 계산기 2026 | 연식·주행거리 감가 계산 | 카스펙북',
  desc='신차 가격, 처음 등록한 연도, 주행거리, 사고 여부만 넣으면 내 차의 중고차 예상 시세와 감가율을 계산합니다. 차량번호로 실제 거래 평균가를 보는 자동차365 연결도 안내합니다.',
  h1='내 차 팔면 얼마? 중고차 시세 계산기',
  lead='차를 팔기 전에 대략 얼마쯤인지 먼저 알아 두면 헐값에 넘기지 않을 수 있어요. 신차 가격과 연식, 주행거리만 넣으면 평균 감가율로 예상 시세를 계산합니다.',
  body=checked('중고차 연식별 평균 잔존가치율(공개 자료), 국토교통부 자동차365') + '<form class="checker calc-form" id="uc-form" novalidate>' +
    '<div class="field-grid">' +
    field('uc-car', '1. 차종 (선택하면 연식·수입차 여부가 자동으로 들어가요)', '<select id="uc-car"><option value="">차종 고르기 (안 골라도 돼요)</option></select>') +
    field('uc-price', '2. 신차 가격 (살 때 차값)', num_input('uc-price', '만 원', '3,000'), '옵션 포함 출고가. 모르면 비슷한 트림 가격을 넣으세요') +
    field('uc-year', '3. 처음 등록한 연도', select('uc-year', [(str(y), '%d년' % y) for y in range(2026, 2004, -1)], '2021'), '자동차등록증 ⑥ 최초등록일') +
    field('uc-km', '4. 지금 주행거리', num_input('uc-km', 'km', '60,000'), '계기판 총 주행거리(ODO)') +
    '</div><div style="margin-top:18px">' +
    seg('uc-size', '5. 차 크기', [('mid', '중형·SUV'), ('small', '소형·준중형'), ('mini', '경차'), ('large', '대형·수입차')]) +
    '</div><div style="margin-top:18px">' +
    seg('uc-fuel', '6. 연료', [('ice', '휘발유·경유·LPG'), ('hev', '하이브리드'), ('ev', '전기차')]) +
    '</div><div style="margin-top:18px">' +
    seg('uc-acc', '7. 사고 이력', [('none', '없음'), ('minor', '단순 교환·판금'), ('major', '뼈대(골격)까지 수리')]) +
    '</div>' + BTN + '<div class="calc-out" id="uc-out" aria-live="polite"></div></form>' +
    '<h2>연식별 평균 잔존가치 (중형차 기준)</h2><table class="out-table"><tr><th scope="row">1년 탄 차</th><td>신차값의 약 82%</td></tr><tr><th scope="row">3년 탄 차</th><td>약 65%</td></tr><tr><th scope="row">5년 탄 차</th><td>약 56%</td></tr><tr><th scope="row">10년 넘은 차</th><td>해마다 약 3%씩 더 내려가요</td></tr></table>' +
    '<p>차 크기에 따라 다릅니다. 5년 뒤 잔존가치는 경차가 약 55%로 가장 높고, 대형·수입차는 38~40% 정도로 낮은 편이에요. 1년에 1만 5천 km보다 많이 탔다면 1만 km마다 5~10%쯤 더 내려가고, 사고 수리 이력은 범위에 따라 10~30% 내려갑니다.</p>' +
    '<h2>차량번호로 실제 시세 확인하기</h2>' +
    '<p>카스펙북 계산은 평균 감가율로 계산한 <strong>예상값</strong>이에요. 내 차의 실제 거래 가격은 아래에서 차량번호로 확인할 수 있습니다.</p>' +
    '<ul class="src-list"><li><a href="https://www.car365.go.kr" target="_blank" rel="noopener">국토교통부 자동차365</a> — 차량번호를 넣으면 같은 차종의 지난 1년 실제 거래 평균가를 볼 수 있어요 (무료, 정부 운영)</li>' +
    '<li><a href="https://www.carhistory.or.kr" target="_blank" rel="noopener">보험개발원 카히스토리</a> — 차량번호로 사고·수리 이력 조회 (일부 유료)</li>' +
    '<li><a href="https://www.kbchachacha.com" target="_blank" rel="noopener">KB차차차</a>, <a href="https://www.encar.com" target="_blank" rel="noopener">엔카</a>, <a href="https://www.heydealer.com" target="_blank" rel="noopener">헤이딜러</a> — 차량번호로 시세 조회·여러 딜러 견적 비교</li></ul>' +
    note('info', '<strong>차량번호만 넣으면 바로 시세가 나오게 할 수는 없나요?</strong> 차량번호로 보는 차량 정보와 실제 거래가는 정부·업체가 본인 인증을 거쳐서만 보여 주는 정보라, 카스펙북이 직접 가져올 수 없어요. 대신 위 사이트에서 무료로 확인할 수 있습니다.') +
    note('warn', '옵션, 색상, 지역, 계절, 인기 차종 여부에 따라 실제 시세는 계산값과 꽤 다를 수 있어요. 딜러가 사 주는 값(매입가)은 시세보다 낮은 경우가 많으니, 팔 때는 여러 곳에서 견적을 받아 비교하세요.') +
    sources([
      ('글래스월렛 — 자동차 연식별 감가율', 'https://glasswallet.com/calculate/car-depreciation/depreciation-by-year', '1년 82%, 3년 65%, 5년 56%, 10년 뒤 해마다 3%'),
      ('글래스월렛 — 차종별 감가율 비교', 'https://glasswallet.com/calculate/car-depreciation/by-vehicle-type/', '5년 잔존가치 경차 55%, 대형·수입 38~40%'),
      ('글래스월렛 — 중고차 적정가격 판단법', 'https://glasswallet.com/calculate/car-depreciation/used-car-pricing', '주행거리·사고 이력 보정'),
      ('이어카 — 감가에 영향을 주는 요소', 'https://www.eacar.co.kr/article/223820849107', '연 1만 5천 km 기준'),
      ('뉴시스 — 차량번호로 중고차 평균가격 조회 서비스', 'https://mobile.newsis.com/view/NISX20210721_0001521492', '국토부·교통안전공단'),
    ]) + related('used-car'),
  faq=[('계산 결과가 실제 시세와 같나요?', '아니요. 평균 감가율로 계산한 예상값이에요. 실제 시세는 옵션·색상·상태에 따라 달라지니 자동차365나 시세 사이트에서 차량번호로 꼭 확인하세요.'),
       ('언제 파는 게 가장 유리한가요?', '감가는 처음 1~3년에 가장 크고, 그 뒤로는 줄어듭니다. 5년이 넘으면 오래된 차로 보는 경우가 많아 3~5년 사이에 파는 분이 많아요.'),
       ('차량번호로 시세를 볼 수 있나요?', '국토교통부 자동차365에서 차량번호를 넣으면 같은 차종의 지난 1년 실제 거래 평균가를 무료로 볼 수 있어요.')],
))
