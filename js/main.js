/* =========================================================
   내차 소모품 안내소 — 공통 스크립트 (3차 개편)
   1) 글씨 크기 조절  2) 차종+연식 선택기  3) 차종 검색
   4) 주행거리로 교체 시기 확인  5) 쿠팡 버튼(시제품 안내)
   ========================================================= */
(function () {
  'use strict';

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

  /* ---------- 2. 차종 + 연식 선택기 ---------- */
  var pickerForm = document.getElementById('car-picker');
  var PICK_DATA = readData('pick-data', 'CAR_PICKER_DATA');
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
      o.textContent = m.maker + ' (' + m.models.length + '종)';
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
      if (genSel.value) {
        window.location.href = 'cars/' + genSel.value + '.html';
        return;
      }
      if (!makerSel.value) { say('먼저 제조사를 골라 주세요.'); makerSel.focus(); return; }
      if (!modelSel.value) { say('차량명을 골라 주세요.'); modelSel.focus(); return; }
      say('연식을 골라 주세요.');
      genSel.focus();
    });
  }

  /* ---------- 3. 차종 검색 ---------- */
  var searchInput = document.getElementById('car-search');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.car-card[data-search]'));
  var searchEmpty = document.getElementById('search-empty');

  function filterCards() {
    var q = searchInput ? searchInput.value.trim().toLowerCase().replace(/\s+/g, '') : '';
    var shown = 0;
    cards.forEach(function (card) {
      var hay = (card.dataset.search || '').toLowerCase().replace(/\s+/g, '');
      var hit = q === '' || hay.indexOf(q) !== -1;
      card.hidden = !hit;
      if (hit) { shown += 1; }
    });
    document.querySelectorAll('.maker-head').forEach(function (h) {
      var block = h.parentElement;
      var grid = block ? block.querySelector('.card-grid') : h.nextElementSibling;
      var any = grid && grid.querySelector('.car-card:not([hidden])');
      h.hidden = !any;
      if (grid) { grid.hidden = !any; }
      var nav = block ? block.querySelector('.model-nav') : null;
      if (nav) { nav.hidden = q !== ''; }
    });
    if (searchEmpty) { searchEmpty.hidden = shown !== 0; }
  }

  if (searchInput && cards.length) {
    searchInput.addEventListener('input', filterCards);
    var form = document.getElementById('car-search-form');
    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        filterCards();
        var first = cards.filter(function (c) { return !c.hidden; })[0];
        if (first) {
          first.scrollIntoView({ block: 'center' });
          var link = first.querySelector('a.btn');
          if (link) { link.focus({ preventScroll: true }); }
        }
      });
    }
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
      if (!isNaN(oilSince) && oilSince >= 0) {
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
      html += '<div class="result-card" style="border-left-color:#8c5a2b">' +
        '<span class="r-name">에어컨 필터</span>' +
        '<span class="badge badge-soon">달력 기준</span>' +
        '<p class="r-msg">주행거리보다 <strong>1년에 한 번</strong>이 기준입니다. 장마 전인 5~6월에 갈면 여름철 냄새와 김서림이 줄어듭니다.</p>' +
        '</div>';

      html += '<div class="result-card" style="border-left-color:#8c5a2b">' +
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

  /* ---------- 5. 쿠팡 버튼 (시제품 안내) ---------- */
  document.querySelectorAll('[data-coupang]').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      var box = btn.closest('.buy-block');
      var product = btn.getAttribute('data-coupang');
      var status = box ? box.querySelector('.buy-status') : null;
      if (!status && box) {
        status = document.createElement('p');
        status.className = 'buy-status buy-note';
        status.setAttribute('aria-live', 'polite');
        box.appendChild(status);
      }
      if (status) {
        status.innerHTML = '<strong>시제품이라 아직 이동하지 않습니다.</strong> 쿠팡파트너스 승인 뒤 이 버튼에 링크가 연결됩니다. (검색어: ' + product + ')';
      }
    });
  });
})();
