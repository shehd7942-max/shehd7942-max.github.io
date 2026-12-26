/* =========================================================
   카스펙북(CAR SPEC BOOK) — 공통 스크립트
   1) 글씨 크기 조절  2) 차량 선택기 + 이름 검색
   3) 제조사 탭 · 차급 필터  4) 주행거리 교체 시기
   ========================================================= */
(function () {
  'use strict';

  /* ---------- 0. 휴대폰 메뉴 버튼 (메뉴를 접어 머리말을 한 줄로) ---------- */
  (function () {
    var headIn = document.querySelector('.site-head .head-in');
    var nav = document.querySelector('.site-menu.v2');
    if (!headIn || !nav) return;
    document.documentElement.classList.add('js-menu');
    if (!nav.id) nav.id = 'site-menu';
    var fs = headIn.querySelector('.fontsize');
    var menuIn = nav.querySelector('.menu-in');
    if (fs && menuIn) {
      var copy = fs.cloneNode(true);
      copy.className = 'menu-fs';
      copy.removeAttribute('role');
      copy.setAttribute('role', 'group');
      menuIn.insertBefore(copy, menuIn.firstChild);
    }
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'menu-toggle';
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', nav.id);
    btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>메뉴</span>';
    headIn.appendChild(btn);
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(open));
      btn.querySelector('span').textContent = open ? '닫기' : '메뉴';
      /* 휴대폰: 메뉴를 열면 묶음을 모두 펼쳐 두 번 누르지 않게 한다 */
      nav.querySelectorAll('details.dd').forEach(function (d) { d.open = open; });
    });
    /* 컴퓨터: 하나를 열면 다른 것은 닫고, 바깥을 누르거나 Esc 를 누르면 닫는다 */
    var dds = nav.querySelectorAll('details.dd');
    var wide = function () { return window.matchMedia('(min-width: 980px)').matches; };
    dds.forEach(function (d) {
      d.addEventListener('toggle', function () {
        if (d.open && wide()) dds.forEach(function (o) { if (o !== d) o.open = false; });
      });
    });
    document.addEventListener('click', function (e) {
      if (wide() && !nav.contains(e.target)) dds.forEach(function (d) { d.open = false; });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && wide()) dds.forEach(function (d) { d.open = false; });
    });
  })();


  /* ---------- 0-3. 접힌 묶음: 주소(#cars 등)로 오면 펼쳐서 보여 준다 ---------- */
  (function () {
    function openFor(hash) {
      if (!hash || hash.length < 2) return;
      var el = null;
      try { el = document.getElementById(decodeURIComponent(hash.slice(1))); } catch (e) { return; }
      var f = el && el.closest ? el.closest('details.fold') : null;
      if (f && !f.open) { f.open = true; setTimeout(function () { el.scrollIntoView(); }, 0); }
    }
    openFor(location.hash);
    window.addEventListener('hashchange', function () { openFor(location.hash); });
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href*="#"]');
      if (!a) return;
      var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
      if (u.pathname.replace(/index\.html$/, '') === location.pathname.replace(/index\.html$/, '') && u.hash) setTimeout(function () { openFor(u.hash); }, 0);
    });
  })();

  /* ---------- 0-2. 문장 복사 버튼 ---------- */
  document.querySelectorAll('.copy-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var el = document.querySelector(btn.getAttribute('data-copy'));
      if (!el) return;
      var text = el.innerText.trim();
      var done = function () { var t = btn.textContent; btn.textContent = '복사했어요 ✓'; setTimeout(function () { btn.textContent = t; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { window.prompt('아래 문장을 길게 눌러 복사하세요', text); });
      } else { window.prompt('아래 문장을 길게 눌러 복사하세요', text); }
    });
  });

  /* ---------- 1. 글씨 크기 ---------- */
  var FS_KEY = 'carCareFontSize';
  var fsButtons = document.querySelectorAll('.fs-btn');

  function applyFontSize(size) {
    document.documentElement.style.fontSize = size + 'px';
    document.documentElement.setAttribute('data-fontsize', String(size));
    fsButtons.forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.size === String(size)));
    });
    try { localStorage.setItem(FS_KEY, String(size)); } catch (e) { /* 저장 못 해도 무시 */ }
  }

  if (fsButtons.length) {
    fsButtons.forEach(function (b) {
      b.addEventListener('click', function () { applyFontSize(b.dataset.size); });
    });
    var saved = null;
    try { saved = localStorage.getItem(FS_KEY); } catch (e) { saved = null; }
    applyFontSize(saved || '18');
  }

  /* 페이지에 심은 JSON 데이터 읽기 (구형 window 변수도 함께 지원) */
  function readData(id, globalName) {
    var el = document.getElementById(id);
    if (el) {
      try { return JSON.parse(el.textContent); } catch (e) { /* 아래 전역 변수로 */ }
    }
    return window[globalName] || null;
  }

  /* ---------- 2. 차종 목록 (제조사 탭 · 차급 필터) ---------- */
  var browser = document.querySelector('.car-browser');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-maker-tab]'));
  var groupTabs = Array.prototype.slice.call(document.querySelectorAll('[data-maker-group]'));
  var panels = Array.prototype.slice.call(document.querySelectorAll('[data-maker-panel]'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('[data-grade]'));
  var emptyNote = document.getElementById('search-empty');

  function panelOf(maker) {
    return panels.filter(function (p) { return p.getAttribute('data-maker-panel') === maker; })[0] || null;
  }

  function modelsOf(panel) {
    return panel ? Array.prototype.slice.call(panel.querySelectorAll('.model-card')) : [];
  }

  function activeMaker() {
    var on = tabs.filter(function (t) { return t.getAttribute('aria-pressed') === 'true'; })[0];
    return on ? on.getAttribute('data-maker-tab') : null;
  }

  function activeGrade() {
    var on = chips.filter(function (c) { return c.getAttribute('aria-pressed') === 'true'; })[0];
    return on ? on.getAttribute('data-grade') : 'all';
  }

  function applyGrade() {
    var grade = activeGrade();
    var panel = panelOf(activeMaker());
    if (!panel) { return; }
    var shown = 0;
    modelsOf(panel).forEach(function (m) {
      var cats = ' ' + (m.getAttribute('data-cats') || '') + ' ';
      var hit = grade === 'all' || cats.indexOf(' ' + grade + ' ') !== -1;
      m.hidden = !hit;
      if (hit) { shown += 1; }
    });
    var empty = panel.querySelector('.panel-empty');
    if (empty) { empty.hidden = shown !== 0; }
    foldPanel(panel);
  }

  /* 모델이 많으면 처음 6개만 보여 주고 '더 보기'로 펼친다 (검색 중에는 전부 보임) */
  var FOLD_AT = 6;
  function foldPanel(panel) {
    if (!panel) { return; }
    var grid = panel.querySelector('.model-grid');
    if (!grid) { return; }
    var visible = modelsOf(panel).filter(function (m) { return !m.hidden; });
    var open = panel.getAttribute('data-open') === '1';
    visible.forEach(function (m, i) { m.classList.toggle('is-folded', !open && i >= FOLD_AT); });
    modelsOf(panel).forEach(function (m) { if (m.hidden) { m.classList.remove('is-folded'); } });
    var btn = panel.querySelector('.fold-more');
    var rest = visible.length - FOLD_AT;
    if (rest <= 0 || open) { if (btn) { btn.hidden = true; } return; }
    if (!btn) {
      btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'fold-more';
      btn.addEventListener('click', function () {
        panel.setAttribute('data-open', '1');
        foldPanel(panel);
      });
      grid.parentNode.insertBefore(btn, grid.nextSibling);
    }
    btn.hidden = false;
    btn.textContent = '모델 ' + rest + '개 더 보기';
  }
  panels.forEach(foldPanel);

  function setGrade(grade) {
    chips.forEach(function (c) {
      c.setAttribute('aria-pressed', String(c.getAttribute('data-grade') === grade));
    });
    applyGrade();
  }

  function syncGroup(group) {
    groupTabs.forEach(function (g) {
      g.setAttribute('aria-pressed', String(g.getAttribute('data-maker-group') === group));
    });
    tabs.forEach(function (t) { t.hidden = t.getAttribute('data-group') !== group; });
  }

  function showMaker(maker, opts) {
    var target = panelOf(maker);
    if (!target) { return; }
    var tab = tabs.filter(function (t) { return t.getAttribute('data-maker-tab') === maker; })[0];
    if (tab) { syncGroup(tab.getAttribute('data-group')); }
    tabs.forEach(function (t) {
      t.setAttribute('aria-pressed', String(t.getAttribute('data-maker-tab') === maker));
    });
    panels.forEach(function (p) { p.hidden = p !== target; });
    if (!(opts && opts.keepGrade)) { setGrade('all'); }
    if (emptyNote) { emptyNote.hidden = true; }
  }

  groupTabs.forEach(function (g) {
    g.addEventListener('click', function () {
      var group = g.getAttribute('data-maker-group');
      syncGroup(group);
      var first = tabs.filter(function (t) { return t.getAttribute('data-group') === group; })[0];
      if (first) { showMaker(first.getAttribute('data-maker-tab')); }
    });
  });

  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      showMaker(tab.getAttribute('data-maker-tab'));
    });
  });

  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      setGrade(chip.getAttribute('data-grade'));
    });
  });

  /* 주소에 ?maker=기아 나 #maker-기아 가 있으면 그 탭으로 연다 (상세 페이지의 제조사 링크) */
  (function () {
    if (!tabs.length) { return; }
    var fromQuery = null;
    try {
      fromQuery = new URLSearchParams(window.location.search).get('maker');
    } catch (e) { fromQuery = null; }
    var fromHash = null;
    if (window.location.hash.indexOf('#maker-') === 0) {
      fromHash = decodeURIComponent(window.location.hash.replace('#maker-', ''));
    }
    var wanted = fromQuery || fromHash;
    if (wanted && panelOf(wanted)) { showMaker(wanted); }
  })();

  /* ---------- 3. 차량 선택기 + 이름 검색 ---------- */
  var pickerForm = document.getElementById('car-picker');
  var PICK_DATA = readData('pick-data', 'CAR_PICKER_DATA');

  var searchInput = document.getElementById('car-search');

  function norm(s) {
    return String(s || '').toLowerCase().replace(/\s+/g, '');
  }

  /* 목록에서 이름으로 찾기 — 찾는 동안에는 모든 제조사를 연다 */
  function filterCars(query, scrollTo) {
    var q = norm(query);
    var searching = q !== '';
    var total = 0;

    if (browser) { browser.classList.toggle('is-searching', searching); }

    if (!searching) {
      panels.forEach(function (p) { p.hidden = true; });
      var current = panelOf(activeMaker());
      if (current) { current.hidden = false; }
      modelsOf(current).forEach(function (m) {
        m.hidden = false;
        Array.prototype.forEach.call(m.querySelectorAll('.gen-row'), function (row) { row.hidden = false; });
      });
      panels.forEach(function (p) {
        var empty = p.querySelector('.panel-empty');
        if (empty) { empty.hidden = true; }
      });
      if (emptyNote) { emptyNote.hidden = true; }
      setGrade('all');
      return;
    }

    /* 접어 둔 차종 목록이면 펼쳐서 결과가 보이게 한다 */
    var carsFold = document.getElementById('cars-fold');
    if (carsFold && !carsFold.open) { carsFold.open = true; }
    panels.forEach(function (panel) { panel.hidden = false; });
    panels.forEach(function (panel) {
      var shownInPanel = 0;
      modelsOf(panel).forEach(function (m) {
        var rows = Array.prototype.slice.call(m.querySelectorAll('.gen-row'));
        var rowHit = 0;
        rows.forEach(function (row) {
          var hit = norm(row.getAttribute('data-search')).indexOf(q) !== -1;
          row.hidden = !hit;
          if (hit) { rowHit += 1; }
        });
        var modelHit = norm(m.getAttribute('data-search')).indexOf(q) !== -1;
        var show = modelHit || rowHit > 0;
        m.hidden = !show;
        if (show) {
          shownInPanel += 1;
          total += 1;
        }
      });
      var empty = panel.querySelector('.panel-empty');
      if (empty) { empty.hidden = true; }
    });
    if (emptyNote) { emptyNote.hidden = total !== 0; }

    if (scrollTo) {
      var target = document.getElementById('cars');
      if (target) { target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    }
  }

  if (searchInput) {
    var searchTimer = null;
    searchInput.addEventListener('input', function () {
      window.clearTimeout(searchTimer);
      var value = searchInput.value;
      searchTimer = window.setTimeout(function () { filterCars(value, false); }, 140);
    });
  }

  if (pickerForm && PICK_DATA) {
    var DATA = PICK_DATA;
    var makerSel = document.getElementById('pick-maker');
    var modelSel = document.getElementById('pick-model');
    var genSel = document.getElementById('pick-gen');
    var hint = document.getElementById('picker-hint');
    var HINT_BASE = hint ? hint.textContent : '';

    function resetSelect(sel, placeholder) {
      sel.innerHTML = '';
      var o = document.createElement('option');
      o.value = '';
      o.textContent = placeholder;
      sel.appendChild(o);
      sel.disabled = true;
    }

    function say(msg) {
      if (hint) { hint.textContent = msg || HINT_BASE; }
    }

    var plain = function (sel) {
      return sel && sel.selectedIndex >= 0 ? sel.options[sel.selectedIndex].textContent.replace(/\s*\(.*\)$/, '') : '';
    };

    function updateHint() {
      if (!genSel.value) { say(''); return; }
      say('확인하기를 누르면 ' + plain(makerSel) + ' ' + plain(modelSel) + ' ' +
          plain(genSel) + ' 페이지로 갑니다.');
    }

    DATA.forEach(function (m) {
      var o = document.createElement('option');
      o.value = m.maker;
      var n = 0; m.models.forEach(function (x) { n += x.gens.length; });
      o.textContent = m.maker + ' (' + n + '종)';
      makerSel.appendChild(o);
    });

    makerSel.addEventListener('change', function () {
      var found = null;
      DATA.forEach(function (m) { if (m.maker === makerSel.value) { found = m; } });
      resetSelect(modelSel, '차량명 선택');
      resetSelect(genSel, '연식 선택');
      if (!found) { say(''); return; }
      found.models.forEach(function (md) {
        var o = document.createElement('option');
        o.value = md.model;
        o.textContent = md.model + ' (' + md.gens.length + '개 연식)';
        modelSel.appendChild(o);
      });
      modelSel.disabled = false;
      say('차량명을 고르면 연식이 나옵니다.');
    });

    modelSel.addEventListener('change', function () {
      var makerKey = makerSel.value, modelKey = modelSel.value;
      var gens = [];
      DATA.forEach(function (m) {
        if (m.maker !== makerKey) { return; }
        m.models.forEach(function (md) { if (md.model === modelKey) { gens = md.gens; } });
      });
      resetSelect(genSel, '연식 선택');
      gens.forEach(function (g) {
        var o = document.createElement('option');
        o.value = g.slug;
        o.textContent = g.label;
        genSel.appendChild(o);
      });
      genSel.disabled = false;
      if (gens.length === 1) { genSel.value = gens[0].slug; }
      say('');
      updateHint();
    });

    genSel.addEventListener('change', updateHint);

    pickerForm.addEventListener('submit', function (ev) {
      ev.preventDefault();

      /* 1) 연식까지 골랐으면 바로 그 차의 규격 페이지로 */
      if (genSel.value) {
        window.location.href = 'cars/' + genSel.value + '.html';
        return;
      }
      /* 2) 이름을 적었으면 목록에서 찾아 준다 */
      var q = searchInput ? searchInput.value.trim() : '';
      if (q) {
        filterCars(q, true);
        if (hint) { hint.textContent = '목록에서 「' + q + '」을(를) 찾았습니다. 카드를 눌러 규격을 확인하세요.'; }
        return;
      }
      if (!makerSel.value) { say('먼저 제조사를 골라 주세요.'); makerSel.focus(); return; }
      if (!modelSel.value) { say('차량명을 골라 주세요.'); modelSel.focus(); return; }
      say('연식을 골라 주세요.');
      genSel.focus();
    });
  }

  /* ---------- 4. 주행거리로 교체 시기 확인 ---------- */
  var CARS = readData('calc-data', 'CAR_CALC_DATA') || {};
  var calcForm = document.getElementById('calc-form');
  var calcResult = document.getElementById('calc-result');

  if (calcForm && calcResult) {
    var carSelect = document.getElementById('calc-car');
    var totalInput = document.getElementById('calc-total');
    var oilInput = document.getElementById('calc-oil');

    var toNumber = function (raw) {
      if (raw === null || raw === undefined) { return NaN; }
      var cleaned = String(raw).replace(/[^0-9]/g, '');
      if (cleaned === '') { return NaN; }
      return parseInt(cleaned, 10);
    };

    var badge = function (remain, period) {
      if (remain <= 0) { return { cls: 'badge-now', text: '지금 교체' }; }
      if (remain <= Math.max(1500, Math.round(period * 0.15))) {
        return { cls: 'badge-soon', text: '곧 교체' };
      }
      return { cls: 'badge-ok', text: '아직 괜찮음' };
    };

    var card = function (name, remainText, remain, period) {
      var b = badge(remain, period);
      return '<div class="result-card">' +
        '<span class="r-name">' + name + '</span>' +
        '<span class="badge ' + b.cls + '">' + b.text + '</span>' +
        '<p class="r-msg">' + remainText + '</p>' +
        '</div>';
    };

    var comma = function (n) { return n.toLocaleString('ko-KR'); };

    var runCalc = function (e) {
      e.preventDefault();
      var car = CARS[carSelect.value];
      var oilName = (car && car.oilName) || '엔진오일';
      var total = toNumber(totalInput.value);
      var oilSince = toNumber(oilInput.value);
      var html = '';

      if (!car) {
        calcResult.innerHTML = '<div class="note note-warn"><p>차종을 먼저 골라 주세요.</p></div>';
        return;
      }
      if (isNaN(total) || total < 0) {
        calcResult.innerHTML = '<div class="note note-warn"><p>계기판에 보이는 총 주행거리를 숫자로 넣어 주세요. (예: 48200)</p></div>';
        totalInput.focus();
        return;
      }

      /* 엔진오일 (전기차는 감속기 오일) */
      var oilVerb = (oilName === '엔진오일') ? '교환' : '점검';
      if (oilName !== '엔진오일') {
        /* 전기차: 확인된 교환 거리가 없어 숫자를 보여 주지 않는다 */
        html += '<div class="result-card"><span class="r-name">' + oilName + '</span><span class="badge badge-soon">설명서 확인</span><p class="r-msg">' + car.oilExtra + '</p></div>';
      } else if (!isNaN(oilSince) && oilSince >= 0) {
        var oilRemain = car.oilKm - oilSince;
        var oilText;
        if (oilRemain > 0) {
          oilText = oilName + ' ' + oilVerb + '하고 ' + comma(oilSince) + 'km 탔습니다. 약 <strong>' + comma(oilRemain) +
            'km</strong> 뒤가 ' + oilVerb + ' 시기입니다. (' + comma(car.oilKm) + 'km 기준) ' + car.oilExtra;
        } else {
          oilText = oilName + ' ' + oilVerb + '하고 ' + comma(oilSince) + 'km 탔습니다. 기준(' + comma(car.oilKm) +
            'km)을 <strong>' + comma(Math.abs(oilRemain)) + 'km</strong> 넘었습니다. ' + car.oilExtra;
        }
        html += card(oilName, oilText, oilRemain, car.oilKm);
      } else {
        html += card(oilName,
          oilName + '을 마지막으로 ' + oilVerb + '하고 나서 몇 km 탔는지 위에 넣으면 정확히 알려 드립니다. 기준은 ' +
          comma(car.oilKm) + 'km입니다. ' + car.oilExtra,
          car.oilKm, car.oilKm);
      }

      /* 주행거리 기준 소모품 */
      car.items.forEach(function (item) {
        var next = Math.ceil((total + 1) / item.km) * item.km;
        var remain = next - total;
        var text = '지금 ' + comma(total) + 'km입니다. 다음 교체 지점은 <strong>' + comma(next) +
          'km</strong>로 약 ' + comma(remain) + 'km 남았습니다. ' + item.note;
        if (total === 0) {
          text = '차를 새로 받으셨다면 ' + comma(item.km) + 'km에서 처음 교체합니다. ' + item.note;
        }
        html += card(item.name, text, remain, item.km);
      });

      /* 달력 기준 안내 */
      html += '<div class="result-card" style="border-left-color:#2b5c96">' +
        '<span class="r-name">에어컨 필터</span>' +
        '<span class="badge badge-soon">달력 기준</span>' +
        '<p class="r-msg">주행거리보다 <strong>1년에 한 번</strong>이 기준입니다. 장마 전인 5~6월에 갈면 여름철 냄새와 김서림이 줄어듭니다.</p>' +
        '</div>';

      html += '<div class="result-card" style="border-left-color:#2b5c96">' +
        '<span class="r-name">타이어 공기압</span>' +
        '<span class="badge badge-soon">한 달에 한 번</span>' +
        '<p class="r-msg">주행거리와 상관없이 <strong>한 달에 한 번</strong>, 주행 전(타이어가 식은 상태)에 확인하세요. 겨울에는 기온이 내려가 공기압도 같이 떨어집니다.</p>' +
        '</div>';

      html += '<p class="buy-note" style="margin-top:4px">※ 차종과 연식에 따라 주기가 다를 수 있습니다. 정확한 값은 차에 들어 있는 취급설명서의 ‘정기 점검’ 표를 확인하세요. 위 계산은 일반적인 기준으로 계산한 참고값입니다.</p>';

      calcResult.innerHTML = html;
      calcResult.setAttribute('aria-live', 'polite');
    };

    calcForm.addEventListener('submit', runCalc);

    /* 차종을 고르면 3번 칸 이름을 그 차에 맞게 바꿉니다 (전기차=감속기 오일) */
    var oilLabel = document.getElementById('calc-oil-label');
    if (oilLabel) {
      var OIL_LABEL_DEFAULT = oilLabel.textContent;
      carSelect.addEventListener('change', function () {
        var picked = CARS[carSelect.value];
        if (!picked) { oilLabel.textContent = OIL_LABEL_DEFAULT; return; }
        oilLabel.textContent = picked.oilName === '엔진오일'
          ? OIL_LABEL_DEFAULT
          : '3. ' + picked.oilName + ' 점검하고 몇 km 탔나요?';
      });
    }

    /* 숫자만 남기기 (쉼표·km 입력 허용) */
    [totalInput, oilInput].forEach(function (input) {
      if (!input) { return; }
      input.addEventListener('blur', function () {
        var n = toNumber(input.value);
        if (!isNaN(n)) { input.value = String(n); }
      });
    });
  }

})();


