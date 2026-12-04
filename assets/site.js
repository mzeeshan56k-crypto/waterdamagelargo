/* Water Damage Restoration Largo — site behaviour */
(function () {
  var d = document;

  /* sticky header shadow */
  var hdr = d.querySelector('.site-header');
  if (hdr) {
    var onScroll = function () { hdr.classList.toggle('scrolled', window.scrollY > 10); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* desktop mega menus */
  var triggers = [].slice.call(d.querySelectorAll('[data-mega]'));
  function closeAll(except) {
    triggers.forEach(function (t) {
      if (t === except) return;
      t.setAttribute('aria-expanded', 'false');
      var p = d.getElementById(t.getAttribute('data-mega'));
      if (p) p.classList.remove('open');
    });
  }
  triggers.forEach(function (t) {
    var panel = d.getElementById(t.getAttribute('data-mega'));
    if (!panel) return;
    var li = t.parentNode;
    var open = function (v) {
      t.setAttribute('aria-expanded', v ? 'true' : 'false');
      panel.classList.toggle('open', v);
      if (v) closeAll(t);
    };
    t.addEventListener('click', function (e) {
      e.preventDefault();
      open(t.getAttribute('aria-expanded') !== 'true');
    });
    li.addEventListener('mouseenter', function () { open(true); });
    li.addEventListener('mouseleave', function () { open(false); });
    panel.addEventListener('focusout', function (e) {
      if (!li.contains(e.relatedTarget)) open(false);
    });
  });
  d.addEventListener('click', function (e) {
    if (!e.target.closest('.nav')) closeAll(null);
  });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeAll(null); drawer(false); } });

  /* mobile drawer */
  var dr = d.querySelector('.drawer'), scrim = d.querySelector('.scrim'), burger = d.querySelector('.burger');
  function drawer(v) {
    if (!dr) return;
    dr.classList.toggle('open', v);
    if (scrim) scrim.classList.toggle('open', v);
    if (burger) burger.setAttribute('aria-expanded', v ? 'true' : 'false');
    d.documentElement.style.overflow = v ? 'hidden' : '';
  }
  if (burger) burger.addEventListener('click', function () { drawer(!dr.classList.contains('open')); });
  if (scrim) scrim.addEventListener('click', function () { drawer(false); });
  var dc = d.querySelector('.drawer-close');
  if (dc) dc.addEventListener('click', function () { drawer(false); });

  /* drawer collapsible submenus */
  [].slice.call(d.querySelectorAll('.acc-btn')).forEach(function (b) {
    b.addEventListener('click', function () {
      var sub = b.nextElementSibling, on = sub.classList.toggle('open');
      b.setAttribute('aria-expanded', on ? 'true' : 'false');
    });
  });

  /* scroll reveal */
  var items = [].slice.call(d.querySelectorAll('.rv'));
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    items.forEach(function (el) { io.observe(el); });
  }

  /* FAQ accordion: one open at a time within a group */
  [].slice.call(d.querySelectorAll('.faq')).forEach(function (group) {
    var all = [].slice.call(group.querySelectorAll('details'));
    all.forEach(function (det) {
      det.addEventListener('toggle', function () {
        if (det.open) all.forEach(function (o) { if (o !== det) o.open = false; });
      });
    });
  });

  /* current year */
  [].slice.call(d.querySelectorAll('[data-year]')).forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });
})();

/* Quote modal: any [data-quote] element opens the request form */
(function(){
  var SRC="https://leads.leadsmartinc.com/?api_key=eccf565586cda416df8b89f66df641fee9a1bcb8&affiliate_source=2janisnamore1&funnel=4&category=206&step=1&buttons=btn-success";
  var m=null,last=null;
  function build(){
    m=document.createElement('div');
    m.className='qmodal';
    m.setAttribute('role','dialog');
    m.setAttribute('aria-modal','true');
    m.setAttribute('aria-label','Request a quote');
    m.innerHTML='<div class="qmodal-bg" data-qclose></div>'+
      '<div class="qmodal-box"><div class="qmodal-head">'+
      '<div><h3>Request a Free Quote</h3><p>Or call (833) 289-9993 for an active leak.</p></div>'+
      '<button type="button" class="qmodal-x" aria-label="Close" data-qclose>&times;</button>'+
      '</div><div class="qmodal-body"></div></div>';
    document.body.appendChild(m);
    m.addEventListener('click',function(e){
      if(e.target&&e.target.hasAttribute&&e.target.hasAttribute('data-qclose')) close();
    });
  }
  function open(){
    if(!m) build();
    var body=m.querySelector('.qmodal-body');
    if(!body.querySelector('iframe')){
      var f=document.createElement('iframe');
      f.src=SRC;
      f.title='Water damage quote request form';
      f.setAttribute('referrerpolicy','no-referrer-when-downgrade');
      body.appendChild(f);
    }
    last=document.activeElement;
    m.classList.add('open');
    document.body.classList.add('qlock');
    var x=m.querySelector('.qmodal-x'); if(x) x.focus();
  }
  function close(){
    if(!m) return;
    m.classList.remove('open');
    document.body.classList.remove('qlock');
    if(last&&last.focus) last.focus();
  }
  document.addEventListener('click',function(e){
    var t=e.target&&e.target.closest?e.target.closest('[data-quote]'):null;
    if(t){ e.preventDefault(); open(); }
  });
  document.addEventListener('keydown',function(e){
    if((e.key==='Escape'||e.keyCode===27)&&m&&m.classList.contains('open')) close();
  });
})();
