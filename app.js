/* مذاكرة · محرك الاختبارات — bilingual: Arabic by default, English when <html lang> is not ar */
(function () {
  var AR = {
    prev: function (p, n) { return 'نتيجتك آخر مرة في المتصفح ده: ' + p + ' من ' + n + '. النتيجة محفوظة عندك بس، مش عندنا.'; },
    why: 'ليه:',
    check: 'صحّح إجاباتي',
    score: function (s, n) { return 'نتيجتك: <b>' + s + ' من ' + n + '</b>'; },
    unanswered: function (k) { return ' · ' + (k === 1 ? 'سؤال واحد من غير إجابة، واتحسب غلط.' : k === 2 ? 'سؤالين من غير إجابة، واتحسبوا غلط.' : k + ' أسئلة من غير إجابة، واتحسبوا غلط.'); },
    hint: 'الأسئلة اللي بالأحمر، اقرأ تحتها ليه الإجابة الصح كده، وبعدين اضغط «أعد المحاولة».',
    again: 'أعد المحاولة'
  };
  var EN = {
    prev: function (p, n) { return 'Your last score in this browser: ' + p + ' of ' + n + '. The score is saved on your device only, not with us.'; },
    why: 'Why:',
    check: 'Check my answers',
    score: function (s, n) { return 'Your score: <b>' + s + ' of ' + n + '</b>'; },
    unanswered: function (k) { return ' · ' + (k === 1 ? '1 question left unanswered, counted wrong.' : k + ' questions left unanswered, counted wrong.'); },
    hint: 'For the questions in red, read underneath why that is the right answer, then press "Try again".',
    again: 'Try again'
  };
  var L = ((document.documentElement.lang || 'ar').slice(0, 2) === 'ar') ? AR : EN;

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
        box.appendChild(el('p', 'meta', L.prev(prev, questions.length)));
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
        card.appendChild(el('div', 'why', '<strong>' + L.why + '</strong> ' + q.why));
        box.appendChild(card);
      });
      var bar = el('div', 'actions');
      var btn = el('button', null, L.check);
      btn.type = 'button';
      bar.appendChild(btn);
      box.appendChild(bar);
      var scoreBox = el('div', 'score');
      scoreBox.id = 'scoreBox';
      scoreBox.classList.add('hide');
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
            if (rightLab) { rightLab.classList.add('sel', 'correct'); }
          }
          card.querySelector('.why').classList.add('show');
        });
        scoreBox.classList.remove('hide');
        scoreBox.innerHTML = L.score(score, questions.length) +
          (unanswered ? L.unanswered(unanswered) : '') +
          '<br><span class="hint">' + L.hint + '</span>';
        store(id, score);
        btn.textContent = L.again;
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
