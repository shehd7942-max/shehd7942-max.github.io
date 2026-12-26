/* 고속도로 통행료 계산기 (2026-12-27)
   - 요금: 한국도로공사 통행요금조회 자료(2026-06-30)
   - 출발지·목적지 근처 톨게이트를 여러 곳 견줘, 걸리는 시간이 짧은 조합을 고른다. 입력값은 서버로 보내지 않는다. */
(function (root) {
  'use strict';
  var D36 = '0123456789abcdefghijklmnopqrstuvwxyz';
  /* ---------- 계산 (화면과 상관없는 부분) ---------- */
  function Engine(idx, mats) {
    var T = idx.tg, n = T.length;
    function km(a, b) { var x = (a[0] - b[0]) * 0.0889, y = (a[1] - b[1]) * 0.111; return Math.sqrt(x * x + y * y); }
    function pos(i) { return [T[i][1], T[i][2]]; }
    function fare(i, j, c) {
      if (i === j) return 0;
      if (i > j) { var t = i; i = j; j = t; }
      var s = mats[c || 1]; if (!s) return 0;
      var p = 2 * (i * n - i * (i + 1) / 2 + (j - i - 1));
      return (D36.indexOf(s.charAt(p)) * 36 + D36.indexOf(s.charAt(p + 1))) * 100;
    }
    var hubs = []; T.forEach(function (t, i) { if (t[3] & 2) hubs.push(i); });
    /* 톨게이트까지 가는 시간(분): 시내 10km 는 시속 30km, 그 뒤는 50km 로 어림 */
    function access(d) { d *= 1.3; return d <= 10 ? d * 2 : 20 + (d - 10) * 1.2; }
    /* 고속도로 구간 시간: 직선거리와 요금으로 어림한 거리 중 큰 쪽 (멀리 돌아가는 길을 거르기 위해) */
    function leg(i, j) {
      var f = fare(i, j, 1); if (!f) return Infinity;
      var d = km(pos(i), pos(j)) * 1.15, by = Math.max(0, (f - 900) / 44.3) * 0.9;
      return Math.max(d, by) / 95 * 60 + 2 + f / 1000 * 0.6;
    }
    /* 도심에서 고속화된 길로 바로 이어지는 본선 요금소는 가는 시간을 줄여 준다 */
    var MAIN = {
      '서울': function (p) { return p[1] > 4430 ? 0.55 : 1; }, '서서울': function (p) { return p[1] > 4440 && p[0] > 2790 ? 0.7 : 1; },
      '동서울': function (p) { return p[1] > 4500 && p[0] < 3230 ? 0.7 : 1; }, '남양주': function (p) { return p[0] < 3230 ? 0.75 : 1; },
      '부산': function (p) { return p[1] < 2275 ? 0.75 : 1; }
    };
    function acc(i, d, p) { var m = MAIN[T[i][0]]; return access(d) * (m ? m(p) : 1); }
    function near(p, k) {
      return T.map(function (t, i) { return [i, km(p, pos(i))]; }).filter(function (x) { return (T[x[0]][3] & 1) && x[1] < 80; })
        .sort(function (a, b) { return a[1] - b[1]; }).slice(0, k || 18);
    }
    /* 톨게이트 두 곳 사이: 바로 가거나, 요금을 나눠 받는 곳(hub)을 한두 번 거친다 */
    function link(a, b) {
      var best = { t: leg(a, b), path: [a, b] };
      if (isFinite(best.t)) return best; /* 요금표에 바로 있는 구간은 그 값을 그대로 쓴다 */
      var da = {}, i, j, x;
      for (i = 0; i < hubs.length; i++) { x = hubs[i]; if (x !== a && x !== b) da[x] = leg(a, x); }
      for (i = 0; i < hubs.length; i++) {
        x = hubs[i]; if (x === a || x === b || !isFinite(da[x])) continue;
        var t = da[x] + leg(x, b) + 4; if (t < best.t - 0.01) best = { t: t, path: [a, x, b] };
      }
      if (!isFinite(best.t)) for (i = 0; i < hubs.length; i++) for (j = 0; j < hubs.length; j++) {
        x = hubs[i]; var y = hubs[j]; if (x === y || x === a || y === a || x === b || y === b || !isFinite(da[x])) continue;
        var u = da[x] + leg(x, y) + leg(y, b) + 8; if (u < best.t) best = { t: u, path: [a, x, y, b] };
      }
      return best;
    }
    function total(path, c) { var s = 0; for (var i = 1; i < path.length; i++) s += fare(path[i - 1], path[i], c); return s; }
    function plan(from, to) {
      var A = near(from), B = near(to), R = [];
      var local = km(from, to) * 1.35 / 45 * 60;
      A.forEach(function (a) { B.forEach(function (b) {
        if (a[0] === b[0]) return;
        var l = link(a[0], b[0]); if (!isFinite(l.t)) return;
        R.push({ path: l.path, time: acc(a[0], a[1], from) + l.t + acc(b[0], b[1], to), da: a[1], db: b[1] });
      }); });
      R.sort(function (x, y) { return x.time - y.time; });
      return { local: local, routes: R };
    }
    return { plan: plan, fare: fare, link: link, total: total, km: km, T: T };
  }
  root.TollEngine = Engine;
  if (typeof document === 'undefined') return;

  /* ---------- 화면 ---------- */
  var $ = function (id) { return document.getElementById(id); };
  var form = $('toll-form'); if (!form) return;
  var BASE = '../data/toll/', V = '?v=20260630';
  var mats = {}, idx, eng, places, openMap = {}, state = {}, last = null;
  var won = function (n) { return n.toLocaleString('ko-KR') + '원'; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var get = function (f) { return fetch(BASE + f + V).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); };
  var loading = null;
  function load() {
    return loading || (loading = Promise.all([get('index.json'), get('places.json'), get('c1.json')]).then(function (r) {
      idx = r[0]; mats[1] = r[2]; eng = Engine(idx, mats);
      places = r[1].map(function (p) { return { n: p[0], p: [p[1], p[2]] }; });
      idx.tg.forEach(function (t, i) { if (t[3] & 1) places.push({ n: t[0].replace(/\(.*/, '') + ' 톨게이트', p: [t[1], t[2]], tg: i }); });
      idx.open.forEach(function (o) { openMap[o[0]] = o; });
      $('toll-open').innerHTML = '<option value="">없음 / 모르겠음</option>' + idx.open.map(function (o) { return '<option value="' + esc(o[0]) + '">' + esc(o[0]) + ' (승용차 ' + won(o[1] * 100) + ')</option>'; }).join('');
    }).catch(function (e) { loading = null; throw e; }));
  }
  var norm = function (s) { return s.replace(/\s+/g, '').toLowerCase(); };
  function find(q) {
    q = norm(q).replace(/(tg|ic|나들목|요금소)$/, '톨게이트'); if (!q) return [];
    var parts = q, R = [];
    for (var i = 0; i < places.length; i++) {
      var x = norm(places[i].n), k = x.indexOf(parts), w;
      if (k < 0) continue;
      var words = places[i].n.split(' '), tail = norm(words[words.length - 1]);
      w = (x === q ? 0 : tail === q ? 1 : tail.replace(/[시군구]$/, '') === q ? 2 : words.some(function (z) { return norm(z).replace(/[시군구]$/, '') === q; }) ? 3 : tail.indexOf(q) === 0 ? 4 : 6) + words.length * 0.3 + (places[i].tg !== undefined ? 0.8 : 0);
      R.push([w, places[i]]);
    }
    return R.sort(function (a, b) { return a[0] - b[0]; }).slice(0, 8).map(function (r) { return r[1]; });
  }
  function box(key) {
    var inp = $('toll-' + key), list = $('toll-' + key + '-list'), cur = -1, items = [];
    function close() { list.hidden = true; inp.setAttribute('aria-expanded', 'false'); cur = -1; inp.removeAttribute('aria-activedescendant'); }
    function pick(p) { state[key] = p; inp.value = p.n; close(); }
    function draw() {
      items = find(inp.value);
      if (!items.length) { list.innerHTML = '<li class="tl-none">찾는 곳이 없습니다. 시·군·구나 읍·면·동 이름으로 넣어 보세요.</li>'; list.hidden = !inp.value.trim(); return; }
      list.innerHTML = items.map(function (p, i) { return '<li role="option" id="toll-' + key + '-o' + i + '" data-i="' + i + '" aria-selected="' + (i === cur) + '">' + esc(p.n) + '</li>'; }).join('');
      list.hidden = false; inp.setAttribute('aria-expanded', 'true');
    }
    inp.addEventListener('focus', function () { load().catch(function () {}); inp.select(); });
    inp.addEventListener('input', function () { state[key] = null; cur = -1; load().then(draw).catch(fail); });
    inp.addEventListener('keydown', function (e) {
      if (list.hidden || !items.length) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); cur = (cur + (e.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length; if (cur < 0) cur = 0; draw2(); }
      else if (e.key === 'Enter' && cur >= 0) { e.preventDefault(); pick(items[cur]); }
      else if (e.key === 'Escape') close();
    });
    function draw2() { [].forEach.call(list.children, function (li, i) { li.setAttribute('aria-selected', i === cur); }); inp.setAttribute('aria-activedescendant', 'toll-' + key + '-o' + cur); }
    list.addEventListener('mousedown', function (e) { var li = e.target.closest('[data-i]'); if (li) { e.preventDefault(); pick(items[+li.dataset.i]); } });
    inp.addEventListener('blur', function () { setTimeout(close, 150); });
    return { pick: pick };
  }
  var boxes = { from: box('from'), to: box('to') };
  var out = $('toll-out');
  function msg(t) { out.innerHTML = '<p class="note note-warn" role="alert">' + t + '</p>'; }
  function fail() { msg('요금 자료를 불러오지 못했습니다. 인터넷 연결을 확인하고 다시 눌러 주세요.'); }
  function resolve(key) { if (state[key]) return state[key]; var r = find($('toll-' + key).value); if (r.length) { boxes[key].pick(r[0]); return r[0]; } return null; }

  $('toll-here').addEventListener('click', function () {
    if (!navigator.geolocation) return msg('이 브라우저에서는 현재 위치를 쓸 수 없습니다. 출발지를 직접 넣어 주세요.');
    navigator.geolocation.getCurrentPosition(function (g) {
      boxes.from.pick({ n: '현재 위치', p: [(g.coords.longitude - 124) * 1000, (g.coords.latitude - 33) * 1000] });
    }, function () { msg('위치를 가져오지 못했습니다. 위치 사용을 허용하거나 출발지를 직접 넣어 주세요.'); }, { timeout: 8000 });
  });
  $('toll-swap').addEventListener('click', function () {
    var a = state.from, b = state.to, x = $('toll-from').value, y = $('toll-to').value;
    state.from = b; state.to = a; $('toll-from').value = y; $('toll-to').value = x;
  });

  function cls() { return +form.querySelector('input[name="toll-c"]:checked').value; }
  function price(path) {
    var c = cls(), f = eng.total(path, c === 6 ? 1 : c);
    var o = openMap[$('toll-open').value]; if (o) f += o[c === 6 ? 1 : c] * 100;
    if (c === 6) f = f / 2;
    return f;
  }
  /* 전기·수소차 할인율: 2026년 30%, 2027년 20%, 2027년 말까지 (유료도로법 시행령 제8조) */
  function evRate() { var y = new Date().getFullYear(); return y <= 2026 ? 0.3 : y === 2027 ? 0.2 : 0; }
  function name(i) { return idx.tg[i][0].replace(/JC$/, ' 분기점'); }
  function hubText(path) { return path.slice(1, -1).map(name).join(', '); }
  function show(path, picked) {
    var c = cls(), base = price(path), round = $('toll-round').checked, wk = $('toll-week').checked && (c === 1 || c === 6), evr = $('toll-ev').checked && c === 1 ? evRate() : 0, about = wk || evr;
    var one = (wk ? base * 1.05 : base) * (1 - evr), sum = one * (round ? 2 : 1);
    var a = state.from ? state.from.n : '출발지', b = state.to ? state.to.n : '목적지';
    var h = '<div class="out-hero" role="status"><p class="oh-label">' + esc(a) + ' → ' + esc(b) + (round ? ' (왕복)' : '') + '</p><p class="oh-value">' + (about ? '약 ' : '') + won(Math.round(sum / (about ? 100 : 1)) * (about ? 100 : 1)) + '</p><p class="oh-sub">' + esc(name(path[0])) + ' 톨게이트 → ' + esc(name(path[path.length - 1])) + ' 톨게이트</p></div>';
    h += '<table class="out-table">';
    for (var i = 1; i < path.length; i++) h += '<tr><th scope="row">' + esc(name(path[i - 1])) + ' → ' + esc(name(path[i])) + '</th><td>' + won(eng.fare(path[i - 1], path[i], c === 6 ? 1 : c) / (c === 6 ? 2 : 1)) + '</td></tr>';
    var o = openMap[$('toll-open').value];
    if (o) h += '<tr><th scope="row">중간 요금소 (' + esc(o[0]) + ')</th><td>' + won(o[c === 6 ? 1 : c] * 100 / (c === 6 ? 2 : 1)) + '</td></tr>';
    if (wk) h += '<tr><th scope="row">주말·공휴일 할증 5%</th><td>약 ' + won(Math.round(base * 0.05 / 10) * 10) + '</td></tr>';
    if (evr) h += '<tr class="minus"><th scope="row">전기·수소차 할인 ' + Math.round(evr * 100) + '%</th><td>약 -' + won(Math.round((wk ? base * 1.05 : base) * evr / 10) * 10) + '</td></tr>';
    if (round) h += '<tr class="total"><th scope="row">왕복 합계</th><td>' + (about ? '약 ' : '') + won(Math.round(sum / (about ? 100 : 1)) * (about ? 100 : 1)) + '</td></tr>';
    h += '</table>';
    if (path.length > 2) h += '<p class="note note-info">민자고속도로가 섞인 길이라 ' + esc(hubText(path)) + '에서 요금이 나뉩니다. 하이패스는 한 번에 합쳐서 빠질 수 있습니다.</p>';
    h += '<h3>톨게이트가 다르면 바꿔 보세요</h3><p>내비가 알려 준 톨게이트와 다르면 직접 고르세요. 요금이 바로 바뀝니다.</p><div class="field-grid">' + sel('a', path[0]) + sel('b', path[path.length - 1]) + '</div>';
    if (last && last.length > 1) {
      h += '<h3>다른 길과 비교</h3><table class="out-table">' + last.map(function (r, i) {
        return '<tr><th scope="row"><button type="button" class="tl-alt" data-r="' + i + '">' + esc(name(r.path[0])) + ' → ' + esc(name(r.path[r.path.length - 1])) + '</button></th><td>' + won(price(r.path)) + '</td></tr>';
      }).join('') + '</table>';
    }
    out.innerHTML = h; state.path = path;
    if (!picked && window.innerWidth < 980) out.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function sel(k, v) {
    return '<div class="field"><label for="tl-' + k + '">' + (k === 'a' ? '들어가는 톨게이트' : '나오는 톨게이트') + '</label><select id="tl-' + k + '">' +
      idx.tg.map(function (t, i) { return [t[0], i, t[3] & 1]; }).filter(function (t) { return t[2] || t[1] === v; }).map(function (t) { return '<option value="' + t[1] + '"' + (t[1] === v ? ' selected' : '') + '>' + esc(t[0]) + '</option>'; }).join('') + '</select></div>';
  }
  out.addEventListener('change', function (e) {
    if (e.target.id !== 'tl-a' && e.target.id !== 'tl-b') return;
    var a = +$('tl-a').value, b = +$('tl-b').value;
    if (a === b) return;
    var l = eng.link(a, b);
    if (!isFinite(l.t)) { var p = document.createElement('p'); p.className = 'note note-warn'; p.textContent = '이 두 톨게이트 사이의 요금은 자료에 없습니다. 다른 톨게이트를 골라 주세요.'; out.appendChild(p); return; }
    show(l.path, true);
  });
  out.addEventListener('click', function (e) { var b = e.target.closest('.tl-alt'); if (b) show(last[+b.dataset.r].path, true); });

  function ready() { var c = cls(), k = c === 6 ? 1 : c; return load().then(function () { return mats[k] ? null : get('c' + k + '.json').then(function (m) { mats[k] = m; }); }); }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    out.innerHTML = '<p>계산하는 중…</p>';
    ready().then(function () {
      if (/제주/.test($('toll-from').value + $('toll-to').value)) return msg('제주도에는 유료 고속도로가 없습니다.');
      var a = resolve('from'), b = resolve('to');
      if (!a || !b) return msg((!a ? '출발지' : '목적지') + '를 찾지 못했습니다. 시·군·구나 읍·면·동 이름(예: 강남구, 해운대구, 속초시)으로 넣어 주세요.');
      var r = eng.plan(a.p, b.p), R = [];
      if (a.tg !== undefined && b.tg !== undefined) { var l = eng.link(a.tg, b.tg); if (isFinite(l.t)) { last = null; return show(l.path); } }
      r.routes.forEach(function (x) { if (R.length < 4 && x.time < r.routes[0].time * 1.25 + 8 && !R.some(function (y) { return y.path[0] === x.path[0] && y.path[y.path.length - 1] === x.path[x.path.length - 1]; }) && !R.some(function (y) { return y.path[0] === x.path[0] && R.length > 1; })) R.push(x); });
      if (!R.length || r.local < R[0].time) {
        last = null;
        return (out.innerHTML = '<div class="out-hero" role="status"><p class="oh-label">' + esc(a.n) + ' → ' + esc(b.n) + '</p><p class="oh-value">통행료가 거의 없는 거리</p><p class="oh-sub">고속도로 톨게이트를 거치지 않고 가는 편이 나아 보입니다.</p></div><p>가까운 거리라 일반 도로나 도시고속도로로 가는 경우가 많습니다. 판교·성남·청계·시흥·인천 같은 중간 요금소를 지나면 승용차 기준 800~1,000원이 나올 수 있습니다.</p>');
      }
      last = R; show(R[0].path);
    }).catch(fail);
  });
  form.addEventListener('change', function () { if (state.path && out.querySelector('.out-table')) ready().then(function () { show(state.path, true); }).catch(fail); });
})(typeof window !== 'undefined' ? window : globalThis);
