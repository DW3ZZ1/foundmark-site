// Animations légères : apparition au défilement et compteurs. Le site reste lisible sans JavaScript.
(function () {
  var bar = document.querySelector('.progress i');
  if (bar) {
    var upd = function () {
      var h = document.documentElement.scrollHeight - innerHeight;
      bar.style.transform = 'scaleX(' + (h > 0 ? scrollY / h : 0) + ')';
    };
    addEventListener('scroll', upd, { passive: true }); upd();
  }
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hero = document.querySelector('.hero'), demo = document.querySelector('.demo');
  if (hero && !reduce && matchMedia('(pointer:fine)').matches) {
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      hero.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      hero.style.setProperty('--my', (e.clientY - r.top) + 'px');
      if (demo) {
        var dx = (e.clientX / innerWidth - .5), dy = (e.clientY / innerHeight - .5);
        demo.style.transform = 'perspective(1000px) rotateY(' + (dx * 8) + 'deg) rotateX(' + (-dy * 6) + 'deg)';
      }
    });
  }
  var ba = document.getElementById('ba-apres'), bav = document.getElementById('ba-avant'), baBox = document.querySelector('.ba');
  if (ba && !reduce && baBox) {
    var auto = setInterval(function () { (ba.checked ? bav : ba).checked = true; }, 3500);
    baBox.addEventListener('click', function () { clearInterval(auto); }, { once: true });
  }
  var els = document.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    els.forEach(function (e) { e.classList.add('in-view'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      var el = en.target;
      el.classList.add('in-view');
      el.querySelectorAll('.count').forEach(function (c) {
        var to = +c.dataset.to, t0 = null;
        function step(t) {
          if (!t0) t0 = t;
          var p = Math.min((t - t0) / 1400, 1);
          c.textContent = Math.round(to * (1 - Math.pow(1 - p, 3)));
          if (p < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
      });
      io.unobserve(el);
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
  els.forEach(function (e) { io.observe(e); });
})();
