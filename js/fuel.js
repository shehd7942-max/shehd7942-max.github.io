/* 카스펙북 — 주유소 최저가 (한국석유공사 오피넷, Worker 중계) */
(function () {
  'use strict';
  var API = 'https://carspecbook-contact.dncjf7942.workers.dev/fuel';
  var $ = function (id) { return document.getElementById(id); };
  var selProd = $('fu-prod'), selSido = $('fu-sido'), selSgg = $('fu-sgg');
  var avgBox = $('fu-avg'), info = $('fu-info'), list = $('fu-list');
  var PROD = { B027: '휘발유', D047: '경유', B034: '고급휘발유', K015: 'LPG(자동차용 부탄)' };
  var BRAND = { SKE: 'SK에너지', GSC: 'GS칼텍스', HDO: '현대오일뱅크', SOL: 'S-OIL', RTE: '자영 알뜰', RTO: '자영 알뜰', RTX: '고속도로 알뜰', NHO: '농협 알뜰', ETC: '자가상표', E1G: 'E1', SKG: 'SK가스' };
  var sidoAvg = {};

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function won(n) { return Math.round(Number(n)).toLocaleString('ko-KR') + '원'; }
  function get(q) {
    return fetch(API + '?' + q).then(function (r) { return r.json(); }).then(function (j) {
      if (!j.ok) throw new Error(j.error || 'error');
      return (j.data && j.data.RESULT && j.data.RESULT.OIL) || [];
    });
  }

  // 1) 전국 평균가
  get('ep=avgAllPrice').then(function (rows) {
    var order = ['B027', 'D047', 'K015', 'B034'];
    var by = {}; rows.forEach(function (r) { by[r.PRODCD] = r; });
    var day = rows[0] && rows[0].TRADE_DT ? rows[0].TRADE_DT.replace(/(\d{4})(\d{2})(\d{2})/, '$1.$2.$3') : '';
    avgBox.innerHTML = '<p class="fu-avg-title">오늘 전국 평균 가격 <small>' + esc(day) + ' 기준</small></p><div class="fu-avg-grid">' +
      order.filter(function (c) { return by[c]; }).map(function (c) {
        var r = by[c], d = Number(r.DIFF);
        var dt = d > 0 ? '<span class="fu-up">▲ ' + d.toFixed(2) + '</span>' : d < 0 ? '<span class="fu-down">▼ ' + Math.abs(d).toFixed(2) + '</span>' : '<span>변동 없음</span>';
        return '<div class="fu-avg-item"><span class="fu-avg-name">' + esc(PROD[c] || r.PRODNM) + '</span><strong>' + won(r.PRICE) + '</strong><small>어제보다 ' + dt + '</small></div>';
      }).join('') + '</div>';
  }).catch(function () { avgBox.innerHTML = '<p>평균 가격을 불러오지 못했어요.</p>'; });

  // 2) 시·도 목록 (선택한 유종의 시도 평균가와 함께)
  function loadSido() {
    var keep = selSido.value;
    return get('ep=avgSidoPrice&prodcd=' + selProd.value).then(function (rows) {
      sidoAvg = {};
      var opts = rows.filter(function (r) { return r.SIDOCD !== '00'; }).map(function (r) {
        sidoAvg[r.SIDOCD] = r.PRICE;
        return '<option value="' + r.SIDOCD + '">' + esc(r.SIDONM) + ' (평균 ' + won(r.PRICE) + ')</option>';
      });
      selSido.innerHTML = opts.join('');
      if (keep && sidoAvg[keep] != null) selSido.value = keep;
    });
  }
  function loadSgg() {
    var keep = selSgg.value;
    return get('ep=areaCode&area=' + selSido.value).then(function (rows) {
      selSgg.innerHTML = '<option value="">시·도 전체</option>' + rows.map(function (r) { return '<option value="' + r.AREA_CD + '">' + esc(r.AREA_NM) + '</option>'; }).join('');
      if (keep && keep.slice(0, 2) === selSido.value) selSgg.value = keep;
    });
  }

  // 3) 최저가 주유소
  function loadList() {
    var area = selSgg.value || selSido.value;
    info.textContent = '가격을 불러오는 중입니다…'; list.innerHTML = '';
    return get('ep=lowTop10&prodcd=' + selProd.value + '&area=' + area + '&cnt=20').then(function (rows) {
      var avg = sidoAvg[selSido.value];
      var place = selSgg.value ? selSgg.options[selSgg.selectedIndex].text : selSido.options[selSido.selectedIndex].text.replace(/\s*\(.*$/, '');
      if (!rows.length) { info.textContent = '이 지역에는 ' + PROD[selProd.value] + ' 가격 정보가 없어요.'; return; }
      info.innerHTML = esc(place) + ' ' + esc(PROD[selProd.value]) + ' 최저가 ' + rows.length + '곳' + (avg ? ' · 시·도 평균 ' + won(avg) : '');
      list.innerHTML = rows.map(function (r, i) {
        var save = avg ? Math.round((avg - r.PRICE) * 50) : 0;
        var q = encodeURIComponent(r.OS_NM + ' ' + (r.NEW_ADR || r.VAN_ADR));
        return '<li class="pl-card fu-card"><div class="pl-top"><strong class="pl-name"><span class="fu-rank">' + (i + 1) + '</span>' + esc(r.OS_NM) + '</strong><strong class="fu-price">' + won(r.PRICE) + '</strong></div>' +
          '<p class="pl-tags"><span>' + esc(BRAND[r.POLL_DIV_CD] || r.POLL_DIV_CD || '주유소') + '</span>' + (save > 0 ? '<span class="fu-save">50L 넣으면 평균보다 약 ' + save.toLocaleString('ko-KR') + '원 아껴요</span>' : '') + '</p>' +
          '<p class="pl-addr">' + esc(r.NEW_ADR || r.VAN_ADR) + '</p>' +
          '<p class="pl-actions"><a class="btn btn-line pl-btn" href="https://map.kakao.com/link/search/' + q + '" target="_blank" rel="noopener">지도 보기</a><a class="btn btn-line pl-btn" href="https://map.naver.com/p/search/' + q + '" target="_blank" rel="noopener">네이버 지도</a></p></li>';
      }).join('');
    }).catch(function () { info.textContent = '가격을 불러오지 못했어요. 잠시 뒤 다시 시도해 주세요.'; });
  }

  selProd.addEventListener('change', function () { loadSido().then(loadList); });
  selSido.addEventListener('change', function () { selSgg.value = ''; loadSgg().then(loadList); });
  selSgg.addEventListener('change', loadList);

  loadSido().then(loadSgg).then(loadList).catch(function () { info.textContent = '가격을 불러오지 못했어요. 잠시 뒤 새로고침해 주세요.'; });
})();
