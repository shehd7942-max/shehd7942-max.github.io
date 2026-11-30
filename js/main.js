/* =========================================================
   내차 소모품 안내소 — 공통 스크립트
   1) 글씨 크기 조절  2) 차종 검색  3) 주행거리로 교체 시기 확인
   4) 쿠팡 버튼(시제품 안내)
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

  /* ---------- 2. 차종 검색 ---------- */
  var searchInput = document.getElementById('car-search');
  var carGrid = document.getElementById('car-grid');
  var searchEmpty = document.getElementById('search-empty');

  if (searchInput && carGrid) {
    var cards = Array.prototype.slice.call(carGrid.querySelectorAll('[data-search]'));

    var filter = function () {
      var q = searchInput.value.trim().toLowerCase().replace(/\s+/g, '');
      var shown = 0;
      cards.forEach(function (card) {
        var hay = (card.dataset.search || '').toLowerCase().replace(/\s+/g, '');
        var hit = q === '' || hay.indexOf(q) !== -1;
        card.hidden = !hit;
        if (hit) { shown += 1; }
      });
      if (searchEmpty) { searchEmpty.hidden = shown !== 0; }
    };

    searchInput.addEventListener('input', filter);
    var form = document.getElementById('car-search-form');
    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var first = cards.filter(function (c) { return !c.hidden; })[0];
        var q = searchInput.value.trim();
        if (q !== '' && first) {
          var link = first.querySelector('a.btn');
          if (link) { link.focus(); first.scrollIntoView({ block: 'center' }); }
        }
      });
    }
  }

  /* ---------- 3. 주행거리로 교체 시기 확인 ---------- */
  var CARS = {
    'avante-cn7': {
      name: '아반떼 CN7',
      oilKm: 15000,
      oilExtra: '짧은 거리만 타거나 막히는 길이 많으면 7,500km(6개월)마다 갈아 주세요.',
      items: [
        { name: '엔진 공기필터(에어클리너)', km: 40000, note: '40,000km마다 교체하고, 10,000km마다 눈으로 점검' },
        { name: '브레이크액', km: 40000, note: '2년 또는 40,000km 중 먼저 오는 쪽' },
        { name: '점화플러그', km: 160000, note: '가솔린 1.6은 160,000km마다 (LPG는 60,000km)' }
      ]
    },
    'sorento-mq4': {
      name: '쏘렌토 MQ4',
      oilKm: 15000,
      oilExtra: '디젤은 10,000km 안팎에서 갈아 주는 차주가 많습니다. DPF(매연 거르는 장치)에 좋습니다.',
      items: [
        { name: '엔진 공기필터(에어클리너)', km: 30000, note: '30,000km 안팎에서 교체하는 경우가 많습니다. 먼지 많은 길을 타면 더 일찍' },
        { name: '브레이크액', km: 40000, note: '2년 또는 40,000km 중 먼저 오는 쪽' }
      ]
    },
    'grandeur-gn7': {
      name: '그랜저 GN7',
      oilKm: 15000,
      oilExtra: '2.5 가솔린은 오일이 줄어드는 사례가 있어 5,000km마다 오일 게이지를 한 번씩 확인하세요.',
      items: [
        { name: '엔진 공기필터(에어클리너)', km: 40000, note: '40,000km 안팎에서 교체, 그 사이에 점검' },
        { name: '브레이크액', km: 40000, note: '2년 또는 40,000km 중 먼저 오는 쪽' }
      ]
    },
    'spark-m300': {
      name: '더 넥스트 스파크',
      oilKm: 7500,
      oilExtra: '이 차는 오일이 줄어드는 사례가 많아 5,000~7,500km마다 갈아 주는 차주가 많습니다. 3,000km마다 게이지를 꼭 확인하세요.',
      items: [
        { name: '엔진 공기필터(에어클리너)', km: 30000, note: '30,000km 안팎에서 교체, 먼지 많은 길은 더 일찍' },
        { name: '브레이크액', km: 40000, note: '2년 또는 40,000km 중 먼저 오는 쪽' }
      ]
    }
  };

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
      if (remain <= 0) {
        return { cls: 'badge-now', text: '지금 교체' };
      }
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

      /* 엔진오일 */
      if (!isNaN(oilSince) && oilSince >= 0) {
        var oilRemain = car.oilKm - oilSince;
        var oilText;
        if (oilRemain > 0) {
          oilText = '오일 교환하고 ' + comma(oilSince) + 'km 탔습니다. 약 <strong>' + comma(oilRemain) +
            'km</strong> 뒤가 교체 시기입니다. (' + comma(car.oilKm) + 'km 기준) ' + car.oilExtra;
        } else {
          oilText = '오일 교환하고 ' + comma(oilSince) + 'km 탔습니다. 기준(' + comma(car.oilKm) +
            'km)을 <strong>' + comma(Math.abs(oilRemain)) + 'km</strong> 넘었습니다. ' + car.oilExtra;
        }
        html += card('엔진오일', oilText, oilRemain, car.oilKm);
      } else {
        html += card('엔진오일',
          '오일을 마지막으로 갈고 나서 몇 km 탔는지 위에 넣으면 정확히 알려 드립니다. 기준은 ' +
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

    /* 숫자만 남기기 (쉼표·km 입력 허용) */
    [totalInput, oilInput].forEach(function (input) {
      if (!input) { return; }
      input.addEventListener('blur', function () {
        var n = toNumber(input.value);
        if (!isNaN(n)) { input.value = String(n); }
      });
    });
  }

  /* ---------- 4. 쿠팡 버튼 (시제품 안내) ---------- */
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
