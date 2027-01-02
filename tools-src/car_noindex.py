"""숫자를 못 채운 칸이 많은 차종 21개를 구글 검색에서만 빼거나(--on) 다시 넣는다(--off 전체, --off 차이름).
2027-01-03 운영자 결정: 애드센스 승인 전까지 뺀다. 빈칸을 채운 차는 먼저 되돌려도 된다.
googlebot 표시라서 네이버 검색과 홈페이지에서는 그대로 보인다. 네이버도 같은 사이트맵을 쓰므로 사이트맵에서는 빼지 않는다."""
import sys
S='byd-atto3 byd-sealion7 byd-dolphin avante-8th gv70-electric bolt-ev filante g90-rg3 ev4 sorento-bl stinger carnival-vq casper-electric g80-electric ioniq9 kona-electric pv5 spark-m300-2011 sportage-km tasman torres-evx'.split()
on='--on' in sys.argv; assert on or '--off' in sys.argv
pick=[a for a in sys.argv[1:] if not a.startswith('--')] or S; assert set(pick)<=set(S),'목록에 없는 차'
M='<meta name="googlebot" content="noindex, follow">\n'
for s in pick:
    f=f'cars/{s}.html'; t=open(f,encoding='utf8').read().replace(M,'')
    if on: t=t.replace('<link rel="canonical"',M+'<link rel="canonical"',1); assert t.count(M)==1
    open(f,'w',encoding='utf8').write(t)
print(len(pick),'on' if on else 'off')
