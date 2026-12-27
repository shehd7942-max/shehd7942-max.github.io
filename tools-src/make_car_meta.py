# 차종 페이지 제목·설명을 이 차의 실제 숫자로 만든다 (제목 40자, 설명 80자 안). --write 를 붙이면 저장
import re,glob,html,sys
esc=lambda s:html.escape(s,quote=True)
tx=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',re.sub('<svg.*?</svg>','',x,flags=re.S)))).strip()
WR='--write' in sys.argv
out={}
db=re.search(r'\[.*\]',open('js/car-db.js',encoding='utf8').read(),re.S)[0]
import json; DB={c['s']:c for c in json.loads(db)}
for f in sorted(glob.glob('cars/*.html')):
    if f.endswith('index.html'): continue
    slug=f[5:-5]; t=open(f,encoding='utf8').read()
    old=html.unescape(re.search('<title>(.*?)</title>',t)[1])
    name=tx(re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S)[1])
    base=re.split(r' (?:엔진오일|타이어|주행거리|연비)',old)[0]   # 브랜드가 붙은 이름은 그대로 살린다
    if slug=='spark-m300-2011': base='스파크 M300'
    c=DB[slug]; yrs=f"{c['y0']}~{'' if c['y1']>=2026 else c['y1']}"
    oil=[]
    m=re.search(r'<caption>(?:(?!</caption>).)*엔진오일.*?</table>',t,re.S)
    if m:
        for r in re.findall(r'<tr><th scope="row">(.*?)</th><td data-label="용량">(.*?)</td>',m[0],re.S):
            oil.append((re.sub(r'\s*\(.*?\)','',tx(r[0])),tx(r[1])))
    nums=[float(x) for _,v in oil for x in re.findall(r'(\d+(?:\.\d+)?)(?=\s*(?:~|L))',v)]
    w=re.search(r'>\s*와이퍼.*?</a>',t[t.find('class="summary-cards"'):],re.S)
    wt=tx(w[0]) if w else ''
    wm=re.search(r'(\d{3})\s*·\s*(\d{3})\s*mm',wt); wip=f'{wm[1]}·{wm[2]}mm' if wm else ''
    pm=re.search(r'타이어 공기압</span>.*?</(?:a|div)>',t,re.S); pt=tx(pm[0]) if pm else ''
    psi=re.search(r'타이어 공기압 (.*?psi)',pt); psi=re.sub(r'\s*·\s*','·',psi[1]).replace(' psi','psi').replace('앞뒤 ','') if psi else ''
    if slug=='porter2': psi='앞 42·뒤 50psi'
    rng=re.search(r'1회 (?:수소 )?충전.*?([\d ~/·]+)km',tx(t[t.find('class="summary-cards"'):][:3000])) if not nums else None
    rngt=re.sub(r'\s*([/·~])\s*',r'\1',rng[1]).strip() if rng else ''
    fmt=lambda a:f'{a:.2f}'.rstrip('0').rstrip('.') if a!=int(a) else f'{a:.1f}'
    if nums:
        lo,hi=min(nums),max(nums); o=fmt(lo) if lo==hi else f'{fmt(lo)}~{fmt(hi)}'
        cand=[f'{base} 엔진오일 용량 {o}L·와이퍼 사이즈 {wip}' if wip else f'{base} 엔진오일 용량 {o}L·타이어 공기압·필터', f'{base} 엔진오일 용량 {o}L·와이퍼 {wip}', f'{base} 엔진오일 {o}L·와이퍼 {wip}']
    elif any(e['f'] in('ev','h2') for e in c['e']):
        cand=([f'{base} 와이퍼 사이즈 {wip}·타이어 공기압 {psi}'] if wip and psi else [])+([f'{base} 와이퍼 사이즈 {wip}·타이어 공기압'] if wip else [f'{base} 주행거리 {rngt}km·타이어 공기압'])+[f'{base} 와이퍼 {wip}·공기압' if wip else f'{base} 주행거리·타이어 공기압']
    else:
        cand=[f'{base} 엔진오일·와이퍼 사이즈 {wip}·공기압' if wip else f'{base} 연비·엔진오일·타이어 공기압 정리']
    if nums and not wip: cand=cand[:1]
    ti=next((x for x in cand if len(x)<=40),cand[-1].replace('(','').replace(')',''))
    plain=re.sub(r'\s*\|\s*카스펙북$','',old)
    if not nums and '타이어 공기압·와이퍼 사이즈' not in old and '|' not in plain: ti=plain
    # 설명: 이 차의 숫자만으로 80자 안에
    dn=base if c['mk'] in('벤츠','BMW','테슬라') and slug!='tesla-modely' else name
    d=f'{dn[:-1]}, {yrs}) ' if dn.endswith(')') else f'{dn}({yrs}) '
    parts=[]
    known=[(a,v) for a,v in oil if re.search(r'\d',v)]
    if known: parts.append('엔진오일 '+', '.join(f'{a} {v}' for a,v in known))
    if rngt: parts.append(f'1회 충전 {rngt}km')
    if wip: parts.append(f'와이퍼 {wip}')
    if psi: parts.append(f'공기압 {psi}')
    tail=['교환주기와 자동차세까지 표로 정리했어요.','교환주기·자동차세 정리.']
    def build(ps): return d+'. '.join(ps)+'. '
    if known and (len(build(parts))>74 or len({a for a,_ in known})<len(known)):
        parts[0]=f'엔진오일 {o}L(엔진별)' if lo!=hi else f'엔진오일 {o}L'
    s=build(parts) if parts else d+'기본 제원과 연비, 타이어 규격. '
    for x in tail:
        if len(s+x)<=80: s+=x; break
    s=s.strip()
    out[slug]=(old,ti,s)
    if WR:
        t=t.replace(re.search('<title>.*?</title>',t)[0],f'<title>{esc(ti)}</title>',1)
        t=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m[1]+esc(s)+m[2],t,count=1)
        t=re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*(")',lambda m:m[1]+esc(ti)+m[2],t)
        t=re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*(")',lambda m:m[1]+esc(s)+m[2],t)
        t=t.replace('<div aria-label="이 차의 핵심 규격" class="summary-cards" role="list">','<div aria-label="이 차의 핵심 규격" class="summary-cards" role="group">')
        open(f,'w',encoding='utf8').write(t)
if WR:
    r=open('rss.xml',encoding='utf8').read()
    for sl,(a,ti,s) in out.items():
        r=re.sub(r'<item><title>[^<]*</title>(<link>https://carspecbook.com/cars/'+re.escape(sl)+r'\.html</link>(?:(?!<description>).)*<description>)[^<]*',lambda m:f'<item><title>{esc(ti)}</title>{m[1]}{esc(s)}',r)
    open('rss.xml','w',encoding='utf8').write(r)
L=list(out.items())
print('title>40',[ (k,len(v[1])) for k,v in L if len(v[1])>40]); print('desc>80',[(k,len(v[2])) for k,v in L if len(v[2])>80]); print('dup',len(L)-len({v[1] for _,v in L}),len(L)-len({v[2] for _,v in L}))
for k,v in L[::(1 if '--all' in sys.argv else 4)]: print(k,'|',v[1],len(v[1]),'|',v[2],len(v[2]))
