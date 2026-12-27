# 주의: js/car-db.js 는 2026-12-28부터 직접 고친 값이 있다. 이 스크립트를 다시 돌리면 연비·디젤 정보가 지워지니 돌리지 말 것
# 카스펙북 차종 데이터 추출 (차종 페이지 → js/car-db.js)
# 1) 엔진별 제원표가 있으면 그대로 사용
# 2) 없으면 엔진오일 표의 엔진 목록 + 기본 제원의 배기량·복합연비를 짝지어 만든다
import re,json,html,os
R=os.environ.get('SITE','/home/claude/shehd7942-max.github.io/')
s=open(R+'index.html',encoding='utf-8').read()
pick=json.loads(re.search(r'id="pick-data">(.*?)</script>',s,re.S).group(1))
def txt(x): return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<svg.*?</svg>','',x,flags=re.S))).strip()
def fuel_of(n):
    if re.search(r'플러그인|PHEV|\d{3}e\b',n): return 'phev'
    if '하이브리드' in n and '마일드' not in n: return 'hev'
    if re.search(r'LPG|LPI|LPi|LPe',n): return 'lpg'
    if re.search(r'디젤|dCi|CDI|CRDi|VGT|e-XDi|OM6\d\d|[A-Z]?\d{3}d\b|\d{3}Ld|\bd\)|\d\d?0 d\b|\bR\b|\bU2\b|\d{2}d\b',n): return 'diesel'
    if '수소' in n: return 'h2'
    return 'gas'
# 배기량을 표에서 못 찾을 때 쓰는 대표값 (국산 엔진 기준, 계산기에서 '약'으로 표시)
STD={('gas',1.0):998,('gas',1.3):1332,('gas',1.4):1368,('gas',1.5):1497,('gas',1.6):1598,('gas',1.8):1796,('gas',2.0):1999,('gas',2.4):2359,
     ('gas',2.5):2497,('gas',3.0):2999,('gas',3.3):3342,('gas',3.5):3470,('gas',3.8):3778,('gas',5.0):5038,
     ('diesel',1.5):1461,('diesel',1.6):1598,('diesel',1.7):1685,('diesel',2.0):1995,('diesel',2.2):2199,('diesel',2.5):2497,
     ('diesel',2.8):2776,('diesel',2.9):2902,('diesel',3.0):2959,('lpg',1.0):998,('lpg',1.6):1591,('lpg',2.0):1999,
     ('lpg',2.4):2359,('lpg',2.5):2497,('lpg',3.0):2999,('lpg',3.3):3342,('lpg',3.5):3470,('hev',1.6):1598,('hev',2.0):1999,('hev',2.5):2497,('phev',2.0):1998,('phev',3.0):2998}
def liter(n):
    m=re.search(r'(?<![\d.])(\d\.\d)(?![\d])',n); return float(m.group(1)) if m else None
