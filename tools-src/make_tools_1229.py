"""내 차 소모품 카드 + 경고등 찾기 페이지 생성. 카드 숫자는 차종 페이지 표에서 읽는다(차종 값이 바뀌면 다시 실행)."""
import re,json,html
tx=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('<svg.*?</svg>','',x,flags=re.S)))).strip()
DB=json.loads(re.search(r'\[.*\]',open('js/car-db.js',encoding='utf8').read(),re.S)[0])
calc=json.loads(re.search(r'id="calc-data">(.*?)</script>',open('replacement-check.html',encoding='utf8').read(),re.S)[1])
def table(t,key):
    for m in re.findall(r'<table.*?</table>',t,re.S):
        c=re.search(r'<caption>(.*?)</caption>',m,re.S)
        if c and key in tx(c[1]) and '비교' not in c[1]: return m
    return ''
out={}
for c in DB:
    t=open(f"cars/{c['s']}.html",encoding='utf8').read(); d={'n':c['name'],'mk':c['mk'],'y':c['g'].split(' · ')[-1]}
    d['oil']=[[tx(a),tx(b),tx(v)] for a,b,v in re.findall(r'<tr><th scope="row">(.*?)</th><td data-label="용량">(.*?)</td><td[^>]*>(.*?)</td>',table(t,'엔진오일 ('),re.S)]
    m=re.search(r'<a class="sum-card" href="#wiper">.*?</a>',t,re.S); w=re.search(r'(\d{3})\s*·\s*(\d{3})',tx(m[0])) if m else None
    d['w']=[int(w[1]),int(w[2])] if w else None
    d['t']=[[tx(a),tx(f),tx(r)] for a,f,r in re.findall(r'<tr><th scope="row">(.*?)</th><td[^>]*>(.*?)</td><td[^>]*>(.*?)</td>',table(t,'권장 공기압'),re.S)]
    p=re.search(r'순정 부품번호.*?</th>\s*<td[^>]*>(.*?)</td>',table(t,'에어컨 필터'),re.S); d['f']=tx(p[1]) if p else ''
    d['ev']=c['e'][0]['f'] in('ev','h2'); k=calc.get(c['s']) or {}; d['km']=k.get('oilKm') if not d['ev'] else None
    out[c['s']]=d
