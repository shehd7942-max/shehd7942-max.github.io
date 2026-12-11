# 애드센스 코드와 ads.txt가 그대로 있는지 확인한다. 하나라도 빠지면 실패(종료 코드 1).
import glob, os, sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TAG = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2538604109010330"\n'
       '     crossorigin="anonymous"></script>')
ADS = 'google.com, pub-2538604109010330, DIRECT, f08c47fec0942fa0'

bad = []
for f in sorted(glob.glob('**/*.html', recursive=True)):
    if f.startswith(('google', 'tools-src')):
        continue
    s = open(f, encoding='utf-8').read()
    head = s.split('</head>')[0]
    if head.count(TAG) != 1:
        bad.append(f)
ok_ads = os.path.exists('ads.txt') and open('ads.txt').read().strip() == ADS

if bad:
    print('애드센스 코드가 없거나 바뀐 페이지:', len(bad))
    for f in bad[:20]:
        print('  ', f)
if not ok_ads:
    print('ads.txt 가 없거나 내용이 바뀌었습니다')
if bad or not ok_ads:
    sys.exit(1)
print('애드센스 코드 OK')
