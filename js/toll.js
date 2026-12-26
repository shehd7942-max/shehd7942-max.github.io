/* 고속도로 통행료 계산기 (2026-12-27)
   - 요금: 한국도로공사 통행요금조회 자료(2026-06-30) + 민자고속도로 운영사 요금표(data/toll/private.json)
   - 출발지·목적지 근처 톨게이트를 여러 곳 견줘, 걸리는 시간이 짧은 조합을 고른다. 입력값은 서버로 보내지 않는다. */
(function (root) {
  'use strict';
  var D36 = '0123456789abcdefghijklmnopqrstuvwxyz';
  /* ---------- 계산 (화면과 상관없는 부분) ---------- */
  function Engine(idx, mats, priv) {
    var n = idx.tg.length, T = idx.tg.concat(priv ? priv.x : []);
    function km(a, b) { var x = (a[0] - b[0]) * 0.0889, y = (a[1] - b[1]) * 0.111; return Math.sqrt(x * x + y * y); }
    function pos(i) { return [T[i][1], T[i][2]]; }
    /* 민자·수도권순환 구간: 두 나들목 사이 요금을 하나씩 적어 둔 표 */
    var adj = {}, LEG = {};
    (priv ? priv.legs : []).forEach(function (l) { (adj[l[0]] = adj[l[0]] || []).push([l[1], l]); (adj[l[1]] = adj[l[1]] || []).push([l[0], l]); LEG[l[0] + '-' + l[1]] = LEG[l[1] + '-' + l[0]] = l; });
    function info(i, j) { return LEG[i + '-' + j] || null; }
    function fare(i, j, c) {
      if (i === j) return 0;
      if (i >= n || j >= n) { var q = info(i, j); return q ? q[3][(c || 1) - 1] * 100 : 0; }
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
      '88JC(올림픽대로)': function (p) { return p[0] > 2850 ? 0.6 : 1; }, '북로JC(방화대교)': function (p) { return p[0] > 2850 && p[1] > 4540 ? 0.6 : 1; },
      '부산': function (p) { return p[1] < 2275 ? 0.75 : 1; }
    };
    function acc(i, d, p) { var m = MAIN[T[i][0]]; return access(d) * (m ? m(p) : 1); }
    function near(p, k) {
      return T.map(function (t, i) { return [i, km(p, pos(i))]; }).filter(function (x) { return x[0] < n && (T[x[0]][3] & 1) && x[1] < 80; })
        .sort(function (a, b) { return a[1] - b[1]; }).slice(0, k || 18);
    }
    function nearX(p) {
      return T.map(function (t, i) { return [i, km(p, pos(i))]; }).filter(function (x) { return x[0] >= n && T[x[0]][3] && x[1] < (/^(88|북로)/.test(T[x[0]][0]) ? 40 : 22); })
        .sort(function (a, b) { return a[1] - b[1]; }).filter(function (x, i) { return i < 10 || x[1] >= 22 || /^(88|북로)/.test(T[x[0]][0]); });
    }
    /* 본선 요금소에서 곧장 수도권순환으로 되돌아 나가는 길은 없다 */
    function odd(p) { return p.length > 2 && ((p[0] < n && p[1] >= n && T[p[1]][3] === 0) || (p[p.length - 1] < n && p[p.length - 2] >= n && T[p[p.length - 2]][3] === 0)); }
    /* 민자·수도권순환 안에서 가장 빠른 길. 한국도로공사 톨게이트에 닿으면 거기서 멈춘다 */
    var memo = {};
    function spread(a) {
      if (memo[a]) return memo[a];
      var D = {}, done = {}; D[a] = { t: 0, path: [a] };
      for (;;) {
        var u = -1; for (var k in D) if (!done[k] && (u < 0 || D[k].t < D[u].t)) u = +k;
        if (u < 0) break; done[u] = 1; if (u < n) continue;
        (adj[u] || []).forEach(function (e) {
          var t = D[u].t + e[1][2] / 85 * 60 + 1.5 + e[1][3][0] / 10 * 0.6;
          if (!D[e[0]] || t < D[e[0]].t - 1e-9) D[e[0]] = { t: t, path: D[u].path.concat(e[0]) };
        });
      }
      return (memo[a] = D);
    }
    function link(a, b) {
      if (a < n && b < n) return linkK(a, b);
      if (a < n) { var r = link(b, a); return { t: r.t, path: r.path.slice().reverse() }; }
      var S = spread(a), best = S[b] || { t: Infinity, path: [a, b] };
      if (b < n) for (var g in S) if (+g < n && +g !== b) { var l = linkK(+g, b), t = S[g].t + l.t + 1; if (t < best.t) best = { t: t, path: S[g].path.concat(l.path.slice(1)) }; }
      return best;
    }
    /* 톨게이트 두 곳 사이: 바로 가거나, 요금을 나눠 받는 곳(hub)을 한두 번 거친다 */
    function linkK(a, b) {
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
      var AX = nearX(from), BX = nearX(to);
      function mix(P, Q, kind) {
        P.forEach(function (a) { Q.forEach(function (b) {
          if (a[0] === b[0]) return;
          var l = link(a[0], b[0]); if (!isFinite(l.t) || !total(l.path, 1) || odd(l.path)) return;
          R.push({ path: l.path, time: acc(a[0], a[1], from) + l.t + acc(b[0], b[1], to), da: a[1], db: b[1], x: kind });
        }); });
      }
      mix(AX, BX, 1);
      /* 한쪽만 민자 나들목인 길은, 그쪽 근처에 한국도로공사 톨게이트가 없을 때만 본다 */
      if (!A.length || A[0][1] > 12) mix(AX, B, 2);
      if (!B.length || B[0][1] > 12) mix(A, BX, 2);
      R.sort(function (x, y) { return x.time - y.time; });
      /* 걸리는 시간이 2분 안쪽으로 비슷하면 싼 길을 앞에 둔다 */
      if (R.length) { var t0 = R[0].time, c = R.filter(function (x) { return x.time <= t0 + 2; }).sort(function (x, y) { return total(x.path, 1) - total(y.path, 1) || x.time - y.time; })[0]; R.splice(R.indexOf(c), 1); R.unshift(c); }
      return { local: local, routes: R };
    }
    return { plan: plan, fare: fare, link: link, total: total, km: km, T: T, n: n, info: info };
  }
  root.TollEngine = Engine;
  if (typeof document === 'undefined') return;

  /* ---------- 화면 ---------- */
  var $ = function (id) { return document.getElementById(id); };
  var form = $('toll-form'); if (!form) return;
  var BASE = '../data/toll/', V = '?v=20261227b';
  var mats = {}, idx, priv, eng, places, openMap = {}, state = {}, last = null;
  var won = function (n) { return n.toLocaleString('ko-KR') + '원'; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var get = function (f) { return fetch(BASE + f + V).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); };
  var loading = null;
  function load() {
    return loading || (loading = Promise.all([get('index.json'), get('places.json'), get('c1.json'), get('private.json')]).then(function (r) {
      idx = r[0]; mats[1] = r[2]; priv = r[3]; eng = Engine(idx, mats, priv);
      places = r[1].map(function (p) { return { n: p[0], p: [p[1], p[2]] }; });
      idx.tg.forEach(function (t, i) { if (t[3] & 1) places.push({ n: gname(i), p: [t[1], t[2]], tg: i }); });
      priv.x.forEach(function (t, i) { if (t[3]) places.push({ n: gname(idx.tg.length + i), p: [t[1], t[2]], tg: idx.tg.length + i }); });
      idx.open = idx.open.concat(priv.open);
      idx.open.forEach(function (o) { openMap[o[0]] = o; });
      $('toll-open').innerHTML = '<option value="">없음 / 모르겠음</option>' + idx.open.map(function (o) { return '<option value="' + esc(o[0]) + '">' + esc(o[0]) + ' (승용차 ' + won(o[1] * 100) + ')</option>'; }).join('');
      var gr = {}, gn = []; priv.bridge.forEach(function (b, i) { if (!gr[b[0]]) { gr[b[0]] = ''; gn.push(b[0]); } gr[b[0]] += '<option value="' + i + '">' + esc(b[1]) + ' (승용차 ' + won(b[2]) + ')</option>'; });
      $('toll-bridge').innerHTML = '<option value="">없음</option>' + gn.map(function (g) { return '<optgroup label="' + g + '">' + gr[g] + '</optgroup>'; }).join('');
    }).catch(function (e) { loading = null; throw e; }));
  }
  var norm = function (s) { return s.replace(/\s+/g, '').toLowerCase(); };
  function find(q) {
    q = norm(q); var gate = /(tg|ic|나들목|요금소|톨게이트)$/.test(q); q = q.replace(/(tg|ic|나들목|요금소|톨게이트)$/, ''); if (!q) return [];
    var parts = q, R = [];
    for (var i = 0; i < places.length; i++) {
      var x = norm(places[i].n), k = x.indexOf(parts), w;
      if (k < 0 || (gate && places[i].tg === undefined)) continue;
      var words = places[i].n.replace(/(TG|IC)(?=$|\()/, places[i].tg === undefined ? '$1' : '').split(' '), tail = norm(words[words.length - 1]);
      w = (x === q ? 0 : tail === q ? 1 : tail.replace(/[시군구]$/, '') === q ? 2 : words.some(function (z) { return norm(z).replace(/[시군구]$/, '') === q; }) ? 3 : tail.indexOf(q) === 0 ? 4 : 6) + words.length * 0.3 + (places[i].tg !== undefined && !gate ? 3 : 0);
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
  /* 시·도 유료 다리·터널: 할증과 전기차 할인은 곳마다 달라 넣지 않는다 */
  function bridge() { var b = $('toll-bridge').value; return b === '' ? null : priv.bridge[+b]; }
  function bridgeFee() { var b = bridge(); return b ? b[cls() === 6 ? 7 : cls() + 1] : 0; }
  /* 민자 운영사가 받는 몫. 주말 할증 여부를 확인하지 못해 할증 계산에서 뺀다 */
  function privPart(path) {
    var c = cls(), s = 0;
    for (var i = 1; i < path.length; i++) { var q = eng.info(path[i - 1], path[i]); if (q && q[5]) s += q[3][c === 6 ? 0 : c - 1] * 100; }
    return c === 6 ? s / 2 : s;
  }
  /* 요금 줄: 같은 도로에서 이어지는 구간은 한 줄로 묶고, 0원 구간은 뺀다 */
  function rows(path) {
    var c = cls(), k = c === 6 ? 1 : c, R = [], cur = null;
    for (var i = 1; i < path.length; i++) {
      var q = eng.info(path[i - 1], path[i]), g = q ? q[4] : null, f = eng.fare(path[i - 1], path[i], k) / (c === 6 ? 2 : 1);
      if (g && cur && cur.g === g) { cur.b = path[i]; cur.f += f; } else { cur = { a: path[i - 1], b: path[i], f: f, g: g }; R.push(cur); }
    }
    return R.filter(function (r) { return r.f; });
  }
  /* 전기·수소차 할인율: 2026년 30%, 2027년 20%, 2027년 말까지 (유료도로법 시행령 제8조) */
  function evRate() { var y = new Date().getFullYear(); return y <= 2026 ? 0.3 : y === 2027 ? 0.2 : 0; }
  function name(i) { return eng.T[i][0].replace(/IC(?=$|\()/, ''); }
  /* 보이는 이름: 한국도로공사 요금소는 TG, 민자·수도권순환 나들목은 IC */
  function gname(i) { var s = name(i), m = s.match(/^(.*?)(\(.*\))?$/); return /JC/.test(s) || /^인천(항|공항)/.test(s) ? s : m[1] + (i < idx.tg.length ? 'TG' : 'IC') + (m[2] || ''); }
  function hubText(path) { return path.slice(1, -1).map(name).join(', '); }
  function show(path, picked) {
    var c = cls(), base = price(path), round = $('toll-round').checked, wk = $('toll-week').checked && (c === 1 || c === 6), evr = $('toll-ev').checked && c === 1 ? evRate() : 0, about = wk || evr;
    var up = wk ? (base - privPart(path)) * 0.05 : 0, bf = bridgeFee() || 0, one = (base + up) * (1 - evr) + bf, sum = one * (round ? 2 : 1);
    var a = state.from ? state.from.n : '출발지', b = state.to ? state.to.n : '목적지';
    var h = '<div class="out-hero" role="status"><p class="oh-label">' + esc(a) + ' → ' + esc(b) + (round ? ' (왕복)' : '') + '</p><p class="oh-value">' + (about ? '약 ' : '') + won(Math.round(sum / (about ? 100 : 1)) * (about ? 100 : 1)) + '</p><p class="oh-sub">' + esc(gname(path[0])) + ' → ' + esc(gname(path[path.length - 1])) + '</p></div>';
    h += '<table class="out-table">';
    rows(path).forEach(function (r) { h += '<tr><th scope="row">' + esc(name(r.a)) + ' → ' + esc(name(r.b)) + (r.g ? '<br><small>' + esc(r.g) + '</small>' : '') + '</th><td>' + won(r.f) + '</td></tr>'; });
    if (!base) h += '<tr><th scope="row">통행료</th><td>없는 구간</td></tr>';
    var o = openMap[$('toll-open').value];
    if (o) h += '<tr><th scope="row">중간 요금소 (' + esc(o[0]) + ')</th><td>' + won(o[c === 6 ? 1 : c] * 100 / (c === 6 ? 2 : 1)) + '</td></tr>';
    if (wk) h += '<tr><th scope="row">주말·공휴일 할증 5%</th><td>약 ' + won(Math.round(up / 10) * 10) + '</td></tr>';
    if (evr) h += '<tr class="minus"><th scope="row">전기·수소차 할인 ' + Math.round(evr * 100) + '%</th><td>약 -' + won(Math.round((base + up) * evr / 10) * 10) + '</td></tr>';
    if (bridge()) h += '<tr><th scope="row">' + esc(bridge()[1]) + '<br><small>유료 다리·터널</small></th><td>' + (bf ? won(bf) : '더하지 못함') + '</td></tr>';
    if (round) h += '<tr class="total"><th scope="row">왕복 합계</th><td>' + (about ? '약 ' : '') + won(Math.round(sum / (about ? 100 : 1)) * (about ? 100 : 1)) + '</td></tr>';
    h += '</table>';
    if (bridge() && !bf) h += '<p class="note note-warn">' + esc(bridge()[1]) + ': 이 차 종류는 다닐 수 없거나 요금을 확인하지 못했습니다. 위 금액에 들어 있지 않습니다.</p>';
    if (wk && privPart(path)) h += '<p class="note note-info">민자 구간은 주말 할증이 붙는지 확인하지 못해 할증을 넣지 않았습니다.</p>';
    if (path.length > 2 && path.every(function (x) { return x < idx.tg.length; })) h += '<p class="note note-info">민자고속도로가 섞인 길이라 ' + esc(hubText(path)) + '에서 요금이 나뉩니다. 하이패스는 한 번에 합쳐서 빠질 수 있습니다.</p>';
    h += '<h3>톨게이트가 다르면 바꿔 보세요</h3><p>칸을 누르고 이름을 넣으면 찾아 줍니다. 예: 의정부, 구리</p><div class="field-grid">' + sel('a', path[0]) + sel('b', path[path.length - 1]) + '</div>';
    if (last && last.length > 1) {
      h += '<h3>다른 길과 비교</h3><table class="out-table">' + last.map(function (r, i) {
        return '<tr><th scope="row"><button type="button" class="tl-alt" data-r="' + i + '">' + esc(name(r.path[0])) + ' → ' + esc(name(r.path[r.path.length - 1])) + '</button></th><td>' + won(price(r.path)) + '</td></tr>';
      }).join('') + '</table>';
    }
    out.innerHTML = h; state.path = path;
    if (!picked && window.innerWidth < 980) out.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  /* 톨게이트 바꾸기: 이름으로 찾는 칸 */
  function sel(k, v) {
    return '<div class="field"><label for="tl-' + k + '">' + (k === 'a' ? '들어가는 톨게이트' : '나오는 톨게이트') + '</label><div class="tl-box"><input type="text" id="tl-' + k + '" class="tl-gate" data-g="' + v + '" value="' + esc(gname(v)) + '" placeholder="이름으로 찾기" autocomplete="off" role="combobox" aria-expanded="false" aria-autocomplete="list" aria-controls="tl-' + k + '-list"><ul class="tl-list tl-list-gate" id="tl-' + k + '-list" role="listbox" hidden></ul></div></div>';
  }
  function gates(key, q) {
    q = norm(q).replace(/(tg|ic|나들목|요금소|톨게이트)$/, '');
    var P = places.filter(function (p) { return p.tg !== undefined; });
    if (!q) { /* 빈칸이면 그쪽에서 가까운 순서 */
      var s = state[key === 'a' ? 'from' : 'to'] || { p: P[0].p };
      return P.map(function (p) { return [eng.km(p.p, s.p), p]; }).sort(function (a, b) { return a[0] - b[0]; }).slice(0, 12).map(function (x) { return x[1]; });
    }
    return P.map(function (p) { var x = norm(p.n), i = x.indexOf(q); return [i < 0 ? 99 : x.replace(/(ic|tg)(?=$|\()/, '') === q || x.indexOf(q + 'ic') === 0 ? 0 : i === 0 ? 1 : 2, p]; })
      .filter(function (x) { return x[0] < 99; }).sort(function (a, b) { return a[0] - b[0]; }).slice(0, 30).map(function (x) { return x[1]; });
  }
  function gateList(inp, q) {
    var key = inp.id.slice(3), list = $(inp.id + '-list'), R = gates(key, q);
    list.innerHTML = R.length ? (q ? '' : '<li class="tl-none">가까운 순서입니다. 이름을 넣어도 됩니다.</li>') + R.map(function (p, i) { return '<li role="option" id="' + inp.id + '-o' + i + '" data-g="' + p.tg + '" aria-selected="false">' + esc(p.n) + '</li>'; }).join('') : '<li class="tl-none">그 이름의 톨게이트가 없습니다. 앞 글자만 넣어 보세요.</li>';
    list.hidden = false; inp.setAttribute('aria-expanded', 'true');
  }
  function gateClose(inp) { $(inp.id + '-list').hidden = true; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); }
  function gatePick(inp, g) {
    inp.dataset.g = g; inp.value = gname(g); gateClose(inp);
    var a = +$('tl-a').dataset.g, b = +$('tl-b').dataset.g, l = a === b ? { t: Infinity } : eng.link(a, b), old = out.querySelector('.tl-err');
    if (isFinite(l.t)) return show(l.path, true);
    if (old) old.remove();
    var p = document.createElement('p'); p.className = 'note note-warn tl-err'; p.setAttribute('role', 'alert');
    p.textContent = a === b ? '들어가는 곳과 나오는 곳이 같습니다. 한쪽을 바꿔 주세요.' : '이 두 곳 사이의 요금은 자료에 없습니다. 고속도로가 서로 바로 이어지지 않는 곳일 수 있으니 다른 쪽도 바꿔 보세요.';
    inp.closest('.field-grid').insertAdjacentElement('afterend', p);
  }
  out.addEventListener('focusin', function (e) { if (e.target.classList.contains('tl-gate')) { e.target.select(); gateList(e.target, ''); } });
  out.addEventListener('input', function (e) { if (e.target.classList.contains('tl-gate')) gateList(e.target, e.target.value.trim()); });
  out.addEventListener('focusout', function (e) { var t = e.target; if (t.classList.contains('tl-gate')) setTimeout(function () { if (!document.contains(t)) return; t.value = gname(+t.dataset.g); gateClose(t); }, 150); });
  out.addEventListener('mousedown', function (e) { var li = e.target.closest('.tl-list-gate [data-g]'); if (li) { e.preventDefault(); gatePick(li.closest('.tl-box').querySelector('input'), +li.dataset.g); } });
  out.addEventListener('keydown', function (e) {
    var t = e.target; if (!t.classList.contains('tl-gate')) return;
    var L = [].slice.call($(t.id + '-list').querySelectorAll('[data-g]')), c = -1; L.forEach(function (x, i) { if (x.getAttribute('aria-selected') === 'true') c = i; });
    if (e.key === 'Escape') return gateClose(t);
    if (e.key === 'Enter') { e.preventDefault(); if (L.length) gatePick(t, +L[Math.max(c, 0)].dataset.g); return; }
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp' || !L.length) return;
    e.preventDefault(); if (c >= 0) L[c].setAttribute('aria-selected', 'false');
    c = (c + (e.key === 'ArrowDown' ? 1 : L.length + (c < 0 ? 0 : -1))) % L.length; L[c].setAttribute('aria-selected', 'true'); L[c].scrollIntoView({ block: 'nearest' }); t.setAttribute('aria-activedescendant', L[c].id);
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
      r.routes.forEach(function (x) { if (R.length < 5 && x.time < r.routes[0].time * 1.25 + 8 && !R.some(function (y) { return y.path[0] === x.path[0] && y.path[y.path.length - 1] === x.path[x.path.length - 1]; }) && !R.some(function (y) { return y.path[0] === x.path[0] && R.length > 1; })) R.push(x); });
      /* 민자·수도권순환으로 가는 길이 있으면 비교에 꼭 넣는다 */
      var bx = r.routes.filter(function (x) { return x.x && !R.some(function (y) { return y.path[0] === x.path[0] && y.path[y.path.length - 1] === x.path[x.path.length - 1]; }); })[0];
      if (bx && R.length && !R.some(function (y) { return y.x; }) && bx.time < R[0].time * 1.4 + 12) R.push(bx);
      if (!R.length || r.local + 3 < Math.min.apply(null, R.map(function (x) { return x.time; }))) {
        last = R; state.path = null;
        return (out.innerHTML = '<div class="out-hero" role="status"><p class="oh-label">' + esc(a.n) + ' → ' + esc(b.n) + '</p><p class="oh-value">통행료가 거의 없는 거리</p><p class="oh-sub">고속도로 톨게이트를 거치지 않고 가는 편이 나아 보입니다.</p></div>' + (bridge() ? '<table class="out-table"><tr><th scope="row">' + esc(bridge()[1]) + ($('toll-round').checked ? ' (왕복)' : '') + '</th><td>' + (bridgeFee() ? won(bridgeFee() * ($('toll-round').checked ? 2 : 1)) : '확인 필요') + '</td></tr></table>' : '') + '<p>가까운 거리라 일반 도로나 도시고속도로로 가는 경우가 많습니다. 판교·성남·청계·시흥·인천 같은 중간 요금소를 지나면 승용차 기준 800~1,000원이 나올 수 있습니다.</p>' + (R.length ? '<h3>그래도 고속도로로 간다면</h3><table class="out-table">' + R.map(function (x, i) { return '<tr><th scope="row"><button type="button" class="tl-alt" data-r="' + i + '">' + esc(name(x.path[0])) + ' → ' + esc(name(x.path[x.path.length - 1])) + '</button></th><td>' + won(price(x.path)) + '</td></tr>'; }).join('') + '</table>' : ''));
      }
      last = R; show(R[0].path);
    }).catch(fail);
  });
  form.addEventListener('change', function () { if (!state.path && out.querySelector('.out-hero') && state.from && state.to) return form.requestSubmit(); if (state.path && out.querySelector('.out-table')) ready().then(function () { show(state.path, true); }).catch(fail); });
})(typeof window !== 'undefined' ? window : globalThis);
