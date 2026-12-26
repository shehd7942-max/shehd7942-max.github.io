/* 카스펙북 — 정비소·검사소 찾기 (공공데이터포털 표준데이터) */
(function () {
  'use strict';
  var root = document.getElementById('places');
  if (!root) return;
  var MODE = root.getAttribute('data-mode'); // shops | inspect
  var $ = function (id) { return document.getElementById(id); };
  var selSido = $('pl-sido'), selSgg = $('pl-sgg'), selKind = $('pl-kind'), inpQ = $('pl-q');
  var list = $('pl-list'), info = $('pl-info'), more = $('pl-more'), near = $('pl-near');
  var TYPE = { 1: '종합정비', 2: '소형 종합정비', 3: '전문정비(카센터)', 4: '원동기 정비', 99: '기타' };
  var regions = [], rows = [], shown = 0, PAGE = 30, here = null, cache = {};

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function km(a, b, c, d) { var R = 6371, x = (c - a) * Math.PI / 180, y = (d - b) * Math.PI / 180;
    var h = Math.sin(x / 2) * Math.sin(x / 2) + Math.cos(a * Math.PI / 180) * Math.cos(c * Math.PI / 180) * Math.sin(y / 2) * Math.sin(y / 2);
    return 2 * R * Math.asin(Math.sqrt(h)); }
  function getJSON(url) { if (cache[url]) return Promise.resolve(cache[url]);
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (j) { cache[url] = j; return j; }); }

  // 공통 행 모양: {name, kind, sgg, addr, tel, hours, lat, lng, tags}
  function norm(r) {
    if (MODE === 'shops') return { name: r[0], kind: r[1], sgg: r[2], addr: r[3], tel: r[4], hours: r[5], lat: r[6], lng: r[7], alat: r[8], alng: r[9], tags: [TYPE[r[1]] || '정비'] };
    return { name: r[0], kind: r[1], sido: r[2], sgg: r[3], addr: r[4], tel: r[5], hours: r[6], tags: [r[1] === '공공' ? '공단 검사소' : '지정 정비업체'].concat(r[7]), kinds: r[7], lat: r[8], lng: r[9] };
  }

  function fillSgg(names) {
    selSgg.innerHTML = '<option value="">전체 시·군·구</option>' + names.map(function (n) { return '<option>' + esc(n) + '</option>'; }).join('');
  }

  var all = [];
  function loadSido(code) {
    info.textContent = '불러오는 중입니다…'; list.innerHTML = ''; more.hidden = true;
    if (MODE === 'shops') {
      var reg = regions.filter(function (r) { return r.code === code; })[0];
      fillSgg(reg ? reg.sgg : []);
      return getJSON('data/shops/' + code + '.json').then(function (j) { all = j.map(norm); apply(); });
    }
    all = inspectAll.filter(function (r) { return r.sido === code; });
    var s = {}; all.forEach(function (r) { s[r.sgg] = 1; }); fillSgg(Object.keys(s).sort());
    apply(); return Promise.resolve();
  }

  function apply() {
    var sgg = selSgg.value, kind = selKind.value, q = inpQ.value.trim().replace(/\s+/g, '');
    rows = all.filter(function (r) {
      if (sgg && r.sgg !== sgg) return false;
      if (kind) { if (MODE === 'shops' && String(r.kind) !== kind) return false; if (MODE === 'inspect' && r.kinds.indexOf(kind) < 0) return false; }
      if (q && (r.name + r.addr).replace(/\s+/g, '').indexOf(q) < 0) return false;
      return true;
    });
    if (here) {
      rows.forEach(function (r) { r.d = (r.lat && r.lng) ? km(here[0], here[1], r.lat, r.lng) : (r.alat ? km(here[0], here[1], r.alat, r.alng) : 9999); r.about = !r.lat && !!r.alat; });
      rows.sort(function (a, b) { return a.d - b.d; });
    }
    shown = 0; list.innerHTML = '';
    info.textContent = rows.length ? (rows.length.toLocaleString('ko-KR') + '곳' + (here ? ' · 내 위치에서 가까운 순' : '')) : '조건에 맞는 곳이 없어요. 시·군·구를 "전체"로 바꾸거나 검색어를 지워 보세요.';
    var low = document.getElementById('pl-low'); if (low) low.remove();
    if (MODE === 'shops' && sgg) {
      var tot = all.filter(function (r) { return r.sgg === sgg; }).length;
      if (tot < 40 && /시$/.test(sgg) && !/구$/.test(sgg) && selSido.value === 'gyeonggi' && sgg === '의정부시') {
        var p = document.createElement('p'); p.id = 'pl-low'; p.className = 'pl-info';
        p.innerHTML = '<b>참고:</b> 공공데이터 원본에 ' + esc(sgg) + ' 업체가 ' + tot + '곳만 올라와 있어 실제보다 훨씬 적게 보입니다. 원본 자료 자체가 적어서, 사이트에서 임의로 채울 수 없습니다. 지도 앱에서 "' + esc(sgg.replace(/시$/, '')) + ' 카센터"로 함께 찾아보세요.';
        info.parentNode.insertBefore(p, info.nextSibling);
      }
    }
    var ab = document.getElementById('pl-about'); if (ab) ab.remove();
    if (MODE === 'shops' && (/^화성시/.test(sgg) || (here && rows.slice(0, 30).some(function (r) { return r.about; })))) {
      var pa = document.createElement('p'); pa.id = 'pl-about'; pa.className = 'pl-info';
      pa.innerHTML = '<b>참고:</b> 화성시는 공공데이터 원본의 위치가 맞지 않아, 거리를 읍·면·구 기준으로 어림해 "약"으로 보여 줍니다. 정확한 위치는 "지도 보기"를 눌러 주소로 확인하세요.';
      info.parentNode.insertBefore(pa, info.nextSibling);
    }
    page();
  }

  function card(r) {
    var map = (r.lat && r.lng) ? 'https://map.kakao.com/link/map/' + encodeURIComponent(r.name) + ',' + r.lat + ',' + r.lng
      : 'https://map.kakao.com/link/search/' + encodeURIComponent(r.addr);
    var telBtn = r.tel ? '<a class="btn btn-primary pl-btn" href="tel:' + esc(r.tel.replace(/[^0-9]/g, '')) + '">전화하기</a>' : '';
    return '<li class="pl-card"><div class="pl-top"><strong class="pl-name">' + esc(r.name) + '</strong>' +
      (r.d != null && r.d < 9999 ? '<span class="pl-dist">' + (r.about ? '약 ' + Math.max(1, Math.round(r.d)) + 'km' : r.d < 1 ? Math.round(r.d * 1000) + 'm' : r.d.toFixed(1) + 'km') + '</span>' : '') + '</div>' +
      '<p class="pl-tags">' + r.tags.map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('') + '</p>' +
      '<p class="pl-addr">' + esc(r.addr) + '</p>' +
      (r.hours ? '<p class="pl-hours">운영 ' + esc(r.hours) + '</p>' : '') +
      (r.tel ? '<p class="pl-tel">☎ ' + esc(r.tel) + '</p>' : '') +
      '<p class="pl-actions">' + telBtn + '<a class="btn btn-line pl-btn" href="' + map + '" target="_blank" rel="noopener">지도 보기</a></p></li>';
  }
  function page() {
    var next = rows.slice(shown, shown + PAGE);
    list.insertAdjacentHTML('beforeend', next.map(card).join(''));
    shown += next.length; more.hidden = shown >= rows.length;
    if (!more.hidden) more.textContent = '더 보기 (' + (rows.length - shown).toLocaleString('ko-KR') + '곳 남음)';
  }

  function nearestSido(lat, lng) {
    var best = null, bd = 1e9;
    regions.forEach(function (r) { if (r.lat == null) return; var d = km(lat, lng, r.lat, r.lng); if (d < bd) { bd = d; best = r.code; } });
    return best;
  }

  near.addEventListener('click', function () {
    if (!navigator.geolocation) { info.textContent = '이 기기에서는 위치 찾기를 쓸 수 없어요. 지역을 직접 골라 주세요.'; return; }
    info.textContent = '내 위치를 확인하는 중입니다… (위치 허용 창이 뜨면 "허용"을 눌러 주세요)';
    navigator.geolocation.getCurrentPosition(function (p) {
      here = [p.coords.latitude, p.coords.longitude];
      var code = nearestSido(here[0], here[1]) || selSido.value;
      selSido.value = code; selSgg.value = ''; loadSido(code).then(function () { info.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
    }, function () { info.textContent = '위치를 가져오지 못했어요. 지역을 직접 골라 주세요.'; }, { timeout: 10000, maximumAge: 600000 });
  });
  selSido.addEventListener('change', function () { here = null; loadSido(selSido.value); });
  [selSgg, selKind].forEach(function (el) { el.addEventListener('change', apply); });
  var t; inpQ.addEventListener('input', function () { clearTimeout(t); t = setTimeout(apply, 250); });
  more.addEventListener('click', page);

  var inspectAll = [];
  (MODE === 'shops' ? getJSON('data/shops/index.json') : getJSON('data/inspect.json')).then(function (j) {
    $('pl-updated').textContent = j.updated;
    if (MODE === 'shops') { regions = j.regions; }
    else {
      inspectAll = j.rows.map(norm);
      var c = {}; inspectAll.forEach(function (r) { (c[r.sido] = c[r.sido] || []).push(r); });
      regions = j.regions.map(function (g) { var a = c[g.code] || []; var la = a.filter(function (r) { return r.lat; });
        return { code: g.code, name: g.name, count: a.length, lat: la.length ? la.reduce(function (s, r) { return s + r.lat; }, 0) / la.length : null, lng: la.length ? la.reduce(function (s, r) { return s + r.lng; }, 0) / la.length : null }; });
    }
    selSido.innerHTML = regions.map(function (r) { return '<option value="' + r.code + '">' + esc(r.name) + ' (' + r.count.toLocaleString('ko-KR') + '곳)</option>'; }).join('');
    var qs = new URLSearchParams(location.search), want = qs.get('sido');
    if (want && regions.some(function (r) { return r.code === want; })) selSido.value = want;
    loadSido(selSido.value).then(function () {
      var g = qs.get('sgg'), k = qs.get('kind');
      if (g) selSgg.value = g;
      if (k) selKind.value = k;
      if (g || k) apply();
    });
  }).catch(function () { info.textContent = '목록을 불러오지 못했어요. 잠시 뒤 새로고침해 주세요.'; });
})();
