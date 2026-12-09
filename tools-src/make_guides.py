# -*- coding: utf-8 -*-
# 카스펙북 '자동차 상식' 안내 글 만들기: guides/*.html, guides/index.html
# 틀은 지금 사이트의 tools/used-car.html(머리말·메뉴·바닥글)을 그대로 빌려 씁니다.
# 사용법: python3 tools-src/make_guides.py   (저장소 맨 위 폴더에서)
import os, re, json, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guides_content import GUIDES
R = os.environ.get('SITE', os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/')
SITE = 'https://carspecbook.com/'
tpl = open(R + 'tools/used-car.html', encoding='utf-8').read()

def page(title, desc, url, main_html, ld, current):
    s = tpl
    head_old = s[s.index('<title>'):s.index('<meta property="og:site_name" content="카스펙북">')]
    head_new = ('<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n'
                '<meta property="og:image" content="https://carspecbook.com/og-image.png">\n<meta property="og:image:width" content="1200">\n'
                '<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n'
                '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
                '<meta property="og:type" content="article">\n<meta property="og:url" content="%s">\n') % (
                    html.escape(title), html.escape(desc), url, html.escape(title), html.escape(desc), url)
    s = s.replace(head_old, head_new)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False), s, count=1, flags=re.S)
    s = s[:s.index('<main id="main">')] + main_html + s[s.index('</main>') + len('</main>'):]
    # 계산기 전용 스크립트는 빼고 main.js만 남김
    s = re.sub(r'<script src="\.\./js/(?:car-db|tools)\.js\?v=\d+"[^>]*></script>\s*', '', s)
    # 메뉴: 계산기 '중고차 시세' 표시 해제, '자동차 상식' 표시
    s = s.replace('used-car.html" aria-current="page">', 'used-car.html">')
    s = s.replace('<a href="../guides/index.html">자동차 상식</a>', '<a href="../guides/index.html" aria-current="page">자동차 상식</a>')
    return s

def src_list(sources):
    if not sources:
        return ''
    return '<h2>참고한 자료</h2><ul class="src-list">' + ''.join(
        '<li><a href="%s" target="_blank" rel="noopener">%s</a> — %s</li>' % (u, n, w) for n, u, w in sources) + '</ul>'

def others(slug):
    return '<h2>다른 글도 읽어 보세요</h2><ul>' + ''.join(
        '<li><a href="%s.html">%s</a></li>' % (g['slug'], g['h1']) for g in GUIDES if g['slug'] != slug) + '</ul>'

os.makedirs(R + 'guides', exist_ok=True)
for g in GUIDES:
    url = SITE + 'guides/%s.html' % g['slug']
    rel = ''.join('<a class="btn-link" href="%s">%s →</a>' % (u, t) for u, t in g['related'])
    main = ('<main id="main"><div class="wrap doc guide">'
            '<p class="crumb"><a href="/">홈</a> › <a href="index.html">자동차 상식</a></p>'
            '<h1>%s</h1><p class="checked-line">작성·최종 확인 %s · 카스펙북</p>'
            '<p class="guide-lead">%s</p>%s'
            '<div class="guide-links">%s</div>%s'
            '<p class="guide-foot">이 글은 공개된 제조사 설명서와 공공기관 안내를 바탕으로 카스펙북이 직접 정리했습니다. 연식·트림·지역에 따라 다를 수 있으니 내 차 취급설명서와 관할 기관 안내를 마지막으로 확인하세요.</p>'
            '%s</div></main>') % (g['h1'], g['date'], g['lead'], g['body'], rel, src_list(g['sources']), others(g['slug']))
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g['h1'], "description": g['desc'],
          "datePublished": g['date'], "dateModified": g['date'], "inLanguage": "ko-KR", "mainEntityOfPage": url,
          "image": "https://carspecbook.com/og-image.png",
          "author": {"@type": "Organization", "name": "카스펙북", "url": SITE},
          "publisher": {"@type": "Organization", "name": "카스펙북", "logo": {"@type": "ImageObject", "url": SITE + "icon-512.png"}}}
    open(R + 'guides/%s.html' % g['slug'], 'w', encoding='utf-8').write(page(g['title'], g['desc'], url, main, ld, g['slug']))

# 목록 페이지
items = ''.join('<li class="guide-item"><a href="%s.html"><strong>%s</strong><span>%s</span></a></li>' % (
    g['slug'], g['h1'], html.escape(g['desc'])) for g in GUIDES)
main = ('<main id="main"><div class="wrap doc guide">'
        '<p class="crumb"><a href="/">홈</a> › 자동차 상식</p>'
        '<h1>자동차 상식</h1><p class="guide-lead">정비소에 가기 전, 세금 내기 전에 알아 두면 돈과 시간을 아끼는 이야기를 쉬운 말로 정리했습니다. 모든 글은 제조사 설명서와 공공기관 안내를 확인하고 썼습니다.</p>'
        '<ul class="guide-list">%s</ul></div></main>') % items
url = SITE + 'guides/index.html'
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "자동차 상식 | 카스펙북", "url": url, "inLanguage": "ko-KR"}
open(R + 'guides/index.html', 'w', encoding='utf-8').write(page('자동차 상식 | 엔진오일·자동차세·검사·공기압 안내 글 | 카스펙북',
    '엔진오일 교체 주기, 자동차세 연납, 정기검사와 과태료, 겨울철 타이어 공기압, 와이퍼·에어컨 필터 셀프 교체, 유류세 인하까지 카스펙북이 직접 정리한 자동차 상식 글 모음입니다.', url, main, ld, 'index'))
print('guides', len(GUIDES))
