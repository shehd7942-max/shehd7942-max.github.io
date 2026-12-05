import re,json,html,sys
R='/home/claude/shehd7942-max.github.io/'
s=open(R+'index.html',encoding='utf-8').read()
pick=json.loads(re.search(r'id="pick-data">(.*?)</script>',s,re.S).group(1))
def txt(x): return html.unescape(re.sub(r'<[^>]+>','',x)).strip()
def fuel_of(name, engtype):
    n=name+' '+engtype
    if '마일드' in n: return 'diesel' if ('디젤' in name and '가솔린' not in name) else 'gas'
    if '전기' in n and '하이브리드' not in n and '플러그' not in n: return 'ev'
    if '수소' in n: return 'h2'
    if '플러그인' in n or 'PHEV' in n: return 'phev'
    if '하이브리드' in n or 'HEV' in n: return 'hev'
    if 'LPG' in n or 'LPi' in n or 'LPe' in n: return 'lpg'
    if '디젤' in n or 'CRDi' in n or 'VGT' in n or 'e-XDi' in n or n.strip().endswith('d'): return 'diesel'
    return 'gas'
out=[];miss=[]
for mk in pick:
  for mo in mk['models']:
    for g in mo['gens']:
      slug=g['slug']
      try: p=open(R+'cars/'+slug+'.html',encoding='utf-8').read()
      except: miss.append(slug); continue
      name=txt(re.search(r'<h1[^>]*>(.*?)</h1>',p,re.S).group(1))
      def basic(k):
        m=re.search(r'<th scope="row">'+k+r'</th><td>(.*?)</td>',p)
        return txt(m.group(1)) if m else ''
      engtype=basic('엔진 형식')
      engines=[]
      for row in re.findall(r'<tr><th scope="row">([^<]*)</th>(<td data-label="배기량">.*?)</tr>',p):
        en,cells=row
        cc=re.search(r'data-label="배기량">([\d,]+)cc',cells)
        eff=re.search(r'data-label="복합(?:연비|전비)">([\d.]+)\s*km/(L|kWh)',cells)
        engines.append({'n':txt(en),'cc':int(cc.group(1).replace(',','')) if cc else 0,
          'eff':float(eff.group(1)) if eff else None,'f':fuel_of(txt(en),engtype)})
      if not engines:
        ccs=[int(x.replace(',','')) for x in re.findall(r'(\d{1,2},\d{3}|\d{3,4})',basic('배기량'))]
        effsrc=' · '.join([basic('복합연비'),basic('복합 연비'),basic('복합전비'),basic('1회 충전 주행거리')])
        effs=re.findall(r'([\d.]+)\s*km/(L|kWh)\s*(?:\(([^)]*)\))?',effsrc)
        isev=('모터' in engtype or '전기' in engtype) and not re.search('가솔린|디젤|하이브리드|LPG',engtype)
        if effs:
          for i,(v,u,lab) in enumerate(effs):
            lab=lab or engtype or '기본'
            f='ev' if u=='kWh' else fuel_of(lab+' '+engtype if len(effs)==1 else lab,'' if len(effs)>1 else engtype)
            cc=0 if f=='ev' else (ccs[i] if i<len(ccs) else (ccs[-1] if ccs else 0))
            engines.append({'n':lab,'cc':cc,'eff':float(v),'f':f})
        else:
          f='ev' if isev else fuel_of(engtype,engtype)
          engines.append({'n':engtype or '기본','cc':0 if f=='ev' else (ccs[0] if ccs else 0),'eff':None,'f':f})
      if slug.startswith('nexo'):
        engines=[{'n':'수소전기','cc':0,'eff':None,'f':'h2'}]
      y=re.findall(r'\d{4}',g['years']); y0=int(y[0]) if y else None
      y1=int(y[1]) if len(y)>1 else 2026
      out.append({'s':slug,'mk':mk['maker'],'mo':mo['model'],'g':g['label'],'name':name,'y0':y0,'y1':y1,'e':engines})
open(R+'js/car-db.js','w',encoding='utf-8').write('/* 카스펙북 차종 데이터 (차종 페이지 제원표에서 자동 추출) */\nwindow.CAR_DB='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(out),'missing',miss)
from collections import Counter
print(Counter(e['f'] for c in out for e in c['e']))
noeff=[(c['s'],e['n']) for c in out for e in c['e'] if e['eff'] is None]
print('no eff',len(noeff),noeff[:15])
nocc=[(c['s'],e['n']) for c in out for e in c['e'] if e['cc']==0 and e['f']!='ev']
print('no cc',len(nocc),nocc[:30])
