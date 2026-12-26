"""화성시 정비업체 위치 바로잡기 (2026-12-27)
공공데이터 원본에서 화성시 856곳의 위도·경도가 서로 뒤섞여 있다(같은 동네 업체가 20km 넘게 흩어짐).
틀린 좌표는 지우고, 거리 어림용으로 읍·면(동 지역은 구) 위치만 뒤에 붙인다. 지도 버튼은 주소 검색으로 열린다.
make_places.py 로 자료를 새로 만든 뒤 한 번 더 돌린다."""
import json
P={p[0]:p for p in json.load(open('data/toll/places.json')) if '화성시' in p[0]}
f='data/shops/gyeonggi.json';D=json.load(open(f));n=0
for r in D:
    if not r[2].startswith('화성시'): continue
    t=r[3].split();key='경기 '+r[2];e=[x for x in t if x[-1] in '읍면']
    q=P.get(key+' '+e[0] if e else key) or P.get(key) or P['경기 화성시']
    r[6]=r[7]=None;del r[8:];r+= [round(q[2]/1000+33,3),round(q[1]/1000+124,3)];n+=1
json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'));print('고친 곳',n)
