(function () {
  var nav = document.querySelector('.nav');
  var toggle = document.querySelector('.nav-toggle');
  var blob = document.querySelector('.nav-blob');
  var bar = document.querySelector('.progress');
  var links = [].slice.call(document.querySelectorAll('.nav-links a'));
  var active = null;

  function moveBlob(el) {
    if (!el || !blob) return;
    blob.style.opacity = 1;
    blob.style.width = el.offsetWidth + 'px';
    blob.style.transform = 'translateX(' + el.offsetLeft + 'px)';
  }

  function setActive(el) {
    links.forEach(function (l) { l.classList.remove('active'); });
    active = el;
    if (el) { el.classList.add('active'); moveBlob(el); }
    else if (blob) { blob.style.opacity = 0; }
  }

  links.forEach(function (l) {
    l.addEventListener('mouseenter', function () { moveBlob(l); });
    l.addEventListener('mouseleave', function () {
      if (active) moveBlob(active); else if (blob) blob.style.opacity = 0;
    });
    l.addEventListener('click', function () { nav.classList.remove('open'); });
  });

  if (toggle) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
  }

  // highlight the nav link for the section on screen
  var sections = [].slice.call(document.querySelectorAll('main section[id]'));
  if ('IntersectionObserver' in window && sections.length) {
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var match = links.filter(function (a) {
          return a.getAttribute('href').split('#')[1] === e.target.id;
        })[0];
        setActive(match || null);
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    sections.forEach(function (s) { so.observe(s); });
  }

  // scroll progress bar
  function onScroll() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    if (bar && max > 0) bar.style.transform = 'scaleX(' + (h.scrollTop / max) + ')';
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { moveBlob(active); });
  onScroll();

  // reveal on scroll
  var items = [].slice.call(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (entries, o) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('show'); o.unobserve(e.target); }
      });
    }, { threshold: 0.15 });
    items.forEach(function (i) { ro.observe(i); });
  } else {
    items.forEach(function (i) { i.classList.add('show'); });
  }
})();
