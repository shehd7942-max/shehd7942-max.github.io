/* 엔진 선택 버튼: 고른 엔진의 제원으로 표 숫자를 바꿉니다. (JS가 꺼져 있으면 첫 엔진 값이 그대로 보입니다) */
(function(){
  var box=document.querySelector('.eng-pick'); if(!box) return;
  var el=document.getElementById('eng-data'); if(!el) return;
  var data; try{ data=JSON.parse(el.textContent); }catch(e){ return; }
  var btns=box.querySelectorAll('button');
  function show(i){
    var d=data[i]; if(!d) return;
    for(var k in d){
      var cells=document.querySelectorAll('[data-k="'+k+'"]');
      for(var c=0;c<cells.length;c++) cells[c].textContent=d[k];
    }
    for(var b=0;b<btns.length;b++) btns[b].setAttribute('aria-pressed', b===i?'true':'false');
    var note=document.getElementById('eng-note'); if(note) note.textContent=d.note||'';
  }
  for(var b=0;b<btns.length;b++){ (function(i){ btns[i].addEventListener('click',function(){show(i);}); })(b); }
})();
