(function () {
  var q = document.getElementById('wl-q'), n = document.getElementById('wl-n'), color = '';
  var items = [].slice.call(document.querySelectorAll('.wl')), btns = [].slice.call(document.querySelectorAll('.wl-f button'));
  function run() {
    var s = q.value.replace(/\s+/g, ''), c = 0;
    items.forEach(function (d) {
      var ok = (!color || d.dataset.c === color) && (!s || (d.dataset.q + d.textContent).replace(/\s+/g, '').indexOf(s) >= 0);
      d.hidden = !ok; if (ok) c++;
    });
    n.textContent = c ? '경고등 ' + c + '개 · 누르면 할 일이 나옵니다.' : '맞는 경고등이 없어요. 다른 말로 적거나 색으로 골라 보세요.';
  }
  q.addEventListener('input', run);
  btns.forEach(function (b) { b.addEventListener('click', function () { color = b.dataset.f; btns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); run(); }); });
})();
