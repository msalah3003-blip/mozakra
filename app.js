/* مذاكرة · محرك الاختبارات */
(function () {
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }
  function shuffle(arr) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function store(key, val) {
    try {
      if (val === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, val);
    } catch (e) { return null; }
  }

  window.Quiz = function (opts) {
    var box = document.getElementById('quiz');
    if (!box) return;
    var id = 'mozakra:' + opts.id;
    var questions = opts.questions;
    var order = shuffle(questions.map(function (_, i) { return i; }));

    function render() {
      box.innerHTML = '';
      var prev = store(id);
      if (prev) {
        box.appendChild(el('p', 'meta', 'نتيجتك آخر مرة في المتصفح ده: ' + prev + ' من ' + questions.length + '. النتيجة محفوظة عندك بس، مش عندنا.'));
      }
      order.forEach(function (qi, pos) {
        var q = questions[qi];
        var card = el('div', 'q');
        card.setAttribute('data-qi', qi);
        card.appendChild(el('h3', null, (pos + 1) + '. ' + q.q));
        var opts = el('div', 'opts');
        q.opts.forEach(function (o, oi) {
          var lab = el('label');
          lab.innerHTML = '<input type="radio" name="q' + qi + '" value="' + oi + '"><span>' + o + '</span>';
          opts.appendChild(lab);
        });
        card.appendChild(opts);
        card.appendChild(el('div', 'why', '<strong>ليه:</strong> ' + q.why));
        box.appendChild(card);
      });
      var bar = el('div', 'actions');
      var btn = el('button', null, 'صحّح إجاباتي');
      btn.type = 'button';
      bar.appendChild(btn);
      box.appendChild(bar);
      var scoreBox = el('div', 'score');
      scoreBox.id = 'scoreBox';
      scoreBox.style.display = 'none';
      box.appendChild(scoreBox);

      btn.addEventListener('click', function () {
        var score = 0, unanswered = 0;
        order.forEach(function (qi) {
          var q = questions[qi];
          var card = box.querySelector('.q[data-qi="' + qi + '"]');
          var picked = card.querySelector('input:checked');
          if (!picked) { unanswered++; card.querySelector('.why').classList.add('show'); return; }
          var val = parseInt(picked.value, 10);
          picked.parentElement.classList.add('sel');
          if (val === q.a) { card.classList.add('right'); score++; }
          else {
            card.classList.add('wrong');
            var rightLab = card.querySelectorAll('label')[q.a];
            if (rightLab) { rightLab.classList.add('sel'); rightLab.style.borderColor = '#86c99b'; rightLab.style.background = '#eef9f1'; }
          }
          card.querySelector('.why').classList.add('show');
        });
        scoreBox.style.display = 'block';
        scoreBox.innerHTML = 'نتيجتك: <b>' + score + ' من ' + questions.length + '</b>' +
          (unanswered ? ' · ' + (unanswered === 1 ? 'سؤال واحد من غير إجابة، واتحسب غلط.' : unanswered === 2 ? 'سؤالين من غير إجابة، واتحسبوا غلط.' : unanswered + ' أسئلة من غير إجابة، واتحسبوا غلط.') : '') +
          '<br><span style="font-size:15px">الأسئلة اللي بالأحمر، اقرأ تحتها ليه الإجابة الصح كده، وبعدين اضغط «أعد المحاولة».</span>';
        store(id, score);
        btn.textContent = 'أعد المحاولة';
        btn.onclick = function () {
          order = shuffle(questions.map(function (_, i) { return i; }));
          render();
          window.scrollTo({ top: box.offsetTop - 20, behavior: 'smooth' });
        };
      });
    }
    render();
  };
})();