json.dump(out,open('data/my-card.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('차종',len(out),'오일',sum(bool(x['oil']) for x in out.values()),'와이퍼',sum(bool(x['w']) for x in out.values()),'공기압',sum(bool(x['t']) for x in out.values()))
tpl=open('tools/ev-efficiency.html',encoding='utf8').read()
esc=lambda s:html.escape(s,quote=True)
def page(slug,title,desc,h1,lead,body,faq,script,D='2026-12-29'):
    assert len(title)<=40 and len(desc)<=80,(slug,len(title),len(desc))
    t=tpl.replace('tools/ev-efficiency.html','tools/'+slug+'.html')
    t=re.sub('<title>.*?</title>','<title>'+esc(title)+'</title>',t); t=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+esc(desc),t)
    t=re.sub(r'(og:title" content=")[^"]*',lambda m:m[1]+esc(title),t); t=re.sub(r'(og:description" content=")[^"]*',lambda m:m[1]+esc(desc),t)
    ld={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':tx(a)}} for q,a in faq]}
    t=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m:'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script>',t,flags=re.S,count=1)
    f='<h2>자주 묻는 질문</h2><dl class="faq">'+''.join(f'<dt>{q}</dt><dd>{a}</dd>' for q,a in faq)+'</dl>'
    main=f'<div class="tool-main"><p class="crumb"><a href="/">홈</a> <span class="crumb-sep" aria-hidden="true">›</span> <a href="index.html">자동차 계산기</a> <span class="crumb-sep" aria-hidden="true">›</span> <span class="crumb-now">{h1}</span></p><h1>{h1}</h1><p class="tool-lead">{lead}</p><p class="checked-line">최종 확인 {D} · 카스펙북</p>{body}{f}</div></div></main>'
    t=re.sub(r'<div class="tool-main">.*?</main>',lambda _:main,t,flags=re.S)
    t=t.replace(' aria-current="page"','').replace('<script src="../js/car-db.js?v=20"></script>\n<script src="../js/tools.js?v=24"></script>',script)
    open(f'tools/{slug}.html','w',encoding='utf8').write(t); print(slug,len(re.sub(r'\s','',tx(main))))
# ---------- 내 차 카드
css='<style>.mc{background:#fff;border:2px solid var(--brand);border-radius:18px;padding:20px;margin:18px 0}.mc h2{margin:0 0 4px;font-size:1.4rem}.mc dl{margin:14px 0 0}.mc dt{font-weight:700;color:var(--ink-soft);font-size:.92rem;margin-top:12px}.mc dd{margin:2px 0 0;font-weight:800;font-size:1.15rem;line-height:1.5}.mc small{display:block;font-weight:400;font-size:.9rem;color:var(--ink-soft)}.mc-btn{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}@media print{body *{visibility:hidden}.mc,.mc *{visibility:visible}.mc{position:absolute;left:0;top:0;width:100%}}</style>'
opt=''
g={}
for c in DB: g.setdefault(c['mk'],[]).append(c)
for mk,L in g.items(): opt+=f'<optgroup label="{mk}">'+''.join(f'<option value="{c["s"]}">{esc(c["name"])} ({c["g"].split(" · ")[-1]})</option>' for c in L)+'</optgroup>'
body=css+f'''<form class="checker" id="mc-form"><div class="field-grid"><div class="field"><label for="mc-car">1. 내 차</label><select id="mc-car"><option value="">차종을 고르세요</option>{opt}</select></div><div class="field" id="mc-engw"><label for="mc-eng">2. 엔진</label><select id="mc-eng" disabled><option value="">먼저 차종을 고르세요</option></select></div><div class="field"><label for="mc-tire">3. 타이어 크기</label><select id="mc-tire" disabled><option value="">먼저 차종을 고르세요</option></select><span class="hint">타이어 옆면에 적힌 숫자입니다. 예: 215/55R17</span></div><div class="field" id="mc-kmw"><label for="mc-km">4. 마지막 오일 교환 때 주행거리 (선택)</label><span class="unit"><input id="mc-km" type="text" inputmode="numeric" autocomplete="off" placeholder="예: 42,000"><b>km</b></span><span class="hint">넣으면 다음 교환할 km를 카드에 적어 드립니다.</span></div></div></form>
<div id="mc-out" aria-live="polite"><p class="note">차종을 고르면 여기에 카드가 나옵니다.</p></div>
<h2>이럴 때 쓰세요</h2><ul><li><strong>마트에서 오일이나 와이퍼를 살 때:</strong> 진열대 앞에서 검색할 필요 없이 카드만 보면 됩니다. 오일은 4L 통과 1L 통을 몇 개 사야 하는지까지 적혀 있습니다.</li><li><strong>정비소에 맡길 때:</strong> 카드를 보여 주고 “이 양과 점도가 맞나요?”라고 물어보세요. 엔진을 잘못 알고 있던 경우를 미리 걸러낼 수 있습니다.</li><li><strong>부모님 차를 챙길 때:</strong> 그림으로 저장해 가족 대화방에 올리거나 종이로 뽑아 글로브박스에 넣어 두세요.</li><li><strong>셀프 주유소에서 공기를 넣을 때:</strong> 앞바퀴와 뒷바퀴 숫자가 다른 차도 헷갈리지 않습니다.</li></ul>
<h2>카드 숫자는 어디서 왔나요?</h2><p>카스펙북 차종 페이지 146개에 정리한 값을 그대로 가져옵니다. 자료를 찾지 못한 칸은 짐작해서 채우지 않고 “직접 확인”이라고 적습니다. 차종마다 무엇을 보고 적었는지는 카드 아래 ‘자세히 보기’로 들어가면 맨 아래에 있습니다.</p><p>4L 통 개수는 교환량을 넘지 않게 부족한 만큼 올림해서 계산합니다. 예를 들어 4.3L라면 4L 1통과 1L 1통, 5.8L라면 4L 2통입니다. 실제로는 다 붓지 말고 오일 게이지를 보면서 맞추세요.</p>
<p class="note">고른 차와 주행거리는 <strong>이 기기에만</strong> 저장됩니다. 서버로 보내지 않고, 다음에 오면 그대로 다시 나옵니다. 여럿이 쓰는 컴퓨터라면 카드 아래 ‘지우기’를 눌러 주세요.</p>
<h2>함께 쓰면 좋은 것</h2><ul><li><a href="../guides/engine-oil-capacity-list.html">엔진오일 4L 한 통으로 될까? 차종별 교환량</a></li><li><a href="../guides/wiper-guide.html">와이퍼 고르는 법과 교체 시기</a></li><li><a href="../replacement-check.html">소모품 교체 시기 확인</a></li><li><a href="warning-light.html">계기판 경고등 찾기</a></li></ul>'''
page('my-car-card','내 차 소모품 카드 만들기 | 카스펙북','차종만 고르면 엔진오일 양, 와이퍼 길이, 공기압이 카드 한 장에. 그림으로 저장해 마트나 정비소에서 바로 보여 주세요.','내 차 소모품 카드 만들기','오일 몇 통, 와이퍼 몇 mm, 공기압 얼마. 자꾸 까먹는 숫자를 카드 한 장에 담아 휴대폰에 저장하세요.',body,[('돈을 내거나 가입해야 하나요?','아니요. 무료이고 가입도 없습니다.'),('그림 저장이 안 돼요','카카오톡이나 네이버 앱 안에서 열면 저장이 막힐 수 있습니다. 화면을 캡처하거나, 크롬·사파리로 열어 다시 눌러 보세요.'),('카드 숫자와 차에 붙은 라벨이 달라요','차에 붙은 라벨과 취급설명서가 맞습니다. 같은 이름의 차라도 연식과 휠 크기에 따라 다를 수 있습니다. 다른 부분을 <a href="../contact.html">문의하기</a>로 알려 주시면 확인해서 고치겠습니다.')],'<script src="../js/my-card.js?v=1"></script>')
# ---------- 경고등
I={
'oil':'<path d="M6 26h6l5-6h12l10 5-8 12H15l-3-6"/><path d="M39 29c2 3 3 4 3 6a3 3 0 0 1-6 0c0-2 1-3 3-6z"/><path d="M20 20v-4h7"/>',
'bat':'<rect x="6" y="15" width="36" height="22" rx="2"/><path d="M12 15v-4h6v4M30 15v-4h6v4M11 25h7M30 25h7M33.5 21.5v7"/>',
'temp':'<path d="M24 8v18M24 12h6M24 18h6"/><circle cx="24" cy="29" r="4"/><path d="M6 32c3 3 6 3 9 0M33 32c3 3 6 3 9 0M6 40c4 3 8 3 12 0s8-3 12 0 8 3 12 0"/>',
'brake':'<circle cx="24" cy="24" r="12"/><path d="M24 17v9M24 30v1M9 12a19 19 0 0 0 0 24M39 12a19 19 0 0 1 0 24"/>',
'bag':'<circle cx="17" cy="11" r="4"/><path d="M14 18l-3 14h14l5 9M15 24l9 2"/><circle cx="33" cy="22" r="7"/>',
'belt':'<circle cx="24" cy="11" r="5"/><path d="M13 41V26c0-5 4-8 11-8s11 3 11 8v15M14 24l20 14"/>',
'eng':'<path d="M12 20h5l3-4h12v4h5l3 4v3h3v10h-3v3H20l-5-5h-3zM8 21v13M20 11h12M26 11v5"/>',
'abs':'<circle cx="24" cy="24" r="13"/><path d="M8 12a20 20 0 0 0 0 24M40 12a20 20 0 0 1 0 24"/><text x="24" y="28.5" font-size="11" font-weight="700" text-anchor="middle" fill="currentColor" stroke="none">ABS</text>',
'esc':'<path d="M12 20l3-8h18l3 8M9 20h30v9H9zM13 29v4M35 29v4M15 36c-4 3 4 4 0 7M31 36c-4 3 4 4 0 7"/><path d="M14 24.5h2M32 24.5h2"/>',
'tpms':'<path d="M14 10c-8 9-8 20-2 28h24c6-8 6-19-2-28M12 38l1 4M18 38l1 4M24 38v4M30 38l-1 4M36 38l-1 4M24 16v11M24 31v1"/>',
'fuel':'<path d="M10 41V11h17v30M7 41h23M13 15h11v9H13zM27 24h4v10a3 3 0 0 0 6 0V19l-6-6"/>',
'epb':'<circle cx="24" cy="24" r="12"/><path d="M9 12a19 19 0 0 0 0 24M39 12a19 19 0 0 1 0 24"/><text x="24" y="29.5" font-size="15" font-weight="700" text-anchor="middle" fill="currentColor" stroke="none">P</text>',
'def':'<path d="M6 38c4 3 8 3 12 0s8-3 12 0 8 3 12 0M10 32V20h16v12M26 24h8M34 15c3 4 4 6 4 8a4 4 0 0 1-8 0c0-2 1-4 4-8z"/>',
'high':'<path d="M22 13c10 0 16 5 16 11s-6 11-16 11c3-7 3-15 0-22zM17 15H7M16 21H6M16 27H6M17 33H7"/>',
'low':'<path d="M22 13c10 0 16 5 16 11s-6 11-16 11c3-7 3-15 0-22zM17 15L7 19M16 22L6 26M16 28L6 32"/>',
}
L=[
('oil','r','엔진오일 압력','주전자','세우세요','엔진오일이 부족해 압력이 낮아지면 켜집니다. 계속 달리면 엔진이 망가질 수 있습니다.','안전한 곳에 세우고 시동을 끈 뒤 평평한 곳에서 오일 게이지를 봅니다. 부족하면 채우고, 채워도 켜지거나 양이 충분한데 켜지면 시동을 걸지 말고 견인을 부르세요.'),
('bat','r','충전 (배터리)','배터리','곧 멈출 수 있어요','배터리가 충전되지 않는다는 뜻입니다. 배터리 자체보다 구동 벨트나 발전기 쪽 문제인 경우가 많습니다.','에어컨, 열선처럼 전기를 많이 쓰는 것을 끄고 가까운 정비소로 갑니다. 계속 달리면 시동이 꺼질 수 있으니 멀면 긴급출동을 부르세요.'),
('temp','r','냉각수 온도','물 위에 뜬 온도계','세우세요','엔진이 너무 뜨거울 때 켜집니다. 기아 니로 설명서는 냉각수가 약 120도를 넘으면 켜진다고 적었습니다.','안전한 곳에 세우고 식을 때까지 기다립니다. 뜨거울 때 냉각수 뚜껑을 열면 끓는 물이 튀어 크게 델 수 있으니 절대 열지 마세요.'),
('brake','r','브레이크','동그라미 속 느낌표','세우세요','주차 브레이크가 걸려 있거나 브레이크액이 모자랄 때 켜집니다.','먼저 주차 브레이크를 풀었는지 봅니다. 풀었는데도 켜져 있으면 달리지 마세요. 달리던 중이라면 페달을 평소보다 세게 밟고, 급하게 멈추지 말고 천천히 세웁니다.'),
('bag','r','에어백','풍선을 안은 사람','빨리 점검','시동을 걸면 켜졌다가 3~6초 뒤 꺼지는 것이 정상입니다. 계속 켜져 있으면 사고 때 에어백이 안 터질 수 있습니다.','달리는 데는 지장이 없지만 미루지 말고 서비스센터에 예약하세요.'),
('belt','r','안전벨트','띠를 맨 사람','바로 해결','안전벨트를 매지 않았다는 표시입니다. 현대 싼타페는 시속 20km를 넘으면 깜빡이며 소리가 다시 납니다.','벨트를 매면 꺼집니다. 빈 자리에 무거운 가방을 올려 둬서 켜지기도 하니 짐을 치워 보세요.'),
('eng','y','엔진','수도꼭지·헬리콥터','빨리 점검','엔진이나 배기가스 장치에 이상이 있다는 뜻입니다. 시동 걸 때 잠깐 켜졌다 꺼지는 것은 정상입니다.','주유구 뚜껑이 덜 잠기지 않았는지 먼저 봅니다. 계속 켜져 있으면 며칠 안에 정비소에서 진단기를 꽂아 보세요. 깜빡이거나 차가 떨리면 바로 세우세요.'),
('abs','y','ABS','ABS 글자','조심히 정비소로','급브레이크 때 바퀴가 잠기지 않게 해 주는 장치가 꺼진 상태입니다. 보통 브레이크는 됩니다.','세워서 시동을 껐다 켜 보고 약 3초 뒤 꺼지면 괜찮습니다. 다시 켜지면 점검받으세요. 빨간 브레이크 경고등과 함께 켜졌다면 급제동 때 차가 불안정해질 수 있으니 천천히 세우세요.'),
('esc','y','차체 자세 제어 (ESC)','미끄러지는 차','깜빡이면 정상','깜빡이면 미끄러운 길에서 장치가 일하고 있다는 뜻입니다. 계속 켜져 있으면 고장이고, OFF가 함께 보이면 꺼 둔 것입니다.','깜빡이면 속도를 줄이세요. 계속 켜져 있으면 점검받고, OFF라면 버튼을 다시 눌러 켭니다.'),
('tpms','y','타이어 공기압','느낌표 든 항아리','조심히 정비소로','바퀴 하나 이상의 공기압이 낮습니다. 추운 아침에 잘 켜집니다.','속도를 줄이고 타이어를 눈으로 확인합니다. 납작하면 달리지 마세요. 괜찮아 보이면 가까운 곳에서 네 바퀴 모두 문틀 라벨 숫자로 맞춥니다.'),
('fuel','y','연료 부족','주유기','바로 해결','기름이 얼마 남지 않았습니다.','바로 가까운 주유소로 가세요. 화살표나 주유기 그림 옆 삼각형은 주유구가 있는 쪽을 알려 줍니다.'),
('epb','y','전자식 주차 브레이크','동그라미 속 P (노란색)','빨리 점검','노란색으로 켜지면 주차 브레이크 장치의 고장입니다. 빨간색이나 (P)는 브레이크가 걸려 있다는 표시입니다.','빨간색이면 스위치를 눌러 풉니다. 노란색이면 평지에 세우고 점검받으세요. ESC 고장 때문에 같이 켜지기도 합니다.'),
('def','y','요소수 (디젤)','물결과 물방울','바로 해결','디젤차 배기가스를 줄이는 요소수가 부족합니다. 다 떨어지면 시동이 다시 걸리지 않을 수 있습니다.','주유소나 마트에서 요소수를 사서 넣습니다. 연료 구멍에 넣으면 큰 고장이 나니 파란 뚜껑을 확인하세요.'),
('high','g','상향등','가로로 쭉 뻗은 빛 (파란색)','그냥 타도 돼요','먼 곳을 비추는 상향등이 켜져 있습니다.','맞은편 차 눈이 부시니, 앞에 차가 있으면 끄세요.'),
('low','g','전조등','아래로 기운 빛 (초록색)','그냥 타도 돼요','전조등이 켜져 있다는 표시입니다.','고장이 아닙니다. 낮에도 켜져 있으면 스위치가 AUTO인지 보세요.'),
]
col={'r':('빨간색','#b91c1c','#fdecec'),'y':('노란색','#8a5a00','#fff6dc'),'g':('초록·파란색','#15653a','#e8f6ee')}
def card(k,c,n,look,act,why,do):
    x=col[c]; svg=f'<svg viewBox="0 0 48 48" width="52" height="52" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[k]}</svg>'
    return f'<details class="wl" data-c="{c}" data-q="{n} {look}" style="--c:{x[1]};--b:{x[2]}"><summary><span class="wl-i">{svg}</span><span class="wl-t"><strong>{n}</strong><span>{look} 모양 · {x[0]}</span></span><b class="wl-a">{act}</b></summary><div class="wl-d"><p><strong>무슨 뜻?</strong> {why}</p><p><strong>지금 할 일</strong> {do}</p></div></details>'
css='<style>.wl{background:#fff;border:1.5px solid var(--line);border-left:6px solid var(--c);border-radius:14px;margin:10px 0}.wl summary{display:flex;align-items:center;gap:12px;padding:12px;cursor:pointer;list-style:none}.wl summary::-webkit-details-marker{display:none}.wl-i{flex:none;color:var(--c);background:var(--b);border-radius:12px;padding:6px;line-height:0}.wl-t{flex:1;min-width:0}.wl-t strong{display:block;font-size:1.05rem}.wl-t span{color:var(--ink-soft);font-size:.9rem}.wl-a{flex:none;max-width:6.5em;text-align:center;color:var(--c);background:var(--b);border-radius:10px;padding:6px 8px;font-size:.88rem;line-height:1.3}.wl-d{padding:0 16px 12px}.wl-d p{margin:8px 0}.wl[hidden]{display:none}.wl-f{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.wl-f button[aria-pressed=true]{background:var(--brand);color:#fff}</style>'
src=lambda u,n,d:f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a> — {d}</li>'
body=css+'<p class="note note-warn" style="display:block;margin-bottom:16px"><strong>빨간불이면 먼저 안전한 곳에 세우세요.</strong> 운전하면서 이 화면을 보지 마세요. 연기나 타는 냄새가 나면 차에서 떨어져 119에 전화하세요.</p><div class="checker"><div class="field"><label for="wl-q">어떤 모양인가요?</label><input id="wl-q" type="search" autocomplete="off" placeholder="예: 주전자, 항아리, 느낌표"></div><div class="wl-f" role="group" aria-label="색으로 고르기"><button type="button" class="btn btn-line" data-f="" aria-pressed="true">전체</button><button type="button" class="btn btn-line" data-f="r" aria-pressed="false">🔴 빨간색</button><button type="button" class="btn btn-line" data-f="y" aria-pressed="false">🟡 노란색</button><button type="button" class="btn btn-line" data-f="g" aria-pressed="false">🟢 초록·파란색</button></div></div><p id="wl-n" role="status" class="sub">경고등 '+str(len(L))+'개 · 누르면 할 일이 나옵니다.</p><div id="wl-list">'+''.join(card(*x) for x in L)+'</div>'
body+='<h2>색만 봐도 반은 압니다</h2><p>신호등과 같습니다. <strong>빨간색</strong>은 멈추라는 뜻이고, <strong>노란색</strong>은 조심해서 가까운 정비소로 가라는 뜻, <strong>초록색과 파란색</strong>은 무언가 켜져 있다는 안내입니다. 시동을 걸 때 여러 개가 한꺼번에 켜졌다가 몇 초 뒤 꺼지는 것은 전구와 장치를 스스로 검사하는 과정이라 정상입니다.</p><p>왜 그런 순서로 봐야 하는지는 <a href="../guides/warning-light-priority.html">경고등이 켜졌을 때 우선 확인 순서</a> 글에 더 자세히 적었습니다.</p><h2>정비소에 전화할 때 이렇게 말하세요</h2><ol><li>차 이름과 연식</li><li>경고등 색과 모양 (사진을 찍어 두면 가장 좋습니다)</li><li>언제 켜졌는지: 시동 걸 때, 달릴 때, 비 온 뒤</li><li>소리, 떨림, 냄새가 있는지</li></ol>'
body+='<h2>참고한 자료</h2><ul class="src-list">'+src('https://ownersmanual.hyundai.com/full_webhelp/LX2/2024/ko_KR/warning_indicator_lights.html','현대 팰리세이드 취급설명서 — 경고등 및 표시등','에어백 3~6초, ABS 약 3초, 브레이크 경고등 대처')+src('https://ownersmanual.hyundai.com/full_webhelp/MX5/2024/ko_KR/warning_indicator_lights.html','현대 싼타페 취급설명서','안전벨트 경고 조건')+src('https://ownersmanual.kia.com/full_webhelp/TAM/2026/ko_KR/topics/chapter4_17.html','기아 레이 취급설명서','충전·전자식 주차 브레이크 경고등')+src('https://ownersmanual.kia.com/full_webhelp/MV1/2027/ko_KR/topics/t00647.html','기아 EV9 취급설명서','ESC 깜빡임과 점등의 차이')+src('https://ownersmanual.kia.com/full_webhelp/SG2/2024/ko_KR/topics/t00489.html','기아 니로 취급설명서','냉각수 온도 표시등 조건')+'</ul><p class="sub">그림은 알아보기 쉽게 카스펙북이 새로 그린 것이라 실제 계기판과 조금 다를 수 있습니다. 차마다 모양과 색이 다르니 마지막에는 내 차 취급설명서를 확인하세요.</p>'
page('warning-light','계기판 경고등 찾기, 모양과 색으로 | 카스펙북','주전자, 항아리, 느낌표. 생긴 모양이나 색을 고르면 무슨 경고등인지, 계속 달려도 되는지 바로 알려 드려요.','계기판 경고등 찾기','이름을 몰라도 됩니다. 생긴 모양이나 색을 고르면 무슨 뜻인지, 지금 세워야 하는지 알려 드립니다.',body,[('경고등이 꺼지면 괜찮은 건가요?','잠깐 켜졌다 꺼졌어도 기록이 차에 남아 있을 수 있습니다. 같은 불이 다시 켜지면 정비소에서 확인하세요.'),('경고등이 켜진 채로 정비소까지 가도 되나요?','노란색이고 차가 평소처럼 움직이면 천천히 가도 되는 경우가 많습니다. 빨간색이면 직접 가지 말고 긴급출동이나 견인을 부르세요. 안전벨트처럼 바로 해결되는 것은 예외입니다.'),('여기에 없는 모양이에요','취급설명서의 ‘경고등 및 표시등’에서 같은 그림을 찾아보세요. 자주 묻는 모양은 계속 추가하겠습니다.')],'<script src="../js/warning-light.js?v=1"></script>')
