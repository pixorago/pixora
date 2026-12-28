/* Packages: service tabs, and the package builder on /pricing. Prices come from #px-data in the page. */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const isAr = () => document.documentElement.lang.startsWith('ar');

const tabs = $$('.px-tabs [role=tab]');
const idOf = (t) => t.getAttribute('aria-controls');
function show(id, focus) {
  tabs.forEach((t) => {
    const on = idOf(t) === id;
    t.setAttribute('aria-selected', on);
    t.tabIndex = on ? 0 : -1;
    if (on && focus) t.focus();
    document.getElementById(idOf(t)).hidden = !on;
  });
}
if (tabs.length) {
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => {
      show(idOf(t));
      history.replaceState(null, '', `#${idOf(t)}`);
      const edge = $('.px-tabs').getBoundingClientRect().bottom;
      const top = $('.px-panel:not([hidden])').getBoundingClientRect().top;
      if (top < edge - 1) window.scrollBy(0, top - edge);
    });
    t.addEventListener('keydown', (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      e.preventDefault();
      const n = tabs.length;
      show(idOf(tabs[(i + (isAr() ? -step : step) + n) % n]), true);
    });
  });
  const fromHash = () => {
    const id = location.hash.slice(1);
    if (tabs.some((t) => idOf(t) === id)) { show(id); return; }
    const card = id && document.getElementById(id);
    const panel = card && card.closest('.px-panel');
    if (panel) { show(panel.id); card.scrollIntoView(); }
  };
  fromHash();
  window.addEventListener('hashchange', fromHash);
}

const form = $('.px-build form');
if (form) {
  const D = JSON.parse($('#px-data').textContent);
  const n = (x) => x.toLocaleString('en-US');
  const both = ([ar, en]) => `<span data-lang-copy="en">${en}</span><span data-lang-copy="ar" lang="ar">${ar}</span>`;
  const pick = (id) => Number($(`[name="b-${id}"]:checked`, form).value);
  let lines = [];
  let once = 0;
  let month = 0;
  const message = (ar) => {
    const k = ar ? 0 : 1;
    const cur = ar ? 'ريال' : 'SAR';
    return [ar ? 'مرحبًا بيكسورا، هذه باقتي:' : 'Hi Pixora, this is my package:',
      ...lines.map(([t, v]) => `- ${t[k]}: ${n(v)} ${cur}`),
      once ? `${ar ? 'مرة واحدة' : 'One-time'}: ${n(once)} ${cur}` : '',
      month ? `${ar ? 'كل شهر' : 'Monthly'}: ${n(month)} ${cur}` : ''].filter(Boolean).join('\n');
  };
  const links = () => $$('[data-px-send]').forEach((a) => {
    if (lines.length) {
      a.href = `${D.wa}?text=${encodeURIComponent(message(isAr()))}`;
      a.removeAttribute('aria-disabled');
    } else {
      a.removeAttribute('href');
      a.setAttribute('aria-disabled', 'true');
    }
  });
  const render = () => {
    lines = []; once = 0; month = 0;
    D.services.forEach((s) => {
      const p = pick(s.id);
      const put = (t, v) => { lines.push([t, v]); if (s.monthly) month += v; else once += v; };
      if (p >= 0) put([0, 1].map((k) => `${s.name[k]} (${s.tiers[p].name[k]})`), s.tiers[p].price);
      $$(`[data-s="${s.id}"]`, form).forEach((row) => {
        const x = D.extras[row.dataset.x];
        const rule = p >= 0 && x.rules[p];
        const out = $('output', row);
        row.hidden = !rule;
        if (!rule) { out.value = 0; return; }
        const [unit, max] = rule;
        out.value = Math.min(Number(out.value), max);
        row.dataset.max = max;
        $$('[data-unit]', row).forEach((u) => { u.textContent = n(unit); });
        const q = Number(out.value);
        if (q) put(x.label.map((l) => (max > 1 ? `${l} × ${q}` : l)), unit * q);
      });
    });
    const b = D.bundles.find((x) => Object.entries(x.pick).every(([k, v]) => pick(k) === v));
    if (b) {
      once -= b.full - b.price;
      lines.push([[`توفير باقة ${b.name[0]}`, `${b.name[1]} bundle saving`], b.price - b.full]);
    }
    $('.px-sum ul').innerHTML = lines.length
      ? lines.map(([t, v]) => `<li${v < 0 ? ' class="is-save"' : ''}><span>${both(t)}</span><bdi class="px-num" dir="ltr">${n(v)}</bdi></li>`).join('')
      : `<li>${both(['لم تختر شيئًا بعد.', 'Nothing chosen yet.'])}</li>`;
    $$('[data-px-once]').forEach((e) => { e.textContent = n(once); });
    $$('[data-px-month]').forEach((e) => { e.textContent = n(month); });
    links();
  };
  form.addEventListener('submit', (e) => e.preventDefault());
  form.addEventListener('change', render);
  form.addEventListener('click', (e) => {
    const b = e.target.closest('[data-d]');
    if (!b) return;
    const row = b.closest('.px-extra');
    const out = $('output', row);
    out.value = Math.max(0, Math.min(Number(row.dataset.max), Number(out.value) + Number(b.dataset.d)));
    render();
  });
  new MutationObserver(links).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  render();
}
