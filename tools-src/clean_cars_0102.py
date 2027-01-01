"""2027-01-02 차종 페이지 청소: 글자로 보이던 태그, 두 번 나온 브레이크액 줄, 빠진 단위, 되풀이 질문 (다시 돌려도 안전)"""
import math,re,glob,json,html,collections
js=open('js/car-db.js',encoding='utf8').read(); i=js.index('[{'); DB={c['s']:c for c in json.loads(js[i:js.rindex(']')+1])}
TR={'porter2','bongo3','rexton-sports','colorado','tasman'}
n=collections.Counter(); C=lambda x:html.unescape(re.sub('<[^>]+>','',x)).strip()
won=lambda v:f'{v:,}원'
def tax(cc,age):
    r=80 if cc<=1000 else 140 if cc<=1600 else 200
    b=math.floor(cc*r*(1-(min(50,(age-2)*5) if age>=3 else 0)/100)/10)*10
    return b+math.floor(b*.3/10)*10
def caps(v):
    a=int(v//4); r=round(v-a*4,2); k=0
    while r>0.001: k+=1; r-=1
    if k==4: a+=1;k=0
    return ' + '.join(x for x in (f'4L {a}통' if a else '',f'1L {k}통' if k else '') if x)
for f in sorted(glob.glob('cars/*.html')):
    k=f[5:-5]
    if k=='index': continue
    s0=s=open(f,encoding='utf8').read(); nm=C(re.search('<h1[^>]*>(.*?)</h1>',s,re.S)[1]); c=DB[k]
    # 1 태그 글자
    def cell(m):
        n['태그']+=1; t=re.sub(r'&lt;/?b&gt;','',m[2]); t=re.sub(r'(입니다|이 기준입니다|이 일반적입니다)\.$','',t); return m[1]+t+'</td>'
    s=re.sub(r'(<td[^>]*>)([^<]*&lt;b&gt;[^<]*)</td>',cell,s); s=re.sub(r'&lt;/?b&gt;','',s)
    # 2 브레이크액 두 줄 → 일반 줄을 지운다
    i=s.find('소모품 교환 시기</caption>')
    if i<0: i=s.find('브레이크액</span>'); i=s.rfind('<table',0,i) if i>0 else -1
    if i<0: print('교환 표 없음',f); i=s.index('<table')
    j=s.index('</table>',i); t=s[i:j]
    rows=re.findall(r'<tr><th scope="row">.*?</tr>\n?',t,re.S); br=[r for r in rows if C(re.search(r'<th.*?</th>',r,re.S)[0])=='브레이크액']
    if len(br)>1:
        g=[r for r in br if '일반 기준 40,000km' in r][:1] or br[:1]; t=t.replace(g[0],'',1); n['브레이크액 중복']+=1
    a='현대·기아 최근 설명서는 50,000km' if c['mk'] in('현대','기아','제네시스') else '거리 기준은 내 차 설명서 확인'
    if '일반 기준 40,000km' in t: t=t.replace('일반 기준 40,000km',a); n['브레이크액 거리']+=1
    s=s[:i]+t+s[j:]
    # 3 단위
    def unit(m):
        v=m[3]; u='cc' if m[1].startswith('배기량') else 'mm'
        if re.search('mm|cc',v) or not re.match(r'\s*\d',v): return m[0]
        w=re.sub(r'^([\d,.×/~·\s–-]*\d)',r'\g<1>'+u,v); n['단위']+= w!=v; return m[0].replace('>'+v+'</td>','>'+w+'</td>')
    s=re.sub(r'<th scope="row">((?:전장|축거|배기량)[^<]*)</th><td([^>]*)>([^<]*)</td>',unit,s)
    # 4 설명서가 아닌데 설명서 기준이라고 쓴 제목
    src=C(s[s.index('id="sources"'):].split('</ul>')[0]).split('적었나요?')[-1]
    if '취급설명서 기준 · 필터 포함' in s and not re.search('설명서|매뉴얼|Owner|오너',src):
        s=s.replace('취급설명서 기준 · 필터 포함','공개 정비자료 기준 · 필터 포함'); n['오일표 제목']+=1
    s=s.replace('(5W-30 (기온별 0W-20) /','(5W-30) /')
    # 5 되풀이 질문
    i=s.index('<div class="faq-list">',s.index('id="faq-title"')); j=s.index('</section>',i); q=s[i:j]; body=C(s[s.index('<main'):i]); oil=''
    for m in re.finditer(r'<details class="faq-item"[^>]*><summary>(.*?)</summary><p>(.*?)</p></details>\n?',q,re.S):
        A,B=C(m[1]),C(m[2])
        if '엔진오일은 몇 리터' in A: oil=B
        if (A.endswith('엔진오일은 언제 갈아야 하나요?') and B in body) or ('타이어 공기압은 얼마' in A and re.search('앞 문틀 라벨 확인, 뒤|앞 확인 필요, 뒤',B)):
            q=q.replace(m[0],''); n['되풀이 질문 삭제']+=1
    add=''
    ot=[]
    for part in oil.split(' / '):
        m=re.match(r'(.*?)[는은]?:? ?(\d+(?:\.\d+)?)L\(',part)
        if m and 2<float(m[2])<12: ot.append((m[1].strip() or '이 차',float(m[2])))
    if ot and '몇 통' not in q:
        add+=f'<details class="faq-item"><summary>{nm} 엔진오일을 직접 사면 몇 통이 필요한가요?</summary><p>'+' / '.join(f'{html.escape(a)}: {v:g}L라서 {caps(v)}' for a,v in ot[:5])+'이면 됩니다. 남은 오일은 보충용으로 두세요.</p></details>\n'; n['통 질문']+=1
    cc={}
    for e in c['e']:
        if e['f'] not in('ev','h2') and e.get('cc'): cc[e['cc']]=e.get('ax',0)
    if cc and k not in TR and '1월에 내면' not in q:
        y=min(c['y1'],2026); L=[]
        for v,ax in sorted(cc.items())[:4]:
            T=tax(v,2027-y+1); L.append(f'{"약 " if ax else ""}{v:,}cc는 {won(T)}, 1월에 한 번에 내면 {won(int(round(T*.0457,-2)))} 할인')
        add+=f'<details class="faq-item"><summary>{nm} 2027년 자동차세는 얼마이고, 1월에 내면 얼마나 줄어드나요?</summary><p>{y}년에 등록한 자가용 기준으로 '+' / '.join(L)+'입니다. 더 일찍 등록한 차는 세금이 더 적습니다. <a href="../guides/car-tax-by-model.html">차종별 자동차세 표</a></p></details>\n'; n['세금 질문']+=1
    m=re.search(r'\s*</div>\s*$',q); q=q[:m.start()]+'\n'+add.rstrip('\n')+'\n'+q[m.start():].lstrip('\n')
    s=s[:i]+q+s[j:]
    if s!=s0: open(f,'w',encoding='utf8').write(s); n['바뀐 페이지']+=1
print(dict(n))
