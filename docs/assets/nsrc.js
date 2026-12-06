/* 译名来源小标（共用）：圆点 + 桌面浮层 + 手机底部 sheet。
   数据来自构建期注入的 window.__NSRC__（byKey 键 zh:<id>:<field>），离线可用。 */
(function () {
  var SRC = { '官方': 'src-official', '赤鸮': 'src-owl', '社区': 'src-community', '拟定': 'src-draft' };
  var $ = function (s) { return document.querySelector(s); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function data() { var v = window.__NSRC__; return (v && v.byKey) ? v : { byKey: {} }; }
  var DRAFT = { source: '拟定', status: '默认（未登记）', note: '尚未登记来源，按拟定处理。', updatedAt: '' };
  function entry(tree, id, field) {
    var e = (data().byKey || {})[tree + ':' + id + ':' + field] || null;
    if (e) return e;
    /* 中文树未登记即默认拟定（灰点）；英文树不显示 */
    return /^zh/.test(tree || '') ? DRAFT : null;
  }
  function cls(e) { return SRC[e && e.source] || 'src-draft'; }
  function status(e) { return (e && e.stale) ? '值已改·待复核' : ((e && e.status) || '待核'); }
  function date(e) { return (e && e.updatedAt) ? String(e.updatedAt).slice(0, 10) : ''; }
  function rows(e) {
    return '<div class="nsrc-row"><span class="k">译名</span><span class="v">' + esc(e.value || '') + '</span></div>'
      + '<div class="nsrc-row"><span class="k">来源</span><span class="v"><span class="nsrc-src ' + cls(e) + '"><i class="sw"></i>' + esc(e.source || '拟定') + '</span></span></div>'
      + '<div class="nsrc-row"><span class="k">状态</span><span class="v">' + esc(status(e)) + '</span></div>'
      + '<div class="nsrc-row"><span class="k">字段</span><span class="v">' + esc(e.field || '') + '</span></div>'
      + (e.note ? '<div class="nsrc-row"><span class="k">依据</span><span class="v">' + esc(e.note) + '</span></div>' : '')
      + '<div class="nsrc-row"><span class="k">更新</span><span class="v">' + esc(date(e)) + '</span></div>';
  }
  function hide() {
    var t = $('#nsrcTip'); if (t) t.hidden = true;
    var s = $('#nsrcSheet'); if (s) s.hidden = true;
    var b = $('#nsrcBack'); if (b) b.hidden = true;
    if (window.__nsrcAnchor && document.body.contains(window.__nsrcAnchor)) {
      try { window.__nsrcAnchor.focus({ preventScroll: true }); } catch (e) {}
    }
    window.__nsrcAnchor = null;
  }
  function isHover() { return window.matchMedia && window.matchMedia('(hover:hover) and (pointer:fine)').matches; }
  function showTip(e, anchor) {
    var t = $('#nsrcTip');
    if (!t) { t = document.createElement('div'); t.id = 'nsrcTip'; t.hidden = true; t.setAttribute('role', 'dialog'); t.setAttribute('aria-modal', 'false'); t.setAttribute('aria-label', '译名来源'); document.body.appendChild(t); }
    t.innerHTML = '<div class="nsrc-hd"><b>译名来源</b><button type="button" id="nsrcTipClose">关闭</button></div>' + rows(e);
    t.hidden = false;
    var r = anchor.getBoundingClientRect(), bw = t.offsetWidth, bh = t.offsetHeight;
    var left = Math.min(Math.max(8, r.left - 8), innerWidth - bw - 8);
    var top = r.bottom + 8;
    if (top + bh > innerHeight - 8) top = Math.max(8, r.top - bh - 8);
    t.style.left = left + 'px'; t.style.top = top + 'px';
    var c = $('#nsrcTipClose'); if (c) c.onclick = hide;
  }
  function showSheet(e, anchor) {
    var back = $('#nsrcBack');
    if (!back) { back = document.createElement('div'); back.id = 'nsrcBack'; back.hidden = true; document.body.appendChild(back); back.onclick = hide; }
    var s = $('#nsrcSheet');
    if (!s) { s = document.createElement('div'); s.id = 'nsrcSheet'; s.hidden = true; s.setAttribute('role', 'dialog'); s.setAttribute('aria-modal', 'true'); s.setAttribute('aria-label', '译名来源'); document.body.appendChild(s); }
    s.innerHTML = '<div class="grab"></div><div class="nsrc-hd"><b>译名来源</b><button type="button" id="nsrcSheetClose">关闭</button></div>' + rows(e);
    back.hidden = false; s.hidden = false;
    var c = $('#nsrcSheetClose');
    if (c) { c.onclick = hide; try { c.focus({ preventScroll: true }); } catch (err) {} }
    var y0 = null;
    s.ontouchstart = function (ev) { y0 = ev.touches[0].clientY; };
    s.ontouchmove = function (ev) { if (y0 != null && ev.touches[0].clientY - y0 > 40) { y0 = null; hide(); } };
    s.ontouchend = function () { y0 = null; };
  }
  function open(e, anchor) {
  /* 未登记（拟定）条目没有 value，用所在元素文本兜底，浮层里才有译名可看 */
  if (!e.value && anchor && anchor.parentElement) {
    e = Object.assign({}, e, { value: (anchor.parentElement.textContent || '').replace(/\s+/g, ' ').trim() });
  }

    window.__nsrcAnchor = anchor;
    if (isHover()) showTip(e, anchor); else showSheet(e, anchor);
  }
  function dot(e) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'nsrc-dot ' + cls(e) + (e.stale ? ' is-stale' : '');
    b.setAttribute('aria-label', '译名来源：' + (e.source || '拟定') + '，' + status(e) + '（点击查看）');
    b.title = '译名来源：' + (e.source || '拟定') + ' · ' + status(e);
    b.onclick = function (ev) {
      ev.preventDefault(); ev.stopPropagation();
      var t = $('#nsrcTip');
      if (t && !t.hidden) hide(); else open(e, b);
    };
    if (isHover()) {
      b.addEventListener('mouseenter', function () {
        clearTimeout(b._t1);
        b._t1 = setTimeout(function () { var t = $('#nsrcTip'); if (!t || t.hidden) showTip(e, b); }, 300);
      });
      b.addEventListener('mouseleave', function () {
        clearTimeout(b._t1);
        b._t2 = setTimeout(function () { if (!b.matches(':focus')) hide(); }, 200);
      });
    }
    return b;
  }
  function decorate(el, tree, id, field) {
    if (!el) return null;
    var e = entry(tree, id, field);
    if (!e) return null;
    var old = el.querySelector('.nsrc-dot'); if (old) old.remove();
    var b = dot(e);
    var en = el.querySelector('.en');
    if (en) el.insertBefore(b, en); else el.appendChild(b);
    return b;
  }
  document.addEventListener('click', function (ev) {
    var t = $('#nsrcTip');
    if (t && !t.hidden && !(ev.target.closest && (ev.target.closest('#nsrcTip') || ev.target.closest('.nsrc-dot')))) hide();
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    var t = $('#nsrcTip'), s = $('#nsrcSheet');
    if ((t && !t.hidden) || (s && !s.hidden)) { ev.preventDefault(); ev.stopPropagation(); hide(); }
  }, true);
  window.BCNSRC = { entry: entry, dot: dot, decorate: decorate, hide: hide, data: data };
})();