/* 홈 상단 배너: 5초마다 자동으로 넘어가고, 마우스를 올리거나 누르면 멈춤 */
(function(){
  var box=document.querySelector('.bn-box'); if(!box) return;
  var slides=[].slice.call(box.querySelectorAll('.bn-slide')), dots=[].slice.call(box.querySelectorAll('.bn-dot'));
  var i=0, timer=null, still=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function show(n){ i=(n+slides.length)%slides.length;
    slides.forEach(function(s,k){ s.classList.toggle('is-on',k===i); s.setAttribute('aria-hidden',k===i?'false':'true'); });
    dots.forEach(function(d,k){ d.classList.toggle('is-on',k===i); }); }
  function play(){ stop(); if(!still) timer=setInterval(function(){show(i+1);},5000); }
  function stop(){ if(timer){clearInterval(timer);timer=null;} }
  box.querySelector('.bn-prev').addEventListener('click',function(){show(i-1);play();});
  box.querySelector('.bn-next').addEventListener('click',function(){show(i+1);play();});
  dots.forEach(function(d,k){ d.addEventListener('click',function(){show(k);play();}); });
  box.addEventListener('mouseenter',stop); box.addEventListener('mouseleave',play);
  box.addEventListener('focusin',stop); box.addEventListener('focusout',play);
  var sx=null; box.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;stop();},{passive:true});
  box.addEventListener('touchend',function(e){ if(sx!==null){var dx=e.changedTouches[0].clientX-sx; if(Math.abs(dx)>40) show(i+(dx<0?1:-1));} sx=null; play(); });
  show(0); play();
})();
