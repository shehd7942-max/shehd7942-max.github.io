"""지역별 카센터 16개 페이지를 구글 검색에서 빼거나(--on) 다시 넣는다(--off).
2026-12-29 운영자 결정: 애드센스 승인 전까지 뺀다. 승인되면 --off 로 되돌리고 지역별 내용을 보강한다."""
import sys,glob,re
on='--on' in sys.argv; assert on or '--off' in sys.argv
M='<meta name="robots" content="noindex, follow">\n'; s=open('sitemap.xml',encoding='utf8').read(); n=0
for f in sorted(glob.glob('car-center/*.html')):
    if f.endswith('index.html'): continue
    t=open(f,encoding='utf8').read().replace(M,'')
    if on: t=t.replace('<link rel="canonical"',M+'<link rel="canonical"',1); assert M in t
    open(f,'w',encoding='utf8').write(t); n+=1
    line=re.compile(r'<url><loc>https://carspecbook\.com/'+re.escape(f)+r'</loc>.*?</url>\n')
    s=line.sub('',s)
    if not on: s=s.replace('</urlset>',f'<url><loc>https://carspecbook.com/{f}</loc></url>\n</urlset>')
open('sitemap.xml','w',encoding='utf8').write(s); print(n,'on' if on else 'off')
