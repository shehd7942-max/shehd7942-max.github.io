"""통행료 계산기의 지역 이름·위치 (data/shops 의 읍면동 중간값). 화성시는 원본 좌표가 어긋나 있어 따로 적었다."""
import json,glob,re,collections,statistics as st
S={'서울특별시':'서울','부산광역시':'부산','대구광역시':'대구','인천광역시':'인천','광주광역시':'광주','대전광역시':'대전','울산광역시':'울산','세종특별자치시':'세종','경기도':'경기','강원특별자치도':'강원','강원도':'강원','충청북도':'충북','충청남도':'충남','전북특별자치도':'전북','전라북도':'전북','전라남도':'전남','경상북도':'경북','경상남도':'경남','제주특별자치도':'제주'}
G=collections.defaultdict(list)
def add(ad,la,lo):
    if not(33<la<39 and 124<lo<132):return
    t=ad.replace(',',' ').split()
    if not t:return
    sd=S.get(t[0]) or (t[0] if t[0] in S.values() else None)
    if not sd or sd=='제주':return
    i=1;sg=''
    if sd!='세종':
        if len(t)>1 and re.search('[시군구]$',t[1]):sg=t[1];i=2
        if len(t)>2 and sg.endswith('시') and re.search('구$',t[2]):sg+=' '+t[2];i=3
        if not sg:return
        G[(sd,sg,'')].append((la,lo))
        if ' ' in sg:G[(sd,sg.split()[0],'')].append((la,lo))
    else:G[(sd,'','')].append((la,lo))
    e=None
    if len(t)>i and re.fullmatch(r'[가-힣]+\d*[읍면]',t[i]):e=t[i]
    else:
        m=re.findall(r'[\(\s]([가-힣]{1,5}\d*동|[가-힣]{2,5}\d?가)(?=[\),\s]|$)',ad)
        if m:e=m[-1]
    if e and not re.search('아파트|상가|단지',e):G[(sd,sg,e)].append((la,lo))
for f in glob.glob('data/shops/*.json'):
    for r in json.load(open(f)):
        try:add(r[3],float(r[6]),float(r[7]))
        except Exception:pass
def walk(o):
    if isinstance(o,list):
        if len(o)>=5 and any(isinstance(x,str) and x[:2] in('서울','경기','인천','부산','대구','광주','대전','울산','세종','강원','충청','전라','전북','경상','제주') for x in o):
            fl=[x for x in o if isinstance(x,float)]
            ad=[x for x in o if isinstance(x,str) and x.split(' ')[0] in S]
            if len(fl)>=2 and ad:add(ad[0],fl[-2],fl[-1])
        else:
            for x in o:walk(x)
    elif isinstance(o,dict):
        for x in o.values():walk(x)
walk(json.load(open('data/inspect.json')))
PL={k:(st.median(a for a,b in v),st.median(b for a,b in v),len(v)) for k,v in G.items()}
OUT=[]
FIX={'도봉구':(37.6688,127.0471),'영등포구':(37.5264,126.8963)}
HS={'만세구':(37.13,126.90),'효행구':(37.21,126.95),'병점구':(37.21,127.03),'동탄구':(37.20,127.08)}
HE={('만세구','우정읍'):(37.083,126.815),('만세구','송산면'):(37.21,126.73),('만세구','마도면'):(37.205,126.77),('만세구','남양읍'):(37.21,126.825),('만세구','팔탄면'):(37.165,126.90),('만세구','장안면'):(37.07,126.84),('만세구','양감면'):(37.085,126.965),('만세구','향남읍'):(37.13,126.92),('효행구','봉담읍'):(37.215,126.95),('효행구','비봉면'):(37.24,126.87),('효행구','정남면'):(37.16,126.985)}
OLD={('서울','성수구'),('인천','서구'),('인천','중구'),('인천','동구')}
def put(name,la,lo): OUT.append([name,round((lo-124)*1000),round((la-33)*1000)])
for (sd,sg,e),v in sorted(PL.items(),key=lambda x:(x[0][2]!='',x[0])):
    if (sd,sg)in OLD or '화성시' in sg or v[2]<1 or re.fullmatch('[가-라]동|나동|[A-Za-z0-9]+동',e or 'x동'.replace('x','서')): continue
    put(' '.join(x for x in(sd,sg,e) if x),v[0],v[1])
for g,c in FIX.items(): put('서울 '+g,*c)
for x in '강원_속초시,38.207,128.5918 전북_김제시,35.8036,126.8809 전남_고흥군,34.6112,127.2850 전남_화순군,35.0645,126.9866 전남_장흥군,34.6817,126.9069 전남_강진군,34.6421,126.7672 전남_해남군,34.5735,126.5993 전남_무안군,34.9904,126.4817 전남_함평군,35.0659,126.5166 전남_진도군,34.4868,126.2635 경북_고령군,35.7261,128.2629 광주_동구,35.1461,126.9231'.split():
    n,a,b=x.split(',');put(n.replace('_',' '),float(a),float(b))
put('경기 화성시',37.20,126.90)
for g,c in HS.items(): put('경기 화성시 '+g,*c)
for (g,e),c in HE.items(): put(f'경기 화성시 {g} {e}',*c)
SPOT='''서울역,37.5547,126.9707 강남역,37.4979,127.0276 잠실역,37.5133,127.1002 김포공항,37.5586,126.8019 인천국제공항,37.4602,126.4505 수원역,37.2660,127.0001 에버랜드,37.2939,127.2026 남이섬,37.7901,127.5257 용평리조트,37.6447,128.6808 강릉역,37.7645,128.8990 속초해수욕장,38.1905,128.6030 천안아산역,36.7945,127.1045 오송역,36.6201,127.3273 대전역,36.3323,127.4344 동대구역,35.8794,128.6286 부산역,35.1151,129.0415 해운대해수욕장,35.1587,129.1604 울산역(KTX),35.5513,129.1386 포항역,36.0719,129.3419 경주_불국사,35.7900,129.3320 전주한옥마을,35.8150,127.1530 광주송정역,35.1375,126.7909 목포역,34.7911,126.3870 여수엑스포역,34.7533,127.7486'''
for x in SPOT.split():
    n,a,b=x.split(',');put(n.replace('_',' '),float(a),float(b))
json.dump(OUT,open('data/toll/places.json','w'),ensure_ascii=False,separators=(',',':'))
print('지역',len(OUT),[o for o in OUT if o[0] in('서울 강남구','부산 해운대구','경기 성남시 분당구','강원 속초시','광주 북구')])
