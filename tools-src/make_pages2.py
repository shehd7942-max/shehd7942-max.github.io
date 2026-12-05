# 문의하기·이용약관 페이지 + 파비콘 링크 + 메뉴/바닥글 링크
import re,glob,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.environ.get('SITE','/home/claude/shehd7942-max.github.io/')
about=open(R+'about.html',encoding='utf-8').read()
FAV=('<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
     '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n<meta name="theme-color" content="#1a2433">\n')
def make(slug,title,desc,body):
    s=about
    s=re.sub(r'<title>.*?</title>','<title>%s | 카스펙북</title>'%title,s)
    s=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%desc,s)
    s=s.replace('<link rel="canonical" href="https://carspecbook.com/about.html">','<link rel="canonical" href="https://carspecbook.com/%s.html">'%slug)
    s=re.sub(r'<main id="main"><div class="wrap doc">.*?</div></main>','<main id="main"><div class="wrap doc">\n'+body+'\n</div></main>',s,flags=re.S)
    s=s.replace(' aria-current="page"','')
    open(R+slug+'.html','w',encoding='utf-8').write(s)

contact='''<h1>문의하기</h1>
<p>틀린 규격을 발견하셨거나, 추가했으면 하는 차종·계산기가 있다면 알려 주세요. 보내 주신 내용은 확인 후 사이트에 반영합니다.</p>
<p><a class="btn btn-primary" href="mailto:shehd7942@gmail.com?subject=%5B%EC%B9%B4%EC%8A%A4%ED%8E%99%EB%B6%81%20%EB%AC%B8%EC%9D%98%5D" style="display:inline-flex;margin:8px 0 4px">이메일로 문의하기</a></p>
<p>이메일 주소: <a href="mailto:shehd7942@gmail.com">shehd7942@gmail.com</a></p>
<h2>이런 내용을 함께 적어 주시면 빨리 확인할 수 있어요</h2>
<ul>
<li><strong>규격 오류 제보:</strong> 차종, 연식(또는 최초 등록 연도), 엔진, 틀린 항목과 맞는 값, 확인한 곳(취급설명서 쪽수, 부품 상자 사진 등)</li>
<li><strong>계산기 문의:</strong> 어떤 계산기에서 무엇을 넣었는지, 나온 결과와 예상한 결과</li>
<li><strong>차종 추가 요청:</strong> 제조사, 차량명, 연식</li>
</ul>
<h2>답변 안내</h2>
<ul>
<li>확인하는 대로 답장드립니다. 주말과 공휴일에는 늦어질 수 있습니다.</li>
<li>차량 고장 진단, 정비 견적, 세금 고지액 확인처럼 사이트에서 다루지 않는 내용은 답변이 어렵습니다. 고장은 정비소에, 세금은 관할 시·군·구청이나 <a href="https://www.wetax.go.kr" target="_blank" rel="noopener">위택스</a>에 문의해 주세요.</li>
<li>광고·제휴 제안도 같은 이메일로 받습니다.</li>
</ul>
<p>보내 주신 이메일 주소와 문의 내용은 답변에만 사용합니다. 자세한 내용은 <a href="privacy.html">개인정보처리방침</a>을 확인하세요.</p>'''

