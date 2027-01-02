# 카스펙북 작업 규칙 (모든 AI·작업자 공통)

## 절대 규칙: 애드센스 코드는 건드리지 않는다 (2026-12-11, 운영자 지시)
애드센스 심사 중이다. 승인될 때까지, 그리고 운영자가 따로 말하기 전까지 아래 두 가지는 **지우거나 고치거나 옮기지 않는다.**

1. 모든 HTML 페이지 `<head>` 안의 이 코드 (한 글자도 바꾸지 않는다)
   ```html
   <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2538604109010330"
        crossorigin="anonymous"></script>
   ```
2. 루트의 `ads.txt` 파일 내용
   ```
   google.com, pub-2538604109010330, DIRECT, f08c47fec0942fa0
   ```

- 페이지를 새로 만들거나 `<head>`를 통째로 바꿀 때는 위 코드를 그대로 넣는다.
- 커밋 전에 확인: `python3 tools-src/check_adsense.py` (빠진 페이지가 있으면 실패한다)

## 애드센스 승인 뒤에 할 일 (2026-12-29, 운영자 지시)
- 지역별 카센터 16개 페이지(`car-center/*.html`, index 제외)는 승인 전까지 구글 검색에서 빼 둔다 (`noindex`, 사이트맵 제외).
- 승인되면 운영자에게 따로 묻지 않고: 지역마다 다른 내용(공공데이터 숫자)을 보강한 다음 `python3 tools-src/region_noindex.py --off`로 되돌리고 색인을 요청한다.
- 빈칸이 많은 차종 21개는 승인 전까지 구글 검색에서만 빼 둔다 (`tools-src/car_noindex.py`, 2027-01-03 운영자 동의). 승인되거나 빈칸을 채우면 `--off`로 되돌린다.
