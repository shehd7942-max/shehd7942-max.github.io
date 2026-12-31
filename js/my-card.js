(function () {
  var $ = function (i) { return document.getElementById(i); };
  var car = $('mc-car'), eng = $('mc-eng'), tire = $('mc-tire'), km = $('mc-km'), out = $('mc-out'), DATA = null, KEY = 'csb-card';
  var store = {
    get: function () { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } },
    set: function (v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} },
    del: function () { try { localStorage.removeItem(KEY); localStorage.removeItem('csb-car'); } catch (e) {} }
  };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function opts(sel, list) { sel.innerHTML = list.length ? list.map(function (x, i) { return '<option value="' + i + '">' + esc(x) + '</option>'; }).join('') : '<option value="">해당 없음</option>'; sel.disabled = !list.length; }
  // 4.3 → 4L 1통 + 1L 1통
  function cans(txt) {
    var v = (txt.match(/\d+(?:\.\d+)?/g) || []).map(Number); if (!v.length) return '';
    var n = Math.max.apply(null, v), four = Math.floor(n / 4 + 1e-9), rest = Math.ceil(n - four * 4 - 1e-9);
    if (rest > 1) { four++; rest = 0; }
    return [four ? '4L ' + four + '통' : '', rest > 0 ? '1L ' + rest + '통' : ''].filter(Boolean).join(' + ');
  }
  function rows() {
    var d = DATA[car.value], r = [], o = d.oil[+eng.value], t = d.t[+tire.value];
    if (d.ev) r.push(['엔진오일', '필요 없음', '전기·수소차라 엔진오일이 없습니다.']);
    else if (o && /\d/.test(o[1])) r.push(['엔진오일', o[1] + ' · ' + o[2], '살 때: ' + cans(o[1]) + ' (필터 함께 갈 때 기준)']);
    else r.push(['엔진오일', '직접 확인', '취급설명서의 ‘추천 오일 및 용량’을 보세요.']);
    r.push(d.w ? ['와이퍼', '운전석 ' + d.w[0] + 'mm · 조수석 ' + d.w[1] + 'mm', '약 ' + Math.round(d.w[0] / 25.4) + '인치 · ' + Math.round(d.w[1] / 25.4) + '인치. 연결 모양도 맞춰 보세요.'] : ['와이퍼', '직접 확인', '지금 달린 와이퍼의 고무 길이를 자로 재세요.']);
    if (t && /\d/.test(t[1] + t[2])) r.push(['타이어 공기압', [/\d/.test(t[1]) ? '앞 ' + t[1] : '', /\d/.test(t[2]) ? '뒤 ' + t[2] : ''].filter(Boolean).join(' · '), t[0] + ' · 식은 상태에서']);
    else r.push(['타이어 공기압', '직접 확인', '운전석 문을 열면 문틀 라벨에 적혀 있습니다.']);
    r.push(['에어컨 필터', /\d{4}/.test(d.f) ? d.f : '직접 확인', /\d{4}/.test(d.f) ? '순정 부품번호' : '부품점에 차대번호를 알려 주세요.']);
    var b = d.b && d.b[+eng.value]; if (b) r.push(['배터리', b[0], b[1]]);
    var k = Number(km.value.replace(/[^\d]/g, ''));
    if (k && d.km) r.push(['다음 오일 교환', (k + d.km).toLocaleString('ko-KR') + 'km', d.km.toLocaleString('ko-KR') + 'km마다 기준. 1년이 먼저 되면 그때 교환하세요.']);
    return r;
  }
  function text() { var d = DATA[car.value]; return d.mk + ' ' + d.n + ' (' + d.y + ')\n' + rows().map(function (r) { return '- ' + r[0] + ': ' + r[1]; }).join('\n') + '\n카스펙북 carspecbook.com'; }
  function draw() {
    var d = DATA[car.value], R = rows(), W = 900, H = 230 + R.length * 150 + 70, c = document.createElement('canvas'), x = c.getContext('2d');
    var F = '"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif';
    c.width = W; c.height = H; x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); x.fillStyle = '#1a2433'; x.fillRect(0, 0, W, 180);
    function put(s, y, size, w, col) { x.fillStyle = col; do { x.font = w + ' ' + size + 'px ' + F; size -= 2; } while (x.measureText(s).width > W - 100 && size > 18); x.fillText(s, 50, y); }
    put(d.mk + ' ' + d.n, 88, 58, 800, '#fff'); put(d.y + (d.oil[+eng.value] ? ' · ' + d.oil[+eng.value][0] : ''), 142, 30, 500, '#d9e4f2');
    R.forEach(function (r, i) { var y = 230 + i * 150; put(r[0], y, 28, 600, '#3b4a5a'); put(r[1], y + 50, 42, 800, '#14202e'); put(r[2], y + 88, 25, 400, '#5f7080'); x.fillStyle = '#dde5ef'; x.fillRect(50, y + 106, W - 100, 2); });
    put('카스펙북 carspecbook.com · 차에 붙은 라벨이 다르면 라벨이 맞습니다', H - 34, 24, 500, '#5f7080');
    return c;
  }
  function render(save) {
    if (!car.value) { out.innerHTML = '<p class="note">차종을 고르면 여기에 카드가 나옵니다.</p>'; return; }
    var d = DATA[car.value];
    $('mc-engw').hidden = !!d.ev; $('mc-kmw').hidden = !d.km;
    out.innerHTML = '<section class="mc" aria-label="내 차 카드"><h2>' + esc(d.mk + ' ' + d.n) + '</h2><span>' + esc(d.y + (d.oil[+eng.value] ? ' · ' + d.oil[+eng.value][0] : '')) + '</span><dl>' +
      rows().map(function (r) { return '<dt>' + esc(r[0]) + '</dt><dd>' + esc(r[1]) + '<small>' + esc(r[2]) + '</small></dd>'; }).join('') + '</dl></section>' +
      '<div class="mc-btn"><button type="button" class="btn btn-primary" data-a="img">그림으로 저장</button><button type="button" class="btn btn-line" data-a="copy">글자로 복사</button><button type="button" class="btn btn-line" data-a="print">종이로 뽑기</button><a class="btn btn-line" href="../cars/' + car.value + '.html">자세히 보기</a><button type="button" class="btn btn-line" data-a="del">지우기</button></div><p id="mc-msg" role="status" class="sub"></p>';
    if (save) store.set({ c: car.value, e: eng.value, t: tire.value, k: km.value });
  }
  function onCar(s) { var d = DATA[car.value]; opts(eng, d ? d.oil.map(function (o) { return o[0]; }) : []); opts(tire, d ? d.t.map(function (t) { return t[0]; }) : []); if (s) { if (d && d.oil[s.e]) eng.value = s.e; if (d && d.t[s.t]) tire.value = s.t; } }
  out.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-a]'); if (!b) return; var a = b.dataset.a, msg = $('mc-msg');
    if (a === 'print') window.print();
    if (a === 'del') { store.del(); car.value = ''; km.value = ''; onCar(); render(false); }
    if (a === 'copy') { var t = text(), ok = function () { msg.textContent = '복사했어요. 대화방에 붙여 넣으세요.'; }; if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, function () { window.prompt('아래 글을 복사하세요', t); }); else window.prompt('아래 글을 복사하세요', t); }
    if (a === 'img') draw().toBlob(function (bl) {
      var u = URL.createObjectURL(bl), l = document.createElement('a'); l.href = u; l.download = 'my-car-card.png'; document.body.appendChild(l); l.click(); l.remove();
      msg.innerHTML = '그림을 저장했어요. 저장이 안 됐다면 아래 그림을 길게 누르세요.<br><img alt="내 차 정보 카드 그림" style="max-width:260px;width:100%;border:1px solid #dde5ef;border-radius:10px;margin-top:8px" src="' + u + '">';
    }, 'image/png');
  });
  $('mc-form').addEventListener('submit', function (e) { e.preventDefault(); });
  fetch('../data/my-card.json?v=2').then(function (r) { return r.json(); }).then(function (j) {
    DATA = j; var s = store.get(), m = /[?&#]car=([a-z0-9\-]+)/.exec(location.search + location.hash), pick = m ? m[1] : s.c;
    if (pick && DATA[pick]) { car.value = pick; onCar(s.c === pick ? s : null); if (s.c === pick && s.k) km.value = s.k; render(false); }
    car.addEventListener('change', function () { km.value = ''; onCar(); render(true); });
    [eng, tire].forEach(function (x) { x.addEventListener('change', function () { render(true); }); });
    km.addEventListener('input', function () { var v = km.value.replace(/[^\d]/g, '').slice(0, 7); km.value = v ? Number(v).toLocaleString('ko-KR') : ''; if (car.value) render(true); });
  }).catch(function () { out.innerHTML = '<p class="note note-warn">자료를 불러오지 못했어요. 잠시 뒤 새로고침해 주세요.</p>'; });
})();