out=[];report=[]
for mk in pick:
  for mo in mk['models']:
    for g in mo['gens']:
      slug=g['slug']; p=open(R+'cars/'+slug+'.html',encoding='utf-8').read()
      name=txt(re.search(r'<h1[^>]*>(.*?)</h1>',p,re.S).group(1))
      def basic(k):
        m=re.search(r'<th scope="row">'+k+r'</th><td>(.*?)</td>',p); return txt(m.group(1)) if m else ''
      engtype=basic('엔진 형식'); engines=[]
      # 1) 엔진별 제원표
      for en,cells in re.findall(r'<tr><th scope="row">([^<]*)</th>(<td data-label="배기량">.*?)</tr>',p):
        cc=re.search(r'data-label="배기량">([\d,]+)cc',cells)
        eff=re.search(r'data-label="복합(?:연비|전비)">([\d.]+)\s*km/(L|kWh)',cells)
        engines.append({'n':txt(en),'cc':int(cc.group(1).replace(',','')) if cc else 0,'eff':float(eff.group(1)) if eff else None,'f':fuel_of(txt(en))})
      if not engines:
        oil=re.search(r'<table[^>]*>\s*<caption>(?:(?!</caption>).)*엔진오일.*?</table>',p,re.S)
        names=[]
        _et=engtype
        if oil:
          for th in re.findall(r'<tr><th scope="row">(.*?)</th>',oil.group(0),re.S):
            t=txt(th); parts=[x.strip() for x in t.split(' · ')]
            if len(parts)>1 and all(liter(x) for x in parts): names+=parts
            else: names.append(t)
        if not names and liter(engtype) and re.search('가솔린|디젤|하이브리드|LPG|터보',engtype): names=[engtype]
        ccs=[int(x.replace(',','')) for x in re.findall(r'(\d{1,2},\d{3}|\d{3,4})',basic('배기량'))]
        effsrc=' · '.join([basic('복합연비'),basic('복합 연비'),basic('복합전비'),basic('1회 충전 주행거리')])
        effs=[(float(v),lab or '') for v,u,lab in re.findall(r'(?:[\d.]+~)?([\d.]+)\s*km/(L)\s*(?:\(([^)]*)\))?',effsrc)]
        evs=[(float(v),lab or '') for v,lab in re.findall(r'([\d.]+)\s*km/kWh\s*(?:\(([^)]*)\))?',effsrc)]
        for n in names:
          f=fuel_of(n); L=liter(n); cc=0; approx=False
          if L:
            cand=[c for c in ccs if abs(c/1000-L)<0.07]
            if len(cand)==1: cc=cand[0]
            elif len(cand)>1:  # 같은 배기량대 여러 개면 디젤은 작은 값, 가솔린은 큰 값(대개 맞음) → 약으로 표시
              cc=min(cand) if f=='diesel' else max(cand); approx=True
            else:
              cc=STD.get((f,L)) or STD.get(('gas',L)) or int(round(L*1000)); approx=True
          e=None
          toks=[t for t in re.findall(r'[A-Za-z]*\d{3}[a-zA-Z]+|[A-Z]{1,3}\d{2,3}\s?d?',n)]
          turbo=('터보' in n or 'T-GDI' in n.upper())
          for v,lab in effs:
            if toks and any(t.replace(' ','') in lab.replace(' ','') for t in toks): e=v;break
            Ll=liter(lab)
            if not (Ll and L and abs(Ll-L)<0.01): continue
            lf=fuel_of(lab) if re.search('디젤|가솔린|LPG|LPI|LPi|하이브리드|VGT|CRDi',lab) else 'gas'
            lt=('터보' in lab or 'T-GDI' in lab.upper() or re.search(r'\d\.\dT',lab))
            if lf==f and bool(lt)==bool(turbo): e=v;break
          if e is None and len(names)==1 and effs: e=effs[0][0]
          d={'n':n,'cc':cc,'eff':e,'f':f}
          if approx: d['ax']=1
          engines.append(d)
        if not names and liter(engtype) and not re.search('모터',engtype.split('+')[0]):
          pass
        if not engines:  # 전기차·수소차
          isev=('모터' in engtype or '전기' in engtype or not engtype) and not re.search('가솔린|디젤|하이브리드|LPG',engtype)
          if slug.startswith('nexo'): engines=[{'n':'수소전기','cc':0,'eff':None,'f':'h2'}]
          elif evs:
            for v,lab in evs: engines.append({'n':lab or '기본','cc':0,'eff':v,'f':'ev'})
          else: engines.append({'n':engtype or '전기 모터','cc':0,'eff':None,'f':'ev' if isev else 'gas'})
      y=re.findall(r'\d{4}',g['years']); y0=int(y[0]) if y else None; y1=int(y[1]) if len(y)>1 else 2026
      out.append({'s':slug,'mk':mk['maker'],'mo':mo['model'],'g':g['label'],'name':name,'y0':y0,'y1':y1,'e':engines})
      report.append(slug+' :: '+' ;; '.join('%s[%s %s %s%s]'%(e['n'],e['f'],e['cc'],e['eff'],'~' if e.get('ax') else '') for e in engines))
open(R+'js/car-db.js','w',encoding='utf-8').write('/* 카스펙북 차종 데이터 (차종 페이지 제원표에서 자동 추출) */\nwindow.CAR_DB='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
open('/tmp/db_report.txt','w').write('\n'.join(report))
print(len(out))
