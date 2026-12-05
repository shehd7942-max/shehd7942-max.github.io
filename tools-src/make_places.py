# 공공데이터포털 '전국자동차정비업체표준데이터' / '전국자동차검사소표준데이터' CSV(cp949) → data/*.json
# 사용법: python3 tools-src/make_places.py <정비업체.csv> <검사소.csv>
import csv, io, json, os, sys, collections
SIDO = {  # 주소 첫 단어 → (코드, 화면 이름)
 '서울특별시':('seoul','서울'),'부산광역시':('busan','부산'),'대구광역시':('daegu','대구'),'인천광역시':('incheon','인천'),
 '광주광역시':('gwangju-jeonnam','광주·전남'),'전라남도':('gwangju-jeonnam','광주·전남'),'전남광주통합특별시':('gwangju-jeonnam','광주·전남'),
 '대전광역시':('daejeon','대전'),'울산광역시':('ulsan','울산'),'세종특별자치시':('sejong','세종'),'경기도':('gyeonggi','경기'),
 '강원특별자치도':('gangwon','강원'),'강원도':('gangwon','강원'),'충청북도':('chungbuk','충북'),'충청남도':('chungnam','충남'),
 '전북특별자치도':('jeonbuk','전북'),'전라북도':('jeonbuk','전북'),'경상북도':('gyeongbuk','경북'),'경상남도':('gyeongnam','경남'),
 '제주특별자치도':('jeju','제주')}
ORDER=['seoul','gyeonggi','incheon','busan','daegu','gwangju-jeonnam','daejeon','ulsan','sejong','gangwon','chungbuk','chungnam','jeonbuk','gyeongbuk','gyeongnam','jeju']
def load(p): return list(csv.DictReader(io.StringIO(open(p,'rb').read().decode('cp949'))))
def where(r):
    a=(r['소재지도로명주소'] or r['소재지지번주소']).strip(); t=a.split()
    if not t or t[0] not in SIDO: return None
    code,label=SIDO[t[0]]
    sgg=t[1] if len(t)>1 else ''
    if len(t)>2 and t[2].endswith('구') and t[1].endswith('시'): sgg=t[1]+' '+t[2]   # 수원시 영통구 등
    return code,label,sgg,a
def num(x):
    try: return round(float(x),5)
    except: return None
out=sys.argv[3] if len(sys.argv)>3 else 'data'
os.makedirs(out+'/shops',exist_ok=True)
shops=load(sys.argv[1]); by=collections.defaultdict(list); labels={}; dates=[]
for r in shops:
    if r['영업상태'].lstrip('0')!='1': continue
    w=where(r)
    if not w: continue
    code,label,sgg,addr=w; labels[code]=label
    k=r['자동차정비업체종류'].lstrip('0') or '99'
    hrs=(r['운영시작시각']+'~'+r['운영종료시각']) if r['운영시작시각'] and r['운영종료시각'] else ''
    by[code].append([r['자동차정비업체명'].strip(),int(k) if k.isdigit() else 99,sgg,addr,r['전화번호'].strip(),hrs,num(r['위도']),num(r['경도'])])
    dates.append(r['데이터기준일자'])
idx=[]
for code in ORDER:
    rows=sorted(by[code],key=lambda x:(x[2],x[0]))
    json.dump(rows,open(f'{out}/shops/{code}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    lat=[x[6] for x in rows if x[6]]; lng=[x[7] for x in rows if x[7]]
    idx.append({'code':code,'name':labels.get(code,code),'count':len(rows),'lat':round(sum(lat)/len(lat),3) if lat else None,'lng':round(sum(lng)/len(lng),3) if lng else None,'sgg':sorted({x[2] for x in rows})})
json.dump({'updated':max(dates),'regions':idx},open(f'{out}/shops/index.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
ins=load(sys.argv[2]); rows=[]; d2=[]
F=[('정기검사여부','정기'),('신규검사여부','신규'),('튜닝검사여부','튜닝'),('임시검사여부','임시'),('수리검사여부','수리'),('배출가스정밀검사여부','배출가스 정밀')]
for r in ins:
    w=where(r)
    if not w: continue
    code,label,sgg,addr=w
    kinds=[n for c,n in F if r[c].strip().upper()=='Y']
    rows.append([r['자동차검사소명'].strip(),r['자동차검사소유형'].strip(),code,sgg,addr,r['검사소전화번호'].strip(),r['운영시간'].replace('+',' · ').strip(),kinds,num(r['위도']),num(r['경도'])])
    d2.append(r['데이터기준일자'])
rows.sort(key=lambda x:(ORDER.index(x[2]),x[3],x[0]))
json.dump({'updated':max(d2),'regions':[{'code':c,'name':next(v[1] for v in SIDO.values() if v[0]==c)} for c in ORDER],'rows':rows},open(f'{out}/inspect.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('shops',sum(len(v) for v in by.values()),'inspect',len(rows))
