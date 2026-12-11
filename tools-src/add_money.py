# 차종 페이지에 '연비·유류비·자동차세·중고 시세' 칸을 넣는다 (다시 돌려도 안전)
import json, re, glob, math, subprocess

db = json.loads(subprocess.check_output(['node', '-e',
    'global.window={};require("./js/car-db.js");process.stdout.write(JSON.stringify(window.CAR_DB))']))
DB = {c['s']: c for c in db}

PRICE = {'gas': 1854, 'diesel': 1841, 'lpg': 1150, 'hev': 1854, 'phev': 1854}
FNAME = {'gas': '휘발유', 'diesel': '경유', 'lpg': 'LPG', 'hev': '휘발유', 'phev': '휘발유'}
BASE = [1, .82, .72, .65, .60, .56, .53, .50, .47, .445, .42]
FIVE = {'mini': .55, 'small': .52, 'mid': .48, 'large': .39}
IMPORT = {'벤츠', 'BMW', '테슬라', '아우디'}
MARK = '<!--money-->'


def won(n):
    return f'{int(n):,}원'


def manwon(n):
    return f'약 {round(n / 10000):,}만 원'


def tax(cc, age):
    rate = 80 if cc <= 1000 else (140 if cc <= 1600 else 200)
    red = min(50, (age - 2) * 5) if age >= 3 else 0
    base = math.floor(cc * rate * (1 - red / 100) / 10) * 10
    return base + math.floor(base * 0.3 / 10) * 10


def keep(age, size, fuel):
    k = (1 - FIVE[size]) / (1 - BASE[5])
    if fuel in ('ev', 'h2'):
        k *= 1.15
    elif fuel in ('hev', 'phev'):
        k *= 0.92
    b = BASE[age] if age <= 10 else BASE[10] * .97 ** (age - 10)
    return max(.05, 1 - (1 - b) * k)


