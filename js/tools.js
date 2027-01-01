/* =========================================================
   카스펙북 자동차 계산기 (2026-12-05)
   - 전기차 보조금 / 취등록세 / 자동차세 / 유류비 / 전비·연료비 비교
   - 입력값은 서버로 보내지 않고 이 화면 안에서만 계산합니다.
   ========================================================= */
(function () {
  'use strict';

  var DB = window.CAR_DB || [];
  var $ = function (id) { return document.getElementById(id); };
  var num = function (el) {
    if (!el) return 0;
    var v = String(el.value || '').replace(/[^\d.\-]/g, '');
    var n = parseFloat(v);
    return isFinite(n) ? n : 0;
  };
  var won = function (n) { return Math.round(n).toLocaleString('ko-KR') + '원'; };
  var manwon = function (n) { // 원 → "1,234만 5,000원" 식
    n = Math.round(n);
    if (Math.abs(n) < 10000) return won(n);
    var man = Math.floor(n / 10000), rest = n - man * 10000;
    return man.toLocaleString('ko-KR') + '만' + (rest ? ' ' + rest.toLocaleString('ko-KR') : '') + '원';
  };
  var floor10 = function (n) { return Math.floor(n / 10) * 10; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var FUEL_NAME = { gas: '휘발유', hev: '하이브리드(휘발유)', phev: '플러그인 하이브리드', diesel: '경유', lpg: 'LPG', ev: '전기', h2: '수소' };

  function row(label, value, cls, small) {
    return '<tr' + (cls ? ' class="' + cls + '"' : '') + '><th scope="row">' + label + (small ? '<small>' + small + '</small>' : '') + '</th><td>' + value + '</td></tr>';
  }
  function hero(label, value, sub) {
    return '<div class="out-hero" role="status"><p class="oh-label">' + label + '</p><p class="oh-value">' + value + '</p>' + (sub ? '<p class="oh-sub">' + sub + '</p>' : '') + '</div>';
  }

  /* ---------- 숫자 입력칸: 쉼표 자동 ---------- */
  function commaInputs(root) {
    (root || document).querySelectorAll('input[data-comma]').forEach(function (el) {
      el.addEventListener('input', function () {
        var raw = el.value.replace(/[^\d]/g, '');
        el.value = raw ? Number(raw).toLocaleString('ko-KR') : '';
      });
    });
  }

  /* ---------- 차종 선택기 (차종 DB 공용) ---------- */
  function fillCarSelect(sel, filter) {
    if (!sel) return;
    var groups = {};
    DB.forEach(function (c) {
      if (filter && !filter(c)) return;
      (groups[c.mk] = groups[c.mk] || []).push(c);
    });
    var html = '<option value="">차종을 고르세요 (모르면 비워 두세요)</option>';
    Object.keys(groups).forEach(function (mk) {
      html += '<optgroup label="' + esc(mk) + '">';
      groups[mk].forEach(function (c) {
        // 이름에 이미 연도 괄호가 있으면 (예: "스파크 M300") 연식을 또 붙이지 않음
        var hasYear = /\(\s*(19|20)\d{2}/.test(c.name);
        html += '<option value="' + c.s + '">' + esc(c.name) + (hasYear ? '' : ' (' + c.y0 + ' ~ ' + (c.y1 >= 2026 ? '지금' : c.y1) + ')') + '</option>';
      });
      html += '</optgroup>';
    });
    sel.innerHTML = html;
  }
  function findCar(slug) { for (var i = 0; i < DB.length; i++) if (DB[i].s === slug) return DB[i]; return null; }
  function fillEngineSelect(sel, car, filter) {
    if (!sel) return;
    if (!car) { sel.innerHTML = '<option value="">먼저 차종을 고르세요</option>'; sel.disabled = true; return; }
    var html = '';
    car.e.forEach(function (e, i) {
      if (filter && !filter(e)) return;
      var bits = [];
      if (e.cc) bits.push((e.ax ? '약 ' : '') + e.cc.toLocaleString('ko-KR') + 'cc');
      if (e.eff) bits.push(e.eff + (e.f === 'ev' ? 'km/kWh' : 'km/L'));
      bits.push(FUEL_NAME[e.f] || '');
      html += '<option value="' + i + '">' + esc(e.n) + ' · ' + bits.filter(Boolean).join(' · ') + '</option>';
    });
    sel.innerHTML = html || '<option value="">맞는 엔진 정보가 없습니다</option>';
    sel.disabled = !html;
  }
  var store = {
    get: function (k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  };
  function preselectFromUrl(sel) {
    if (!sel) return false;
    sel.addEventListener('change', function () { if (sel.value) store.set('csb-car', sel.value); });
    var m = /[?&#]car=([a-z0-9\-]+)/.exec(location.search + location.hash);
    var slug = m ? m[1] : store.get('csb-car');
    if (slug && findCar(slug) && sel.querySelector('option[value="' + slug + '"]')) {
      sel.value = slug;
      if (!m) {
        var tip = document.createElement('span');
        tip.className = 'hint my-car-tip';
        tip.textContent = '지난번에 고른 차를 불러왔어요. 다른 차는 목록에서 바꾸세요.';
        sel.parentNode.appendChild(tip);
      }
      return true;
    }
    return false;
  }
  function radioVal(name) {
    var el = document.querySelector('input[name="' + name + '"]:checked');
    return el ? el.value : '';
  }

  /* =========================================================
     1. 자동차세 (비영업용 승용차)
     ========================================================= */
  function initCarTax() {
    var form = $('tax-form'); if (!form) return;
    var carSel = $('tx-car'), engSel = $('tx-eng'), cc = $('tx-cc'), yr = $('tx-year'), half = $('tx-half'), ty = $('tx-taxyear'), out = $('tx-out');
    var now = new Date().getFullYear();
    var yhtml = '';
    for (var y = now + 1; y >= 1995; y--) yhtml += '<option value="' + y + '">' + y + '년</option>';
    yr.innerHTML = yhtml; yr.value = String(now - 3);
    ty.innerHTML = '<option value="' + now + '">' + now + '년</option><option value="' + (now + 1) + '">' + (now + 1) + '년</option>';
    fillCarSelect(carSel);
    function onCar() {
      var car = findCar(carSel.value);
      fillEngineSelect(engSel, car);
      if (car) {
        var mid = Math.min(car.y1, Math.max(car.y0, now - 3));
        yr.value = String(mid);
        onEng();
      }
    }
    // 화물차로 등록되는 차: 배기량과 상관없이 적재량으로 정해진 금액을 냅니다 (지방세법 제127조)
    var TRUCKS = { porter2: 1, bongo3: 1, 'rexton-sports': 1, colorado: 1, tasman: 1 };
    function onEng() {
      var car = findCar(carSel.value); if (!car) return;
      var e = car.e[+engSel.value] || car.e[0];
      if (TRUCKS[car.s]) { form.querySelector('input[name="tx-kind"][value="truck"]').checked = true; cc.value = ''; toggleKind(); return; }
      if (e.f === 'ev' || e.f === 'h2') { form.querySelector('input[name="tx-kind"][value="ev"]').checked = true; cc.value = ''; }
      else { form.querySelector('input[name="tx-kind"][value="ice"]').checked = true; cc.value = e.cc ? e.cc.toLocaleString('ko-KR') : ''; }
      var hint = $('tx-cc-wrap').querySelector('.hint');
      if (hint) hint.textContent = e.ax ? '대표 배기량을 넣었어요. 정확한 값은 자동차등록증의 배기량 칸을 확인하세요.' : '자동차등록증의 배기량 칸에 적혀 있습니다.';
      toggleKind();
    }
    function toggleKind() { $('tx-cc-wrap').hidden = radioVal('tx-kind') !== 'ice'; }
    carSel.addEventListener('change', onCar);
    engSel.addEventListener('change', onEng);
    form.querySelectorAll('input[name="tx-kind"]').forEach(function (r) { r.addEventListener('change', toggleKind); });
    if (preselectFromUrl(carSel)) onCar(); else fillEngineSelect(engSel, null);

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var kind = radioVal('tx-kind');
      var taxYear = +ty.value, regYear = +yr.value, regHalf = half.value; // 'h1' | 'h2'
      var html = '';
      if (kind === 'truck' || kind === 'van') {
        var fix = kind === 'truck' ? 28500 : 65000;
        html += hero(taxYear + '년 자동차세 (1년)', won(fix), kind === 'truck' ? '적재량 1톤 이하 자가용 화물차 기준입니다. 배기량과 연식은 상관없습니다.' : '11인승 이상 자가용 소형 승합차 기준입니다. 배기량과 연식은 상관없습니다.');
        html += '<table class="out-table">' + row('자동차세', won(fix)) + row('지방교육세', '없음', '', '지방교육세 30%는 자가용 승용차에만 붙습니다') +
          row('6월에 한 번에 내는 돈', won(fix), 'total', '10만 원 이하라 6월에 1년치가 나옵니다 · 지역 고지서로 확인') +
          row('1월에 1년치를 미리 내면', '약 ' + won(fix * (1 - 0.0457)), 'minus', '연납 할인 약 4.57%') + '</table>';
        if (kind === 'truck') html += '<p class="hint">적재량이 1톤을 넘고 2톤 이하인 화물차(예: 1.2톤)는 34,500원입니다.</p>';
        out.innerHTML = html; return;
      }
      if (kind === 'ev') {
        var annualEv = 100000 + 30000;
        html += hero(taxYear + '년 자동차세 (1년)', won(annualEv), '전기차·수소차는 배기량과 연식에 상관없이 같습니다.');
        html += '<table class="out-table">' + row('자동차세', won(100000)) + row('지방교육세 (30%)', won(30000)) +
          row('6월에 한 번에 내는 돈', won(annualEv), 'total', '본세 10만 원 이하라 6월에 1년치가 나옵니다 (12월분 없음) · 지역 고지서로 확인') +
          row('1월에 1년치를 미리 내면', '약 ' + won(annualEv * (1 - 0.0457)), 'minus', '연납 할인 약 4.57%') + '</table>';
        out.innerHTML = html; return;
      }
      var c = num(cc);
      if (!c) { out.innerHTML = '<p class="note note-warn" role="alert">배기량(cc)을 넣어 주세요. 차종을 고르면 자동으로 채워집니다.</p>'; return; }
      if (regYear > taxYear) { out.innerHTML = '<p class="note note-warn" role="alert">최초 등록 연도가 세금을 내는 해보다 늦습니다. 연도를 다시 골라 주세요.</p>'; return; }
      var rate = c <= 1000 ? 80 : (c <= 1600 ? 140 : 200);
      var full = c * rate; // 1년 본세(경감 전)
      function ageOf(period) { // 지방세법 시행령 제123조
        if (regHalf === 'h2' && period === 1) return taxYear - regYear;
        return taxYear - regYear + 1;
      }
      function redOf(age) { return age >= 3 ? Math.min(50, (age - 2) * 5) : 0; }
      var a1 = ageOf(1), a2 = ageOf(2), r1 = redOf(a1), r2 = redOf(a2);
      var base1 = floor10(full / 2 * (1 - r1 / 100)), base2 = floor10(full / 2 * (1 - r2 / 100));
      var edu1 = floor10(base1 * 0.3), edu2 = floor10(base2 * 0.3);
      var p1 = base1 + edu1, p2 = base2 + edu2, annual = p1 + p2;
      var sub = c.toLocaleString('ko-KR') + 'cc × ' + rate + '원' + (r1 === r2 ? (r1 ? ' · 차령 ' + a1 + '년차라 ' + r1 + '% 줄어듦' : ' · 아직 차령 경감 전') : ' · 상반기 ' + r1 + '%, 하반기 ' + r2 + '% 경감');
      html += hero(taxYear + '년 자동차세 (1년, 교육세 포함)', won(annual), sub);
      html += '<table class="out-table">' +
        row('기본 세액 (경감 전)', won(full), '', 'cc당 ' + rate + '원 · 1,000cc 이하 80원 · 1,600cc 이하 140원 · 그 위 200원') +
        row('차령 경감', '-' + won(full - base1 - base2), 'minus', '최초 등록 3년차부터 해마다 5%, 최대 50%') +
        row('지방교육세 (30%)', won(edu1 + edu2));
      if (base1 + base2 <= 100000) {
        html += row('6월에 한 번에 내는 돈', won(annual), 'total', '지방교육세를 뺀 1년 자동차세가 10만 원 이하면 6월에 한 번에 나옵니다');
      } else {
        html += row('6월에 내는 돈', won(p1), '', '1기분 (1~6월) · 차령 ' + a1 + '년차') + row('12월에 내는 돈', won(p2), '', '2기분 (7~12월) · 차령 ' + a2 + '년차');
      }
      html += row('1월에 1년치를 미리 내면', '약 ' + won(annual * (1 - 0.0457)), 'total minus', '연납 할인 약 4.57% (1월 16일부터 신청)') + '</table>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     2. 취등록세 (취득세)
     ========================================================= */
  function initAcqTax() {
    var form = $('acq-form'); if (!form) return;
    var out = $('acq-out');
    function toggle() {
      var used = radioVal('aq-new') === 'used';
      $('aq-price-label').textContent = used ? '실제 산 값 (매매 금액)' : '차량 가격 (부가세 포함 최종 가격)';
      $('aq-std-wrap').hidden = !used;
    }
    if (new Date().getFullYear() >= 2027) $('aq-when').value = '2027'; // 해가 바뀌면 기본값도 바뀐다
    form.querySelectorAll('input[name="aq-new"]').forEach(function (r) { r.addEventListener('change', toggle); });
    toggle();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var used = radioVal('aq-new') === 'used';
      var kind = $('aq-kind').value; // car | light | van | truck
      var fuel = radioVal('aq-fuel'); // ice | ev | h2
      var when = $('aq-when').value; // 2026 | 2027
      var kids = $('aq-kids').value; // 0 | 2 | 3
      var price = num($('aq-price')) * 10000, std = num($('aq-std')) * 10000;
      var bond = num($('aq-bond')) * 10000;
      if (!price) { out.innerHTML = '<p class="note note-warn" role="alert">차량 가격을 만원 단위로 넣어 주세요.</p>'; return; }
      var taxBase = used ? Math.max(price, std) : price / 1.1;
      var rate = kind === 'light' ? 0.04 : (kind === 'car' ? 0.07 : 0.05);
      var tax = floor10(taxBase * rate);
      var red = 0, redName = '';
      // 친환경차 감면
      if (fuel === 'ev' || fuel === 'h2') {
        var cap = 1400000;
        if (fuel === 'ev' && when === '2027') cap = 900000;
        var r = Math.min(tax, cap);
        if (r > red) { red = r; redName = (fuel === 'ev' ? '전기차' : '수소차') + ' 감면 (최대 ' + manwon(cap) + ')'; }
      }
      // 경차 감면
      if (kind === 'light') {
        var rl = Math.min(tax, 750000);
        if (rl > red) { red = rl; redName = '경차 감면 (최대 75만원)'; }
      }
      // 다자녀
      if (kids === '3') {
        var rk = Math.min(tax, 1400000);
        if (rk > red) { red = rk; redName = '3자녀 이상 감면 (6인승 이하, 최대 140만원)'; }
      } else if (kids === '2') {
        var rk2 = Math.min(tax * 0.5, 700000);
        if (rk2 > red) { red = rk2; redName = '2자녀 감면 (50%, 최대 70만원)'; }
      }
      red = floor10(red);
      var pay = tax - red;
      var total = pay + bond;
      var html = hero('내야 할 취득세', won(pay), (used ? '중고차' : '신차') + ' · 과세표준 ' + manwon(taxBase) + ' × ' + Math.round(rate * 100) + '%');
      html += '<table class="out-table">' +
        row('과세표준', manwon(taxBase), '', used ? '실제 산 값과 시가표준액 중 더 큰 금액' : '부가세(10%)를 뺀 공급가액으로 계산') +
        row('취득세 (' + Math.round(rate * 100) + '%)', won(tax)) +
        (red ? row(redName, '-' + won(red), 'minus', '감면은 여러 개 중 가장 큰 것 하나만 넣었습니다') : '') +
        row('납부할 취득세', won(pay), 'total') +
        (bond ? row('공채 할인 비용 (직접 입력)', won(bond)) + row('등록 때 드는 돈 합계', won(total), 'total') : '') +
        '</table>';
      if ((fuel === 'ev') && when === '2027') html += '<p class="hint">2027년 한도 90만 원은 2027년 1월 1일부터 시행 중인 지방세특례제한법(법률 제22178호) 기준입니다.</p>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     3. 전기차 보조금 (2026년 기준)
     ========================================================= */
  function initEvSubsidy() {
    var form = $('ev-form'); if (!form) return;
    var out = $('ev-out');
    var size = $('ev-size'), nat = $('ev-nat');
    if (new Date().getFullYear() >= 2027) $('ev-rule').value = '2027'; // 해가 바뀌면 기본값도 바뀐다
    size.addEventListener('change', function () { nat.value = size.value === 'small' ? '530' : '580'; });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var rule = $('ev-rule').value; // 2026 | 2027
      var price = num($('ev-price')) * 10000;
      var base = num(nat) * 10000;
      var local = num($('ev-local')) * 10000;
      var conv = $('ev-conv').checked;
      if (!price) { out.innerHTML = '<p class="note note-warn" role="alert">차량 기본가격을 만원 단위로 넣어 주세요.</p>'; return; }
      var lo = rule === '2027' ? 50000000 : 53000000, hi = rule === '2027' ? 80000000 : 85000000;
      var ratio = price < lo ? 1 : (price < hi ? 0.5 : 0);
      var national = base * ratio;
      var convAmt = conv && national > 0 ? Math.min(1000000, 1000000 * national / 5000000) : 0;
      var localAmt = ratio > 0 ? local * ratio : 0; // 지자체도 같은 비율로 줄어드는 경우가 많음
      var total = national + convAmt + localAmt;
      var real = price - total;
      var ratioTxt = ratio === 1 ? '100% (기본가격 ' + manwon(lo) + ' 미만)' : (ratio === 0.5 ? '50% (' + manwon(lo) + ' 이상 ' + manwon(hi) + ' 미만)' : '0% (' + manwon(hi) + ' 이상은 대상 아님)');
      var html = hero('받을 수 있는 보조금 (예상)', manwon(total), '보조금을 뺀 차값 약 ' + manwon(real));
      html += '<table class="out-table">' +
        row('국고 보조금', manwon(national), '', '차종별 산정액 ' + manwon(base) + ' × ' + ratioTxt) +
        row('내연차 전환지원금', manwon(convAmt), '', conv ? '최대 100만원 × (국고 보조금 ÷ 500만원)' : '해당 없음으로 골랐습니다') +
        row('지자체 보조금', manwon(localAmt), '', ratio === 0.5 ? '입력값의 50%로 계산 (지역마다 다를 수 있음)' : '직접 넣은 금액') +
        row('보조금 합계', manwon(total), 'total') +
        row('보조금을 뺀 차값', manwon(real), 'minus') + '</table>';
      if (rule === '2027') html += '<p class="note note-warn">2027년 기준은 정부가 밝힌 예정안(5,000만·8,000만 원 경계)으로만 계산했습니다. 차종별 금액은 1월 공고 뒤 바뀔 수 있습니다.</p>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     4. 유류비 (고속도로·일반도로 비율 반영)
     ========================================================= */
  var PRICE_DEFAULT = { gas: 1811, diesel: 1803, lpg: 1150 };
  function initFuel() {
    var form = $('fuel-form'); if (!form) return;
    var carSel = $('fu-car'), engSel = $('fu-eng'), out = $('fu-out');
    var eff = $('fu-eff'), effHw = $('fu-eff-hw'), effCity = $('fu-eff-city'), ftype = $('fu-type'), price = $('fu-price');
    var hw = $('fu-hw'), hwOut = $('fu-hw-out');
    fillCarSelect(carSel, function (c) { return c.e.some(function (e) { return e.f !== 'ev' && e.f !== 'h2'; }); });
    function setType(t) {
      ftype.value = t;
      price.value = PRICE_DEFAULT[t].toLocaleString('ko-KR');
    }
    function splitEff() { // 복합 연비 → 도심·고속 대략값
      var c = num(eff); if (!c) return;
      effHw.value = (c * 1.15).toFixed(1);
      effCity.value = (c * 0.88).toFixed(1);
    }
    carSel.addEventListener('change', function () {
      var car = findCar(carSel.value);
      fillEngineSelect(engSel, car, function (e) { return e.f !== 'ev' && e.f !== 'h2'; });
      engSel.dispatchEvent(new Event('change'));
    });
    engSel.addEventListener('change', function () {
      var car = findCar(carSel.value); if (!car) return;
      var e = car.e[+engSel.value]; if (!e) return;
      if (e.eff) { eff.value = e.eff; splitEff(); eff.placeholder = ''; } else { eff.value = ''; effHw.value = ''; effCity.value = ''; eff.placeholder = '이 엔진은 직접 넣어 주세요'; }
      setType(e.f === 'diesel' ? 'diesel' : (e.f === 'lpg' ? 'lpg' : 'gas'));
    });
    eff.addEventListener('change', splitEff);
    ftype.addEventListener('change', function () { setType(ftype.value); });
    function showHw() { hwOut.value = '고속도로 ' + hw.value + '% · 일반도로 ' + (100 - hw.value) + '%'; }
    hw.addEventListener('input', showHw); showHw();
    if (preselectFromUrl(carSel)) carSel.dispatchEvent(new Event('change')); else fillEngineSelect(engSel, null);

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var dist = num($('fu-dist')), round = $('fu-round').checked, days = num($('fu-days'));
      var p = num(price), eh = num(effHw), ec = num(effCity), toll = num($('fu-toll'));
      var vHw = num($('fu-v-hw')) || 80, vCity = num($('fu-v-city')) || 30;
      if (!dist) { out.innerHTML = '<p class="note note-warn" role="alert">편도 거리를 넣어 주세요.</p>'; return; }
      if (!eh || !ec) {
        var c = num(eff), guess = !c;
        if (guess) c = { gas: 12, diesel: 14, lpg: 9 }[ftype.value] || 12; // 연비를 모르면 흔한 값으로
        eh = c * 1.15; ec = c * 0.88;
      }
      var r = +hw.value / 100;
      var oneWay = dist, trip = round ? dist * 2 : dist;
      var kmHw = trip * r, kmCity = trip * (1 - r);
      var liters = kmHw / eh + kmCity / ec;
      var fuel = liters * p;
      var tollTrip = round ? toll * 2 : toll;
      var minutes = (kmHw / vHw + kmCity / vCity) * 60;
      var perTrip = fuel + tollTrip;
      var month = perTrip * (days || 0), year = month * 12;
      var avgEff = trip / liters;
      var tm = Math.round(minutes), hh = Math.floor(tm / 60), mm = tm % 60;
      var html = hero((round ? '왕복' : '편도') + ' 한 번 기름값', won(fuel) + (tollTrip ? ' <small style="font-size:.5em;font-weight:700">+ 통행료 ' + won(tollTrip) + '</small>' : ''),
        '예상 시간 약 ' + (hh ? hh + '시간 ' : '') + mm + '분 · 평균 연비 약 ' + avgEff.toFixed(1) + 'km/L');
      html += '<div class="checker" style="padding:16px 18px"><strong>길 구성</strong><div class="bar-split" aria-hidden="true"><i class="b-hw" style="width:' + (r * 100) + '%"></i><i class="b-city" style="width:' + ((1 - r) * 100) + '%"></i></div>' +
        '<div class="legend"><span><i style="background:#2f6bd8"></i>고속도로 ' + kmHw.toFixed(1) + 'km (연비 ' + eh.toFixed(1) + ')</span><span><i style="background:#e39b2d"></i>일반도로 ' + kmCity.toFixed(1) + 'km (연비 ' + ec.toFixed(1) + ')</span></div></div>';
      html += '<table class="out-table">' +
        row('주행 거리', trip.toFixed(1) + 'km', '', round ? '편도 ' + oneWay + 'km × 2' : '편도') +
        row('필요한 연료', liters.toFixed(2) + 'L', '', ftype.options[ftype.selectedIndex].text + ' ' + p.toLocaleString('ko-KR') + '원/L 기준') +
        row('기름값', won(fuel)) +
        (tollTrip ? row('통행료', won(tollTrip)) : '') +
        row('한 번 합계', won(perTrip), 'total') +
        (days ? row('한 달 (' + days + '일)', won(month), 'total') + row('1년 (12개월)', manwon(year)) : '') +
        '</table>';
      if (guess) html += '<p class="hint">연비를 비워 두셔서 흔한 값인 ' + c + 'km/L로 계산했어요. 차종을 고르면 더 정확해집니다.</p>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     5. 전비 계산 + 내연기관 환산
     ========================================================= */
  function initEvEff() {
    var form = $('eff-form'); if (!form) return;
    var out = $('ef-out'), carSel = $('ef-car'), engSel = $('ef-eng');
    fillCarSelect(carSel, function (c) { return c.e.some(function (e) { return e.f === 'ev'; }); });
    carSel.addEventListener('change', function () {
      var car = findCar(carSel.value);
      fillEngineSelect(engSel, car, function (e) { return e.f === 'ev'; });
      engSel.dispatchEvent(new Event('change'));
    });
    engSel.addEventListener('change', function () {
      var car = findCar(carSel.value); if (!car) return;
      var e = car.e[+engSel.value];
      if (e && e.eff) $('ef-eff').value = e.eff;
    });
    if (preselectFromUrl(carSel)) carSel.dispatchEvent(new Event('change')); else fillEngineSelect(engSel, null);
    form.querySelectorAll('input[name="ef-mode"]').forEach(function (r) {
      r.addEventListener('change', function () {
        var m = radioVal('ef-mode');
        $('ef-measure').hidden = m !== 'measure';
        $('ef-direct').hidden = m !== 'direct';
      });
    });
    $('ef-ice-type').addEventListener('change', function () {
      var t = $('ef-ice-type').value;
      $('ef-ice-price').value = PRICE_DEFAULT[t].toLocaleString('ko-KR');
    });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var effv;
      if (radioVal('ef-mode') === 'measure') {
        var km = num($('ef-km')), kwh = num($('ef-kwh'));
        if (!km || !kwh) { out.innerHTML = '<p class="note note-warn" role="alert">달린 거리와 쓴 전기량을 넣어 주세요.</p>'; return; }
        effv = km / kwh;
      } else {
        effv = num($('ef-eff'));
        if (!effv) { out.innerHTML = '<p class="note note-warn" role="alert">전비(km/kWh)를 넣어 주세요.</p>'; return; }
      }
      var unit = num($('ef-unit')), month = num($('ef-month')) || 1000;
      var iceEff = num($('ef-ice-eff')), icePrice = num($('ef-ice-price'));
      var perKmEv = unit / effv;
      var evMonth = perKmEv * month;
      var html = '';
      var equiv = icePrice && unit ? (icePrice / unit) * effv : 0; // 같은 돈으로 달리는 거리 기준 '환산 연비'
      html += hero('내 전기차 전비', effv.toFixed(2) + ' km/kWh', '1km 달리는 데 약 ' + perKmEv.toFixed(1) + '원 (충전 단가 ' + unit.toLocaleString('ko-KR') + '원/kWh)');
      if (iceEff && icePrice) {
        var perKmIce = icePrice / iceEff, iceMonth = perKmIce * month, save = iceMonth - evMonth;
        html += '<div class="vs">' +
          '<div class="vs-card' + (evMonth <= iceMonth ? ' win' : '') + '"><h3>전기차 한 달 충전비</h3><p class="v">' + won(evMonth) + '</p><p>' + month.toLocaleString('ko-KR') + 'km · km당 ' + perKmEv.toFixed(1) + '원</p></div>' +
          '<div class="vs-card' + (iceMonth < evMonth ? ' win' : '') + '"><h3>내연기관차 한 달 기름값</h3><p class="v">' + won(iceMonth) + '</p><p>연비 ' + iceEff + 'km/L · km당 ' + perKmIce.toFixed(1) + '원</p></div>' +
          '</div>';
        html += '<table class="out-table">' +
          row('내연기관으로 치면 연비', '약 ' + equiv.toFixed(1) + ' km/L', '', '같은 돈으로 달리는 거리로 환산 (' + $('ef-ice-type').options[$('ef-ice-type').selectedIndex].text + ' ' + icePrice.toLocaleString('ko-KR') + '원/L)') +
          row(save >= 0 ? '한 달에 아끼는 돈' : '한 달에 더 드는 돈', won(Math.abs(save)), save >= 0 ? 'total minus' : 'total') +
          row('1년이면', manwon(Math.abs(save) * 12), save >= 0 ? 'minus' : '') + '</table>';
      }
      out.innerHTML = html;
    });
  }


  /* =========================================================
     6. 자동차 할부
     ========================================================= */
  function initLoan() {
    var form = $('loan-form'); if (!form) return;
    var out = $('ln-out');
    function toggle() { $('ln-balloon-wrap').hidden = radioVal('ln-type') !== 'balloon'; }
    form.querySelectorAll('input[name="ln-type"]').forEach(function (r) { r.addEventListener('change', toggle); });
    toggle();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var price = num($('ln-price')) * 10000, down = num($('ln-down')) * 10000;
      var months = Math.round(num($('ln-months'))), rate = num($('ln-rate'));
      var type = radioVal('ln-type');
      var P = price - down;
      if (!price || P <= 0) { out.innerHTML = '<p class="note note-warn" role="alert">차량 가격과 선수금을 확인해 주세요. 빌리는 돈이 0원보다 커야 합니다.</p>'; return; }
      if (!months || months < 1 || months > 120) { out.innerHTML = '<p class="note note-warn" role="alert">할부 기간을 1~120개월 사이로 넣어 주세요.</p>'; return; }
      var r = rate / 100 / 12, rows = [], bal = P, totalInt = 0, first = 0, last = 0;
      var balloon = type === 'balloon' ? P * Math.min(90, num($('ln-balloon'))) / 100 : 0;
      for (var i = 1; i <= months; i++) {
        var interest = bal * r, principal, pay;
        if (type === 'equal-principal') { principal = P / months; pay = principal + interest; }
        else {
          var amortBase = P - balloon;
          var annuity = r ? (amortBase * r) / (1 - Math.pow(1 + r, -months)) + balloon * r : amortBase / months;
          if (type === 'balloon') { principal = annuity - interest; if (i === months) principal += balloon; pay = annuity + (i === months ? balloon : 0); }
          else { pay = r ? (P * r) / (1 - Math.pow(1 + r, -months)) : P / months; principal = pay - interest; }
        }
        bal = Math.max(0, bal - principal); totalInt += interest;
        if (i === 1) first = pay; if (i === months) last = pay;
        rows.push([i, pay, principal, interest, bal]);
      }
      var heroLabel = type === 'equal-principal' ? '첫 달 내는 돈 (점점 줄어요)' : '매달 내는 돈';
      var heroVal = type === 'balloon' ? won(first) : won(first);
      var sub = '빌리는 돈 ' + manwon(P) + ' · ' + months + '개월 · 연 ' + rate + '%';
      var html = hero(heroLabel, heroVal, sub);
      html += '<table class="out-table">' +
        row('빌리는 돈 (할부 원금)', manwon(P), '', '차량 가격 ' + manwon(price) + ' − 선수금 ' + manwon(down)) +
        row('총 이자', won(totalInt)) +
        row('총 내는 돈 (원금 + 이자)', manwon(P + totalInt), 'total') +
        (type === 'equal-principal' ? row('마지막 달 내는 돈', won(last)) : '') +
        (type === 'balloon' ? row('마지막 달 한꺼번에 내는 돈', manwon(last), '', '유예금 ' + manwon(balloon) + ' + 그달 할부금') : '') +
        row('차값 + 선수금 + 이자 합계', manwon(price + totalInt), '', '취등록세·보험료는 빠져 있어요') +
        '</table>';
      var show = rows.filter(function (x, idx) { return idx < 12 || idx === rows.length - 1; });
      html += '<details class="checker" style="padding:14px 18px"><summary style="font-weight:800;cursor:pointer;min-height:40px;display:flex;align-items:center">월별 상환표 보기 (처음 12개월 + 마지막 달)</summary><div class="table-wrap"><table class="out-table" style="margin-top:10px"><tr><th scope="col">회차</th><td><b>내는 돈</b></td><td><b>원금</b></td><td><b>이자</b></td><td><b>남은 원금</b></td></tr>' +
        show.map(function (x) { return '<tr><th scope="row">' + x[0] + '회</th><td>' + won(x[1]) + '</td><td>' + won(x[2]) + '</td><td>' + won(x[3]) + '</td><td>' + won(x[4]) + '</td></tr>'; }).join('') +
        '</table></div></details>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     7. 자동차 정기검사 시기 (비사업용 승용차)
     ========================================================= */
  function ymd(d) { return d.getFullYear() + '년 ' + (d.getMonth() + 1) + '월 ' + d.getDate() + '일'; }
  function addYears(d, n) { var x = new Date(d.getTime()); x.setFullYear(x.getFullYear() + n); return x; }
  function addDays(d, n) { var x = new Date(d.getTime()); x.setDate(x.getDate() + n); return x; }
  function dayDiff(a, b) { return Math.round((Date.UTC(a.getFullYear(), a.getMonth(), a.getDate()) - Date.UTC(b.getFullYear(), b.getMonth(), b.getDate())) / 86400000); }
  function parseDate(v) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; }
  function finePenalty(lateDays) { // 검사기간 만료 후 지연 일수
    if (lateDays <= 0) return 0;
    if (lateDays <= 30) return 40000;
    if (lateDays >= 115) return 600000;
    return Math.min(600000, 40000 + Math.floor((lateDays - 30) / 3) * 20000);
  }
  function initInspection() {
    var form = $('insp-form'); if (!form) return;
    var out = $('in-out');
    function toggle() { var m = radioVal('in-mode'); $('in-reg-wrap').hidden = m !== 'reg'; $('in-exp-wrap').hidden = m !== 'exp'; }
    form.querySelectorAll('input[name="in-mode"]').forEach(function (r) { r.addEventListener('change', toggle); }); toggle();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var today = new Date(); today.setHours(0, 0, 0, 0);
      var exp, firstExp = null;
      if (radioVal('in-mode') === 'reg') {
        var reg = parseDate($('in-reg').value);
        if (!reg) { out.innerHTML = '<p class="note note-warn" role="alert">처음 등록한 날짜를 골라 주세요.</p>'; return; }
        exp = addDays(addYears(reg, reg >= new Date(2025, 0, 1) ? 5 : 4), -1); firstExp = exp; // 2025-01-01 이후 등록 신차는 첫 검사 5년
        while (dayDiff(addDays(exp, 31), today) < 0) exp = addYears(exp, 2);
      } else {
        exp = parseDate($('in-exp').value);
        if (!exp) { out.innerHTML = '<p class="note note-warn" role="alert">검사 유효기간 만료일을 골라 주세요.</p>'; return; }
      }
      var start = addDays(exp, -90), end = addDays(exp, 31);
      var dStart = dayDiff(start, today), dEnd = dayDiff(end, today);
      var status, label;
      if (dStart > 0) { status = '아직 검사 기간이 아니에요'; label = '검사 시작까지 D-' + dStart; }
      else if (dEnd >= 0) { status = '지금 검사받을 수 있어요'; label = '마감까지 D-' + dEnd; }
      else { status = '검사 기간이 지났어요'; label = '마감 후 ' + (-dEnd) + '일 지남'; }
      var html = hero(status, label, '검사 기간: ' + ymd(start) + ' ~ ' + ymd(end));
      html += '<table class="out-table">' +
        (firstExp && firstExp.getTime() !== exp.getTime() ? row('첫 검사 만료일', ymd(firstExp), '', '그 뒤 검사를 기간 안에 받았다고 보고 계산했어요. 못 받았다면 지금 바로 검사받으세요') : '') +
        row('검사 유효기간 만료일', ymd(exp), '', '자동차등록증 아래쪽 검사 칸에 적힌 날짜와 같아야 해요') +
        row('검사받을 수 있는 기간', ymd(start) + ' ~ ' + ymd(end), 'total', '만료일 90일 전부터 31일 뒤까지') +
        row('이번에 받으면 다음 만료일', ymd(addYears(exp, 2)), '', '비영업용 승용차는 2년마다') +
        (dEnd < 0 ? row('지금 받으면 과태료 (예상)', won(finePenalty(-dEnd)), '', '30일 이내 4만 원, 이후 3일마다 2만 원씩, 최대 60만 원') : row('늦으면 과태료', '4만 원부터', '', '마감 다음 날부터 30일 이내 4만 원, 최대 60만 원')) +
        '</table>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     8. 운전면허 갱신(적성검사) 시기
     ========================================================= */
  function ageOn(birth, d) { var a = d.getFullYear() - birth.getFullYear(); if (d.getMonth() < birth.getMonth() || (d.getMonth() === birth.getMonth() && d.getDate() < birth.getDate())) a--; return a; }
  function initLicense() {
    var form = $('lic-form'); if (!form) return;
    var out = $('li-out');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var birth = parseDate($('li-birth').value), base = parseDate($('li-base').value), kind = radioVal('li-kind');
      if (!birth || !base) { out.innerHTML = '<p class="note note-warn" role="alert">생년월일과 마지막 갱신일(또는 합격일)을 골라 주세요.</p>'; return; }
      if (dayDiff(base, birth) < 0) { out.innerHTML = '<p class="note note-warn" role="alert">갱신일이 생년월일보다 빠릅니다. 날짜를 다시 확인해 주세요.</p>'; return; }
      var today = new Date(); today.setHours(0, 0, 0, 0);
      var ageBase = ageOn(birth, base);
      var cycle = ageBase >= 75 ? 3 : (ageBase >= 65 ? 5 : 10);
      var dueYear = base.getFullYear() + cycle;
      var bday = new Date(dueYear, birth.getMonth(), Math.min(birth.getDate(), new Date(dueYear, birth.getMonth() + 1, 0).getDate()));
      var start = new Date(bday.getTime()); start.setMonth(start.getMonth() - 6);
      var end = new Date(bday.getTime()); end.setMonth(end.getMonth() + 6);
      var dS = dayDiff(start, today), dE = dayDiff(end, today);
      var status = dS > 0 ? '아직 갱신 기간이 아니에요' : (dE >= 0 ? '지금 갱신할 수 있어요' : '갱신 기간이 지났어요');
      var label = dS > 0 ? '시작까지 D-' + dS : (dE >= 0 ? '마감까지 D-' + dE : '마감 후 ' + (-dE) + '일 지남');
      var ageAtDue = ageOn(birth, bday);
      var test = (kind === '1' || ageAtDue >= 70) ? '적성검사 (신체검사 포함)' : '면허증 갱신';
      var html = hero(status, label, '갱신 기간: ' + ymd(start) + ' ~ ' + ymd(end));
      html += '<table class="out-table">' +
        row('갱신 주기', cycle + '년', '', '마지막 갱신일(또는 합격일)에 만 ' + ageBase + '세 · 65세 미만 10년, 65~74세 5년, 75세 이상 3년') +
        row('갱신 기간', ymd(start) + ' ~ ' + ymd(end), 'total', dueYear + '년 생일 앞뒤 6개월씩') +
        row('받아야 하는 것', test, '', kind === '1' ? '1종 면허는 적성검사 대상' : '2종도 70세 이상이면 적성검사 대상') +
        (ageAtDue >= 75 ? row('먼저 할 일', '교통안전교육 + 인지능력검사', '', '75세 이상은 갱신 전에 마쳐야 접수돼요') : '') +
        row('기간을 넘기면', test.indexOf('적성검사') === 0 ? '과태료 3만 원' : '과태료 2만 원', '', test.indexOf('적성검사') === 0 ? '적성검사 기간이 끝난 다음 날부터 1년이 지나면 면허가 취소될 수 있어요' : '2종 70세 미만 갱신은 과태료만 있고, 늦어도 면허가 취소되지는 않아요') +
        '</table>';
      out.innerHTML = html;
    });
  }

  /* =========================================================
     공통: 결과로 이동, 결과 공유 링크, 오류 제보
     ========================================================= */
  function formState(form) {
    var p = new URLSearchParams();
    form.querySelectorAll('input, select').forEach(function (el) {
      if (el.type === 'radio') { if (el.checked) p.set(el.name, el.value); return; }
      if (el.type === 'checkbox') { p.set(el.id, el.checked ? '1' : '0'); return; }
      if (el.id && el.value !== '' && !el.disabled) p.set(el.id, el.value);
    });
    p.set('go', '1');
    return location.origin + location.pathname + '?' + p.toString();
  }
  function restoreState(form) {
    var p = new URLSearchParams(location.search);
    if (p.get('go') !== '1') return;
    var first = [], rest = [];
    p.forEach(function (v, k) { if (/-(car|eng)$/.test(k)) first.push([k, v]); else rest.push([k, v]); });
    first.sort(function (a) { return /-car$/.test(a[0]) ? -1 : 1; }).forEach(function (kv) {
      var el = document.getElementById(kv[0]); if (!el || !form.contains(el)) return;
      el.value = kv[1]; el.dispatchEvent(new Event('change'));
    });
    rest.forEach(function (kv) {
      var k = kv[0], v = kv[1];
      var radios = form.querySelectorAll('input[type="radio"][name="' + k + '"]');
      if (radios.length) { radios.forEach(function (r) { r.checked = r.value === v; if (r.checked) r.dispatchEvent(new Event('change')); }); return; }
      var el = document.getElementById(k); if (!el || !form.contains(el)) return;
      if (el.type === 'checkbox') el.checked = v === '1'; else el.value = v;
      el.dispatchEvent(new Event('input'));
    });
    setTimeout(function () { if (form.requestSubmit) form.requestSubmit(); else form.dispatchEvent(new Event('submit', { cancelable: true })); }, 0);
  }
  var KAKAO_KEY = '190605e95b8cffea70f954151f808dd4';
  var kakaoReady = null;
  function loadKakao() {
    if (kakaoReady) return kakaoReady;
    kakaoReady = new Promise(function (ok, fail) {
      if (window.Kakao) return ok(window.Kakao);
      var sc = document.createElement('script');
      sc.src = 'https://t1.kakaocdn.net/kakao_js_sdk/2.7.4/kakao.min.js';
      sc.crossOrigin = 'anonymous';
      sc.onload = function () { ok(window.Kakao); };
      sc.onerror = function () { kakaoReady = null; fail(); };
      document.head.appendChild(sc);
    }).then(function (K) { if (!K.isInitialized()) K.init(KAKAO_KEY); return K; });
    return kakaoReady;
  }
  function enhance(form) {
    var out = form.querySelector('.calc-out'); if (!out) return;
    form.addEventListener('submit', function () {
      setTimeout(function () {
        if (!out.querySelector('.out-hero')) return;
        var bar = document.createElement('div');
        bar.className = 'share-bar';
        bar.innerHTML = '<button type="button" class="btn btn-kakao" data-kakao>카카오톡 공유</button><button type="button" class="btn btn-line" data-share>결과 공유하기</button><button type="button" class="btn btn-line" data-copy>결과 링크 복사</button>' +
          '<a class="share-fix" href="' + (location.pathname.indexOf('/tools/') >= 0 ? '../' : '') + 'contact.html">계산이 이상한가요? 알려 주세요</a><span class="share-msg" role="status"></span>';
        out.appendChild(bar);
        var url = formState(form), msg = bar.querySelector('.share-msg');
        var shareBtn = bar.querySelector('[data-share]');
        if (!navigator.share) shareBtn.hidden = true;
        loadKakao().catch(function () {});
        bar.querySelector('[data-kakao]').addEventListener('click', function () {
          loadKakao().then(function (K) {
            var heroEl = out.querySelector('.out-hero');
            var summary = heroEl ? heroEl.innerText.replace(/\s+/g, ' ').trim() : '';
            K.Share.sendDefault({
              objectType: 'feed',
              content: {
                title: (document.querySelector('h1') || {}).textContent || '카스펙북 계산기',
                description: summary.slice(0, 100),
                imageUrl: 'https://carspecbook.com/icon-512.png',
                link: { mobileWebUrl: url, webUrl: url }
              },
              buttons: [{ title: '결과 보기', link: { mobileWebUrl: url, webUrl: url } }]
            });
          }).catch(function () { msg.textContent = '카카오톡 공유를 불러오지 못했어요. "결과 링크 복사"를 눌러 붙여 넣어 주세요.'; });
        });
        shareBtn.addEventListener('click', function () { navigator.share({ title: document.title, url: url }).catch(function () {}); });
        bar.querySelector('[data-copy]').addEventListener('click', function () {
          var done = function () { msg.textContent = '링크를 복사했어요. 카카오톡에 붙여 넣으면 같은 결과가 열려요.'; };
          if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { window.prompt('아래 링크를 복사하세요', url); });
          else window.prompt('아래 링크를 복사하세요', url);
        });
        if (window.innerWidth < 980) out.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 0);
    });
  }

  /* =========================================================
     9. 중고차 예상 시세 (평균 감가율 기준)
     ========================================================= */
  function initUsedCar() {
    var form = $('uc-form'); if (!form) return;
    var out = $('uc-out'), carSel = $('uc-car'), yearSel = $('uc-year');
    var IMPORT = { '벤츠': 1, 'BMW': 1, '테슬라': 1, '아우디': 1 };
    // 중형차 기준 연차별 잔존가치 (공개 평균: 1년 82%, 3년 65%, 5년 56%, 10년 뒤 해마다 약 3%)
    var BASE = [1, 0.82, 0.72, 0.65, 0.60, 0.56, 0.53, 0.50, 0.47, 0.445, 0.42];
    var FIVE = { mini: 0.55, small: 0.52, mid: 0.48, large: 0.39 }; // 5년 잔존가치 목표
    function setRadio(name, v) { var r = form.querySelector('input[name="' + name + '"][value="' + v + '"]'); if (r) r.checked = true; }
    function baseAt(age) {
      if (age <= 0) return 1;
      if (age >= 10) return BASE[10] * Math.pow(0.97, age - 10);
      var i = Math.floor(age), f = age - i;
      return BASE[i] + (BASE[i + 1] - BASE[i]) * f;
    }
    fillCarSelect(carSel);
    function onCar() {
      var c = findCar(carSel.value); if (!c) return;
      if (+yearSel.value < c.y0 || (+yearSel.value > c.y1 && c.y1 < 2026)) yearSel.value = String(Math.max(2005, Math.min(2027, Math.round((c.y0 + Math.min(c.y1, 2026)) / 2))));
      var f = (c.e && c.e[0] && c.e[0].f) || 'gas';
      setRadio('uc-fuel', f === 'ev' || f === 'h2' ? 'ev' : (f === 'hev' || f === 'phev' ? 'hev' : 'ice'));
      if (IMPORT[c.mk]) setRadio('uc-size', 'large');
      var cc = (c.e && c.e[0] && c.e[0].cc) || 0;
      if (!IMPORT[c.mk] && cc) setRadio('uc-size', cc < 1000 ? 'mini' : (cc < 1700 ? 'small' : (cc >= 3000 ? 'large' : 'mid')));
    }
    carSel.addEventListener('change', onCar);
    if (preselectFromUrl(carSel)) onCar();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var price = num($('uc-price')) * 10000, km = num($('uc-km'));
      var year = +yearSel.value, now = new Date();
      if (!price || price < 3000000) { out.innerHTML = '<p class="note note-warn" role="alert">신차 가격을 만 원 단위로 넣어 주세요. (예: 3,000 → 3천만 원)</p>'; return; }
      // 등록 연도 7월을 기준으로 지금까지 탄 기간
      var age = Math.max(0, (now.getFullYear() + now.getMonth() / 12) - (year + 0.5));
      var size = radioVal('uc-size') || 'mid', fuel = radioVal('uc-fuel') || 'ice', acc = radioVal('uc-acc') || 'none';
      var k = (1 - FIVE[size]) / (1 - BASE[5]);
      if (fuel === 'ev') k *= 1.15; else if (fuel === 'hev') k *= 0.92;
      var keep = Math.max(0.05, 1 - (1 - baseAt(age)) * k);
      var expectKm = Math.max(1, age) * 15000, diff = km - expectKm;
      var kmAdj = diff > 0 ? -Math.min(0.30, diff / 10000 * 0.05) : Math.min(0.08, -diff / 10000 * 0.03);
      if (age < 0.5) kmAdj = Math.min(kmAdj, 0);
      var accAdj = acc === 'major' ? -0.25 : (acc === 'minor' ? -0.10 : 0);
      var base = price * keep, val = base * (1 + kmAdj) * (1 + accAdj);
      var lo = Math.floor(val * 0.92 / 100000) * 10, hi = Math.ceil(val * 1.08 / 100000) * 10; // 만 원, 10만 단위
      var yrs = age < 1 ? Math.round(age * 12) + '개월' : (Math.round(age * 10) / 10) + '년';
      var html = hero('예상 중고차 시세', '약 ' + lo.toLocaleString('ko-KR') + '만 ~ ' + hi.toLocaleString('ko-KR') + '만 원',
        year + '년 등록 · ' + yrs + ' 탄 차 · ' + Math.round(km).toLocaleString('ko-KR') + 'km');
      html += '<table class="out-table">' +
        row('신차 가격', manwon(price)) +
        row('연식으로 남은 가치', Math.round(keep * 100) + '%', '', '차 크기·연료 반영, 감가 약 ' + manwon(Math.round((price - base) / 10000) * 10000)) +
        row('주행거리 보정', (kmAdj >= 0 ? '+' : '') + Math.round(kmAdj * 100) + '%', '', '같은 연식 평균 ' + Math.round(expectKm).toLocaleString('ko-KR') + 'km 기준 (1년 1만 5천 km)') +
        row('사고 이력 보정', (accAdj ? Math.round(accAdj * 100) + '%' : '없음')) +
        row('예상 시세 (가운데 값)', manwon(Math.round(val / 10000) * 10000), 'total') +
        '</table>' +
        '<p class="note note-info">딜러가 사 주는 값(매입가)은 이보다 낮을 수 있어요. 실제 거래 평균가는 <a href="https://www.car365.go.kr" target="_blank" rel="noopener">자동차365</a>에서 차량번호로 무료 확인하세요.</p>';
      out.innerHTML = html;
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    commaInputs();
    initCarTax(); initAcqTax(); initEvSubsidy(); initFuel(); initEvEff(); initLoan(); initInspection(); initLicense(); initUsedCar();
    document.querySelectorAll('form.calc-form').forEach(function (f) { enhance(f); restoreState(f); });
  });
})();