terms='''<h1>이용약관</h1>
<p>시행일: 2026년 12월 5일</p>
<h2>제1조 (목적)</h2>
<p>이 약관은 카스펙북(CAR SPEC BOOK, https://carspecbook.com, 이하 ‘사이트’)이 제공하는 차종별 소모품 규격·제원 정보와 자동차 계산기(이하 ‘서비스’)를 이용할 때 필요한 사항을 정합니다.</p>
<h2>제2조 (서비스 내용)</h2>
<ul>
<li>차종·연식별 엔진오일, 와이퍼, 에어컨 필터, 타이어 공기압, 소모품 교환주기와 기본 제원 안내</li>
<li>전기차 보조금, 취등록세, 자동차세, 유류비, 전기차 전비 등 자동차 관련 계산기</li>
</ul>
<p>서비스는 회원가입 없이 누구나 무료로 이용할 수 있습니다.</p>
<h2>제3조 (정보의 정확성과 책임의 한계)</h2>
<ul>
<li>사이트의 규격·제원은 제조사 취급설명서, 카탈로그, 공개 부품 적용표 등을 참고해 정리한 것으로, 연식·트림·생산 시기에 따라 실제 차량과 다를 수 있습니다.</li>
<li>계산기 결과는 공개된 세율·기준으로 계산한 <strong>참고용 예상치</strong>입니다. 실제 세금·보조금·비용은 관할 기관의 고지서, 공고, 판매처 안내가 기준입니다.</li>
<li>부품 구매, 정비, 차량 구매 등 최종 결정은 이용자가 취급설명서·정비소·관할 기관을 통해 확인한 뒤 내려야 하며, 사이트 정보만을 근거로 한 결정에서 생긴 손해에 대해 사이트는 고의 또는 중대한 과실이 없는 한 책임을 지지 않습니다.</li>
<li>틀린 정보를 알려 주시면 확인 후 바로 고칩니다.</li>
</ul>
<h2>제4조 (광고와 제휴 링크)</h2>
<ul>
<li>사이트에는 구글 애드센스 광고가 표시될 수 있습니다.</li>
<li>일부 버튼은 쿠팡 파트너스·쿠팡 리워드 프로그램 링크이며, 이를 통해 구매가 이루어지면 사이트 운영자가 일정액의 수수료나 적립금을 받습니다. 이용자가 내는 가격은 같습니다.</li>
<li>광고와 외부 판매처의 상품·서비스에 대한 거래는 이용자와 해당 판매처 사이의 일이며, 사이트는 거래 당사자가 아닙니다.</li>
</ul>
<h2>제5조 (외부 링크)</h2>
<p>사이트는 정부 기관, 제조사, 판매처 등 외부 사이트로 연결되는 링크를 제공합니다. 외부 사이트의 내용과 개인정보 처리는 해당 사이트의 정책을 따릅니다.</p>
<h2>제6조 (저작권)</h2>
<ul>
<li>사이트의 글, 표 구성, 디자인, 계산기 코드의 저작권은 카스펙북에 있습니다. 출처(사이트 이름과 주소)를 밝히면 개인적·비영리적 목적으로 일부를 인용할 수 있습니다.</li>
<li>차량 제원 자체와 제조사 상표·명칭의 권리는 각 제조사에 있습니다.</li>
<li>사이트 내용을 무단으로 대량 복제하거나 자동 수집 프로그램으로 긁어 가는 행위를 금지합니다.</li>
</ul>
<h2>제7조 (이용자의 의무)</h2>
<p>이용자는 사이트 운영을 방해하는 행위(과도한 자동 요청, 보안 취약점 악용, 광고 부정 클릭 등)를 해서는 안 됩니다.</p>
<h2>제8조 (서비스의 변경과 중단)</h2>
<p>사이트는 내용 보완, 시스템 점검, 운영상 필요에 따라 서비스의 일부 또는 전부를 바꾸거나 중단할 수 있습니다.</p>
<h2>제9조 (약관의 변경)</h2>
<p>약관을 바꿀 때는 시행일과 바뀐 내용을 이 페이지에 미리 알립니다.</p>
<h2>제10조 (문의)</h2>
<p>약관과 서비스에 관한 문의는 <a href="contact.html">문의하기</a> 페이지 또는 <a href="mailto:shehd7942@gmail.com">shehd7942@gmail.com</a>으로 보내 주세요.</p>'''

make('contact','문의하기','카스펙북에 규격 오류 제보, 차종·계산기 추가 요청, 제휴 문의를 보내는 방법을 안내합니다.',contact)
make('terms','이용약관','카스펙북 서비스 이용약관입니다. 정보와 계산기 결과의 성격, 광고·제휴 링크, 저작권 등을 안내합니다.',terms)

# 모든 페이지: 파비콘 링크, 메뉴 '안내'에 문의·약관, 바닥글 링크
from make_tools import nav
NAVRE=re.compile(r'<nav class="site-menu v2" aria-label="주요 메뉴">.*?</nav>',re.S)
n=0
for f in [R+'index.html',R+'about.html',R+'privacy.html',R+'contact.html',R+'terms.html']+sorted(glob.glob(R+'cars/*.html'))+sorted(glob.glob(R+'tools/*.html')):
    s=open(f,encoding='utf-8').read(); o=s
    rel=f[len(R):]; prefix='../' if '/' in rel else ''
    cur={'about.html':'about','contact.html':'contact','terms.html':'terms'}.get(rel,'')
    if rel.startswith('tools/'): cur=('tools' if rel=='tools/index.html' else rel[6:-5])
    s=NAVRE.sub(lambda m: nav(prefix,cur),s,count=1)
    if 'rel="icon"' not in s: s=s.replace('</head>',FAV+'</head>',1)
    s=re.sub(r'(<a href="(?:\.\./)?privacy\.html"[^>]*><strong>개인정보처리방침</strong></a>)(?! · <a)',
             lambda m: m.group(1)+' · <a href="%sterms.html" style="color:inherit;text-decoration:underline">이용약관</a> · <a href="%scontact.html" style="color:inherit;text-decoration:underline">문의하기</a>'%(prefix,prefix),s,count=1)
    if s!=o: open(f,'w',encoding='utf-8').write(s); n+=1
print('pages updated',n)