def section(c):
    n, s = c['name'], c['s']
    engs, seen = [], set()
    for e in c['e']:
        if e['n'] in seen:
            continue
        seen.add(e['n'])
        engs.append(e)
    tbl = '<div class="table-wrap"><table class="spec"><caption>{}</caption><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>'
    out = [f'<h2 id="cc-title" style="margin:0;font-size:1.1rem">{n} 연비·유류비·자동차세·중고 시세</h2>',
           f'<p style="margin:6px 0 12px;color:var(--ink-soft)">{n} 탈 때 드는 돈을 한눈에 정리했어요. 내 조건으로 정확히 따져 보려면 아래 계산기 버튼을 누르세요.</p>']

    # 1) 연비·기름값
    rows = []
    for e in engs:
        if e['f'] in ('ev', 'h2'):
            continue
        if e.get('eff'):
            m = 1000 / e['eff'] * PRICE[e['f']]
            rows.append(f'<tr><th scope="row">{e["n"]}</th><td data-label="공인 복합연비">{e["eff"]:.1f}km/L</td><td data-label="한 달 유류비">{manwon(m)}</td></tr>')
    if rows:
        out.append(tbl.format(f'{n} 연비와 한 달 기름값 (한 달 1,000km 기준)',
                              '<th>엔진</th><th>공인 복합연비</th><th>한 달 유류비</th>', ''.join(rows)))
        out.append('<p class="sec-sub">기름값 기준: 휘발유 1,854원·경유 1,841원(2026년 11월 넷째 주 전국 평균), LPG 약 1,150원. 유류세 인하는 2027년 1월 31일까지예요.' + (' 표에 없는 엔진은 계기판 연비를 <a href="../tools/fuel-cost.html?car=' + s + '">유류비 계산기</a>에 넣으면 바로 계산돼요.' if any(e['f'] not in ('ev', 'h2') and not e.get('eff') for e in engs) else '') + '</p>')
    elif any(e['f'] not in ('ev', 'h2') for e in engs):
        out.append(f'<p class="sec-sub">한 달 기름값은 <a href="../tools/fuel-cost.html?car={s}">유류비 계산기</a>에 계기판 연비와 출퇴근 거리를 넣으면 바로 나와요. 휘발유 1,854원·경유 1,841원(2026년 11월 넷째 주 전국 평균) 기준으로 계산해요.</p>')
    if any(e['f'] in ('ev', 'h2') for e in engs):
        out.append('<p class="sec-sub">전기·수소 모델의 충전비는 <a href="../tools/ev-efficiency.html">전비·연료비 비교</a>에서 휘발유 차와 견줘 볼 수 있어요.</p>')

    # 2) 자동차세
    rows = []
    for e in engs:
        if e['f'] in ('ev', 'h2'):
            rows.append(f'<tr><th scope="row">{e["n"]}</th><td data-label="1~2년차">{won(130000)}</td><td data-label="6년차">{won(130000)}</td><td data-label="12년차 이후">{won(130000)}</td></tr>')
        elif e.get('cc'):
            rows.append(f'<tr><th scope="row">{e["n"]} ({e["cc"]:,}cc)</th><td data-label="1~2년차">{won(tax(e["cc"], 1))}</td><td data-label="6년차">{won(tax(e["cc"], 6))}</td><td data-label="12년차 이후">{won(tax(e["cc"], 12))}</td></tr>')
    if rows:
        out.append(tbl.format(f'{n} 1년 자동차세 (지방교육세 포함)',
                              '<th>엔진</th><th>1~2년차</th><th>6년차</th><th>12년차 이후</th>', ''.join(rows)))
        out.append('<p class="sec-sub">비영업용 승용차 기준. 3년차부터 해마다 5%씩, 최대 50%까지 줄어요. 1월에 1년치를 미리 내면(연납) 약 4.6% 더 아낄 수 있어요.</p>')

    # 3) 중고 시세
    e0 = c['e'][0]
    cc = e0.get('cc') or 0
    if c['mk'] in IMPORT:
        size = 'large'
    elif cc:
        size = 'mini' if cc < 1000 else ('small' if cc < 1700 else ('large' if cc >= 3000 else 'mid'))
    else:
        size = 'mid'
    cells = ''.join(f'<td data-label="{a}년 뒤">{round(keep(a, size, e0["f"]) * 100)}%</td>' for a in (3, 5, 7, 10))
    out.append(tbl.format(f'{n} 중고 시세 (신차 가격 대비 남는 값)',
                          '<th></th><th>3년</th><th>5년</th><th>7년</th><th>10년</th>',
                          f'<tr><th scope="row">예상 잔존가치</th>{cells}</tr>'))
    out.append('<p class="sec-sub">중고차 평균 감가율로 낸 대략값이에요. 1년에 1만 5천km보다 많이 탔거나 사고가 있으면 더 낮아져요. 신차 가격·주행거리를 넣으면 금액으로 계산해 드려요.</p>')
    return MARK + ''.join(out) + MARK


DESC_ADD = ' 연비·한 달 유류비(기름값)·자동차세·중고 시세도 함께 담았습니다.'
n = 0
for f in sorted(glob.glob('cars/*.html')):
    slug = f[5:-5]
    c = DB.get(slug)
    if not c:
        print('no db', slug)
        continue
    s = open(f, encoding='utf-8').read()
    if MARK in s:
        s = re.sub(re.escape(MARK) + '.*?' + re.escape(MARK), lambda m: section(c), s, flags=re.S)
    else:
        s2 = re.sub(r'<h2 id="cc-title"[^>]*>.*?</h2><p[^>]*>차종이 미리 골라진 상태로 계산기가 열립니다\.</p>',
                    lambda m: section(c), s, count=1, flags=re.S)
        if s2 == s:
            print('no anchor', slug)
            continue
        s = s2
        s = s.replace('<div class="car-calc-links">', '<p style="margin:14px 0 0;font-weight:800">계산기로 직접 따져 보기 (차종이 미리 골라져 있어요)</p><div class="car-calc-links">', 1)
        for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            s = re.sub(r'(<meta ' + attr + r' content=")([^"]*)(")',
                       lambda m: m.group(1) + (m.group(2) if '유류비' in m.group(2) else m.group(2) + DESC_ADD) + m.group(3), s, count=1)
    open(f, 'w', encoding='utf-8').write(s)
    n += 1
print('pages', n)
