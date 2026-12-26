"""고속도로 통행료 계산기 자료 만들기 (2026-12-27)
사용: python3 tools-src/build_toll.py <한국도로공사_통행요금조회_YYYYMMDD.csv>
- 요금: 한국도로공사 통행요금조회 CSV(공공데이터포털 15043728). 방향에 따라 이름이 나뉜 곳(대구·대구2 등)은 하나로 묶고 1종 요금이 가장 싼 쪽을 쓴다.
- 톨게이트 위치: 한국도로공사 영업소·출입시설 위치정보. 위치가 비어 있는 민자 요금소는 같은 이름의 읍·면 위치로 어림했다(toll_src/approx).
- 지역 위치: 이 사이트 정비업체 자료(data/shops)의 읍면동 중간값."""
import csv,sys,re,json,os
B=os.path.dirname(os.path.abspath(__file__))+'/toll_src/'
P={}
for r in list(csv.reader(open(sys.argv[1],encoding='cp949')))[1:]:
    if r[2].strip().isdigit() and int(r[2])>0: P[(r[0].strip(),r[1].strip())]=[int(x) for x in r[2:7]]
canon=lambda a:a if a.startswith('하남감북') else re.sub(r'(?<=\D)\d+$','',a)
T={}
for f in('tg','ic','approx'):
    for x in open(B+f+'.txt',encoding='utf8').read().split():
        n,a,b=x.rsplit(',',2);n=n.split(',')[0].replace('_',' ')
        T.setdefault(n,(int(a),int(b),f=='approx'))
F={};OPEN={}
for (a,b),v in P.items():
    if b=='개방식': OPEN[a]=v;continue
    a,b=canon(a),canon(b)
    if a==b:continue
    k=(a,b) if a<b else (b,a)
    if k not in F or v[0]<F[k][0]:F[k]=v
names=sorted({x for k in F for x in k if x in T})
lost=sorted({x for k in F for x in k if x not in T});print('위치를 몰라 뺀 곳',len(lost),lost)
ix={n:i for i,n in enumerate(names)};n=len(names)
D='0123456789abcdefghijklmnopqrstuvwxyz'
HUB=set('동산 김해부산 대구 장안본선 신평JC 원주JC 화도하 화도상 밀양입구JC 밀양출구JC 군위출구JC 낙동JC 광남 광암 하남감북1 하남감북2 경기광주 경기광주JC 동서울 마도동 마도서 영천JC 북용인 북용인상 오포(세종) 서용인서 서용인동 중리 북영천 서포항 임고 포항 화산출구JC 남광명 동시흥 남군포 고모상 고모하 달뫼상 달뫼하 부여상 부여하'.split())
NOPICK=re.compile(r'JC$|휴게소|본선$|물류$|\d$')
NO2=set('고모상 고모하 달뫼상 달뫼하 화도상 화도하 부여상 부여하 북용인상 포승상 포승하 풍세상 풍세하 남논산상 남논산하 마도동 마도서 서용인동 서용인서 청요동 청요서 불갑산(목포) 불갑산(서울) 김해부산 행담도 기장일광입구 김해가야 오포(세종) 오포(포천) 대구'.split())
out={'updated':'2026-06-30','tg':[[a,T[a][0],T[a][1],(0 if NOPICK.search(a) or a in NO2 else 1)|(2 if a in HUB else 0)] for a in names],
 'open':[[a]+[x//100 for x in v] for a,v in sorted(OPEN.items()) if not a.startswith('하남감북')]}
json.dump(out,open('data/toll/index.json','w'),ensure_ascii=False,separators=(',',':'))
for c in range(5):
    s=[]
    for i in range(n):
        for j in range(i+1,n):
            v=F.get((names[i],names[j]));x=v[c]//100 if v else 0
            s.append(D[x//36]+D[x%36])
    json.dump(''.join(s),open(f'data/toll/c{c+1}.json','w'))
print('톨게이트',n,'고를 수 있는 곳',sum(1 for t in out['tg'] if t[3]&1),'구간',sum(1 for k in F if k[0] in ix and k[1] in ix))
