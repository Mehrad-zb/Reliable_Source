(function () {
  'use strict';
  var app = document.getElementById('app'), state = { user: null, perms: [], csrf: null, view: 'dashboard' };
  var NAV = [['dashboard', 'Dashboard', null], ['requests', 'Requests', 'requests'], ['quotes', 'Price quotes', 'billing'], ['invoices', 'Invoices', 'billing'], ['customers', 'Website members', 'billing'], ['promos', 'Promotions', 'billing'], ['editor', 'Website editor', 'editor'], ['seo', 'SEO report', 'stats'], ['comments', 'Blog comments', 'comments'], ['members', 'Members & roles', 'members'], ['settings', 'Business settings', 'settings'], ['account', 'My account', null]];
  var STATUS = { 'new': 'New', contacted: 'Contacted', booked: 'Booked', done: 'Done', spam: 'Spam' };
  var ROLE = { owner: 'Owner', manager: 'Manager', staff: 'Staff' };
  var ROLE_HELP = { owner: 'Everything, including members and roles.', manager: 'Requests, quotes and invoices, website editor, comments, business settings and visitor numbers.', staff: 'Requests and blog comments only.' };

  // h('div.card', {onclick: fn}, [children or text]) — text is always set as text, never as HTML
  function h(sel, attrs, kids) {
    var p = sel.split('.'), e = document.createElement(p[0] || 'div'); if (p.length > 1) e.className = p.slice(1).join(' ');
    if (attrs != null && (typeof attrs !== 'object' || Array.isArray(attrs) || attrs.nodeType)) { kids = attrs; attrs = null; }
    for (var k in attrs || {}) { if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), attrs[k]); else if (attrs[k] === true) e.setAttribute(k, ''); else if (attrs[k] !== false && attrs[k] != null) e.setAttribute(k, attrs[k]); }
    [].concat(kids == null ? [] : kids).forEach(function (c) { if (c != null && c !== false) e.appendChild(c.nodeType ? c : document.createTextNode(String(c))); });
    return e;
  }
  function api(a, body, qs) {
    var opt = { credentials: 'same-origin', cache: 'no-store', headers: {} };
    if (body) { opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; if (state.csrf) opt.headers['X-CSRF'] = state.csrf; opt.body = JSON.stringify(body); }
    return fetch('/api/admin.php?a=' + a + (qs || ''), opt).then(function (r) { return r.json().catch(function () { return { ok: false, error: 'The server did not answer properly.' }; }).then(function (j) { if (r.status === 401 && state.user) { state.user = null; boot(); } return j; }); }, function () { return { ok: false, error: 'No connection. Check your internet and try again.' }; });
  }
  function when(iso) { if (!iso) return '—'; var d = new Date(typeof iso === 'number' ? iso * 1000 : iso); return isNaN(d) ? '—' : d.toLocaleString('en-CA', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); }
  function toast(msg, bad) { document.querySelectorAll('.toast').forEach(function (x) { x.remove(); }); var t = h('div.toast' + (bad ? '.bad' : ''), { role: 'status' }, msg); document.body.appendChild(t); setTimeout(function () { t.remove(); }, 3800); }
  function field(label, input, hint) { return h('label.field', [h('span', label), input, hint ? h('small', hint) : null]); }
  function input(name, value, attrs) { var a = { name: name, value: value == null ? '' : value }; for (var k in attrs || {}) a[k] = attrs[k]; return h('input', a); }
  function formData(f) { var o = {}; [].forEach.call(f.elements, function (el) { if (!el.name) return; o[el.name] = el.type === 'checkbox' ? el.checked : el.value; }); return o; }
  function submitter(form, a, extra, done) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault(); var btn = form.querySelector('button[type=submit]'), err = form.querySelector('.err'); if (err) err.textContent = '';
      var d = formData(form); for (var k in extra || {}) d[k] = extra[k];
      btn.disabled = true;
      api(a, d).then(function (j) { btn.disabled = false; if (!j.ok) { if (err) err.textContent = j.error || 'Something went wrong.'; return; } done(j, d); });
    });
    return form;
  }
  function can(p) { return !p || state.perms.indexOf(p) >= 0; }

  // ---------- signed-out screens ----------
  function authShell(title, sub, body) { app.replaceChildren(h('main.auth', [h('img', { src: '/logo.svg', alt: '', width: 84, height: 90 }), h('h1', title), sub ? h('p.sub', sub) : null, body])); }
  function loginScreen(setup) {
    if (setup) return authShell('Admin is not set up yet', 'Open the setup link you were given to create the owner account.', h('div'));
    var f = h('form.card', [field('Email', input('email', '', { type: 'email', autocomplete: 'username', required: true })), field('Password', input('password', '', { type: 'password', autocomplete: 'current-password', required: true })), h('p.err', { role: 'alert' }), h('button.btn', { type: 'submit' }, 'Sign in')]);
    submitter(f, 'login', null, function () { boot(); });
    authShell('Reliable Source admin', 'Sign in to manage the website.', f);
  }
  function inviteScreen(token) {
    api('invite_info', null, '&token=' + encodeURIComponent(token)).then(function (j) {
      if (!j.ok) return authShell('Link not valid', j.error, h('a.btn', { href: '/admin/' }, 'Go to sign in'));
      var f = h('form.card', [
        field('Your name', input('name', j.name, { required: true, autocomplete: 'name' })),
        field('Email', input('email', j.email, { type: 'email', required: true, autocomplete: 'username', readonly: !!j.email })),
        field('Choose a password', input('password', '', { type: 'password', required: true, minlength: 10, autocomplete: 'new-password' }), 'At least 10 characters, with letters and numbers.'),
        field('Repeat the password', input('password2', '', { type: 'password', required: true, autocomplete: 'new-password' })),
        h('p.err', { role: 'alert' }), h('button.btn', { type: 'submit' }, 'Create account')]);
      f.addEventListener('submit', function (ev) { if (f.elements.password.value !== f.elements.password2.value) { ev.preventDefault(); ev.stopImmediatePropagation(); f.querySelector('.err').textContent = 'The two passwords are not the same.'; } });
      submitter(f, 'accept', { token: token }, function () { history.replaceState(null, '', '/admin/'); toast('Account created. Sign in now.'); loginScreen(false); });
      authShell('Create your account', 'Role: ' + (ROLE[j.role] || j.role), f);
    });
  }

  // ---------- signed-in shell ----------
  function shell() {
    var nav = h('nav', { 'aria-label': 'Admin sections' }, NAV.filter(function (n) { return can(n[2]); }).map(function (n) { return h('button' + (state.view === n[0] ? '.on' : ''), { type: 'button', 'aria-current': state.view === n[0] ? 'page' : null, onclick: function () { go(n[0]); } }, n[1]); }));
    var main = h('section.main', { id: 'main', tabindex: '-1' });
    app.replaceChildren(h('div.shell', [
      h('aside', [h('a.brand', { href: '/admin/' }, [h('img', { src: '/logo.svg', alt: '', width: 40, height: 43 }), h('b', 'Reliable Source')]), nav,
        h('div.who', [h('span', state.user.name), h('small', ROLE[state.user.role]), h('a', { href: '/', target: '_blank', rel: 'noopener' }, 'View website'), h('button.link', { type: 'button', onclick: function () { api('logout', {}).then(function () { state.user = null; state.csrf = null; boot(); }); } }, 'Sign out')])]),
      main]));
    return main;
  }
  function go(view) { state.view = view; var m = shell(); m.appendChild(h('p.loading', 'Loading…')); VIEWS[view](m); }
  function page(m, title, kids) { document.querySelectorAll('.menu,.confirm').forEach(function (x) { x.remove(); }); m.replaceChildren.apply(m, [h('h1', title)].concat(kids).filter(Boolean)); }
  function bars(rows, total) { var max = Math.max.apply(null, rows.map(function (r) { return r[1]; }).concat([1])); return h('ul.bars', rows.length ? rows.map(function (r) { return h('li', [h('span.n', r[0]), h('span.bar', [h('i', { style: 'width:' + Math.round(r[1] / max * 100) + '%' })]), h('b', String(r[1]))]); }) : [h('li.empty', 'No data yet.')]); }
  function entries(o) { return Object.keys(o || {}).map(function (k) { return [k, o[k]]; }); }

  // ---------- quotes & invoices ----------
  var DSTATUS = { draft: 'Draft', sent: 'Sent', accepted: 'Accepted', declined: 'Declined', invoiced: 'Invoiced', expired: 'Expired', paid: 'Paid', partial: 'Partial', overdue: 'Overdue', 'void': 'Void' };
  function money(v) { return '$' + Number(v || 0).toLocaleString('en-CA', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  function today(plus) { var d = new Date(Date.now() + (plus || 0) * 864e5); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function docsView(m, kind) {
    var inv = kind === 'invoice', Title = inv ? 'Invoices' : 'Price quotes', One = inv ? 'invoice' : 'quote', data = null, filter = 'all', q = '', period = 30;
    var TERMS = { custom: 'Custom', receipt: 'Due on receipt', net7: 'Net 7', net15: 'Net 15', net30: 'Net 30', net45: 'Net 45', net60: 'Net 60' }, DAYS = { receipt: 0, net7: 7, net15: 15, net30: 30, net45: 45, net60: 60 };
    function mine() { return data.docs.filter(function (d) { return d.kind === kind; }); }
    function load(then) { api('docs').then(function (j) { if (!j.ok) return page(m, Title, [h('p.err', j.error)]); data = j; if (state.newDoc === kind) { var pre = state.prefill; state.newDoc = state.prefill = null; return edit(null, pre); } then ? then() : list(); }); }
    function fresh(id) { return data.docs.filter(function (d) { return d.id === id; })[0]; }
    function act(d, body, msg, then) { body.id = d.id; api('doc_action', body).then(function (x) { if (!x.ok) return toast(x.error, true); toast(msg); load(then ? function () { then(x.doc); } : null); }); }
    function copy(link) { (navigator.clipboard ? navigator.clipboard.writeText(link) : Promise.reject()).then(function () { toast('Customer link copied.'); }, function () { var i = input('x', link); document.body.appendChild(i); i.select(); document.execCommand('copy'); i.remove(); toast('Customer link copied.'); }); }
    function crumb(extra) { return h('p.crumb', 'Business' + (extra ? ' · ' + Title : '')); }
    function head(title, extra, btns) { return h('div.pagehead', [h('div', [crumb(extra), h('h1', title)]), h('div.headbtns', btns)]); }
    function closeMenus() { document.querySelectorAll('.menu').forEach(function (x) { x.remove(); }); }
    function menu(btn, items) {
      var was = btn.parentNode.querySelector('.menu'); closeMenus(); if (was) return;
      var box = h('div.menu', { role: 'menu' }, items.filter(Boolean).map(function (i) { return i[2] === 'link' ? h('a', { role: 'menuitem', href: i[1], target: '_blank', rel: 'noopener' }, i[0]) : h('button' + (i[2] ? '.danger' : ''), { type: 'button', role: 'menuitem', onclick: function (e) { e.stopPropagation(); closeMenus(); i[1](); } }, i[0]); }));
      btn.parentNode.appendChild(box); setTimeout(function () { document.addEventListener('click', closeMenus, { once: true }); }, 0);
    }
    function confirmBar(text, yes, fn) { var bar = h('div.confirm', { role: 'alertdialog' }, [h('span', text), h('button.btn.small.red', { type: 'button', onclick: function () { bar.remove(); fn(); } }, yes), h('button.btn.small.ghost', { type: 'button', onclick: function () { bar.remove(); } }, 'Cancel')]); document.body.appendChild(bar); bar.querySelector('button').focus(); }
    function actions(d) {
      return [['Open / edit', function () { edit(d); }], ['Preview / print / PDF', d.link, 'link'], ['Copy customer link', function () { copy(d.link); }],
        inv && d.status !== 'void' && d.totals.balance > 0 ? ['Record payment', function () { pay(d); }] : null,
        d.status === 'draft' ? ['Mark as sent', function () { act(d, { op: 'status', status: 'sent' }, 'Marked as sent.'); }] : null,
        !inv && d.status === 'sent' ? ['Customer accepted', function () { act(d, { op: 'status', status: 'accepted' }, 'Marked as accepted.'); }] : null,
        !inv && d.status === 'sent' ? ['Customer declined', function () { act(d, { op: 'status', status: 'declined' }, 'Marked as declined.'); }] : null,
        !inv && d.status !== 'invoiced' ? ['Convert to invoice', function () { act(d, { op: 'to_invoice' }, 'Invoice created from this quote.', function (nd) { toast('Invoice #' + nd.number + ' created.'); go('invoices'); }); }] : null,
        ['Duplicate', function () { act(d, { op: 'duplicate' }, 'Copy created as a draft.'); }],
        inv && d.status !== 'void' ? ['Void invoice', function () { confirmBar('Void invoice #' + d.number + '? It stays in the list but no longer counts.', 'Void invoice', function () { act(d, { op: 'status', status: 'void' }, 'Invoice voided.'); }); }, 1] : null,
        ['Delete ' + One + '…', function () { confirmBar('Delete ' + One + ' #' + d.number + ' for good? This cannot be undone.', 'Delete', function () { act(d, { op: 'delete' }, 'Deleted.'); }); }, 1]];
    }
    function list() {
      var all = mine(), needle = q.toLowerCase(), since = period ? Date.now() - period * 864e5 : 0, recent = all.filter(function (d) { return new Date(d.date + 'T12:00:00').getTime() >= since; });
      var is = function (d, k) { return k === 'all' || d.status_now === k || (k === 'unpaid' && ['sent', 'partial', 'overdue'].indexOf(d.status_now) >= 0); };
      var shown = all.filter(function (d) { return is(d, filter) && (!needle || [d.number, d.title, d.customer.name, d.customer.company, d.customer.email].join(' ').toLowerCase().indexOf(needle) >= 0); });
      var sum = function (arr, f) { return arr.reduce(function (a, d) { return a + f(d); }, 0); }, live = all.filter(function (d) { return d.status !== 'void' && d.status !== 'draft'; });
      var ov = inv ? [[money(sum(live, function (d) { return d.totals.balance; })), 'Outstanding'], [money(sum(live.filter(function (d) { return d.status_now === 'overdue'; }), function (d) { return d.totals.balance; })), 'Overdue', 'red'], [money(sum(all, function (d) { return sum(d.payments.filter(function (p) { return new Date(p.date + 'T12:00:00').getTime() >= since; }), function (p) { return p.amount; }); })), 'Total paid']]
        : ['sent', 'accepted', 'invoiced', 'expired'].map(function (k) { return [recent.filter(function (d) { return d.status_now === k; }).length, DSTATUS[k]]; });
      var sel = h('select', { 'aria-label': 'Period', onchange: function () { period = +this.value; list(); } }, [[30, 'Last 30 days'], [90, 'Last 90 days'], [365, 'Last 12 months'], [0, 'All time']].map(function (o) { return h('option', { value: o[0], selected: o[0] === period }, o[1]); }));
      var keys = inv ? ['all', 'unpaid', 'draft', 'sent', 'overdue', 'partial', 'paid', 'void'] : ['all', 'draft', 'sent', 'accepted', 'declined', 'invoiced', 'expired'];
      var pills = h('div.tabs.counts', keys.map(function (k) { return h('button' + (filter === k ? '.on' : ''), { type: 'button', onclick: function () { filter = k; list(); } }, [k === 'all' ? 'All' : k === 'unpaid' ? 'Unpaid' : DSTATUS[k], h('i.' + k, String(all.filter(function (d) { return is(d, k); }).length))]); }));
      var search = h('input.search', { type: 'search', placeholder: 'Search number, customer, email, title', 'aria-label': 'Search', value: q, oninput: function () { q = this.value; var pos = this.selectionStart; list(); var s = m.querySelector('.search'); s.focus(); s.setSelectionRange(pos, pos); } });
      var heads = inv ? ['Number', 'Customer', 'Issue date', 'Due date', 'Total', 'Status', ''] : ['Number', 'Title', 'Customer', 'Issued on', 'Total price', 'Status', ''];
      var rows = shown.map(function (d) {
        var num = h('td', [h('b', d.number), inv && d.title ? h('small', d.title) : null]), cust = h('td', [d.customer.name, h('small', d.customer.company || d.customer.email || '')]);
        var total = h('td.num', [h('b', money(d.totals.total)), inv && d.totals.paid > 0 && d.totals.balance > 0 ? h('small', money(d.totals.balance) + ' due') : null]);
        var stat = h('td', [h('span.pill.' + d.status_now, inv && d.status_now === 'sent' ? 'Sent' : DSTATUS[d.status_now]), d.viewed ? h('small', 'Viewed') : null, !inv && d.invoice ? h('small', 'Invoice #' + d.invoice) : null]);
        var more = h('td.more', [h('button.dots', { type: 'button', 'aria-label': 'Actions for ' + d.number, 'aria-haspopup': 'menu', onclick: function (e) { e.stopPropagation(); menu(this, actions(d)); } }, '⋯')]);
        var cells = inv ? [num, cust, h('td', nice(d.date)), h('td', nice(d.due)), total, stat, more] : [num, h('td', d.title || '—'), cust, h('td', nice(d.date)), total, stat, more];
        return h('tr.click' + (d.status_now === 'partial' || d.status_now === 'overdue' ? '.warm' : ''), { tabindex: '0', onclick: function () { edit(d); }, onkeydown: function (e) { if (e.key === 'Enter' && e.target === this) edit(d); } }, cells);
      });
      page(m, '', [head(Title, false, [inv ? h('button.btn.small.ghost', { type: 'button', onclick: function () { go('settings'); } }, 'Settings') : null, h('button.btn.small.dark', { type: 'button', onclick: function () { edit(null); } }, '+ New ' + One)]),
        h('div.card.overview', [h('div.ovhead', [h('h2', 'Overview'), sel]), h('div.ovnums', ov.map(function (o) { return h('div', [h('b' + (o[2] ? '.red' : ''), String(o[0])), h('span', o[1])]); }))]),
        pills, h('div.toolbar', [search]),
        shown.length ? h('div.card.flush', [h('div.scroll', [h('table.data.docs', [h('thead', [h('tr', heads.map(function (t, i) { return h('th' + (i === 4 ? '.num' : ''), t); }))]), h('tbody', rows)])])]) : h('p.empty', all.length ? 'Nothing matches.' : 'No ' + Title.toLowerCase() + ' yet. Use “+ New ' + One + '” to make the first one.')]);
      m.querySelector('h1').remove();
    }
    function nice(iso) { if (!iso) return '—'; var d = new Date(iso + 'T12:00:00'); return isNaN(d) ? '—' : d.toLocaleDateString('en-CA', { month: 'short', day: 'numeric', year: 'numeric' }); }
    function pay(d) {
      var t = d.totals, f = h('form.card', [h('h2', 'Record payment · ' + One + ' #' + d.number), h('p.hint', d.customer.name + ' · balance ' + money(t.balance)),
        h('div.grid', [field('Amount', input('amount', t.balance.toFixed(2), { type: 'number', step: '0.01', min: '0.01', required: true })), field('Date', input('date', today(), { type: 'date', required: true })), field('Method', h('select', { name: 'method' }, ['E-transfer', 'Cash', 'Cheque', 'Credit card', 'Debit', 'Other'].map(function (x) { return h('option', x); })))]),
        h('p.err', { role: 'alert' }), h('div.actions', [h('button.btn', { type: 'submit' }, 'Record payment'), h('button.link', { type: 'button', onclick: list }, 'Cancel')]),
        d.payments.length ? h('div', [h('h2.sub', 'Payments so far'), h('ul.list', d.payments.map(function (p) { return h('li', [h('b', money(p.amount)), ' · ', nice(p.date), p.method ? ' · ' + p.method : '', ' · by ' + p.by + ' ', h('button.link.danger', { type: 'button', onclick: function () { confirmBar('Remove this ' + money(p.amount) + ' payment?', 'Remove payment', function () { act(d, { op: 'payment_remove', payment: p.id }, 'Payment removed.', pay); }); } }, 'Remove')]); }))]) : null]);
      submitter(f, 'doc_action', { id: d.id, op: 'payment' }, function () { toast('Payment recorded.'); load(); });
      page(m, '', [head('Record payment', true, [h('button.btn.small.ghost', { type: 'button', onclick: list }, '← All ' + Title.toLowerCase())]), f]); m.querySelector('h1').remove();
    }
    function edit(d, req) {
      var isNew = !d, e = req && req.estimate || {}, B = data.business;
      d = d || { customer: { name: req ? req.name : '', company: '', email: req ? req.email : '', phone: req ? req.phone : '', address: '' }, title: req && e.service ? e.service : '', items: [{ name: req && e.service ? e.service : '', desc: req && e.option ? e.option : '', qty: req && e.qty || 1, price: '', taxed: true }], tax_rate: data.tax_rate, discount: 0, date: today(), due: today(30), payment_terms: inv ? 'net30' : 'custom', sales_rep: '', schedule: [], notes: data.defaults.notes, terms: inv ? data.defaults.invoice_terms : data.defaults.quote_terms, payments: [] };
      var rate = d.tax_rate, body = h('tbody'), sums = h('dl.totals'), sched = h('div.schedrows'), discWrap = h('div.discrow', { hidden: !(d.discount > 0) }, [field('Discount ($)', input('discount', d.discount || '', { type: 'number', step: '0.01', min: '0' }))]);
      function line(i) {
        var chip = h('button.chip' + (i.taxed === false ? '' : '.on'), { type: 'button', 'aria-pressed': i.taxed === false ? 'false' : 'true', title: 'Click to turn tax on or off for this line', onclick: function () { var on = this.getAttribute('aria-pressed') !== 'true'; this.setAttribute('aria-pressed', on); this.classList.toggle('on', on); calc(); } }, 'HST ' + rate + '%');
        var tr = h('tr', [h('td', [h('input', { 'aria-label': 'Product or service', 'data-k': 'name', placeholder: 'Product or service', value: i.name != null ? i.name : i.desc }), h('textarea', { rows: 1, 'aria-label': 'Description', 'data-k': 'desc', placeholder: 'Description (optional)' }, i.name != null ? i.desc : '')]), h('td.num', [h('input', { type: 'number', step: '0.01', min: '0', 'aria-label': 'Quantity', 'data-k': 'qty', value: i.qty })]), h('td.num', [h('input', { type: 'number', step: '0.01', 'aria-label': 'Price', 'data-k': 'price', value: i.price })]), h('td', [chip]), h('td.num.amt', ''), h('td', [h('button.link.danger', { type: 'button', 'aria-label': 'Remove line', onclick: function () { if (body.children.length > 1) { tr.remove(); calc(); } } }, '✕')])]);
        body.appendChild(tr);
      }
      function srow(r) { var row = h('div.grid.srow', [field('Label', h('input', { 'data-s': 'label', value: r.label, placeholder: 'e.g. Deposit' })), field('Amount', h('input', { type: 'number', step: '0.01', min: '0', 'data-s': 'amount', value: r.amount })), field('Due', h('input', { type: 'date', 'data-s': 'due', value: r.due })), h('div.field.end', [h('button.link.danger', { type: 'button', onclick: function () { row.remove(); } }, 'Remove')])]); sched.appendChild(row); }
      function read() { return [].map.call(body.children, function (tr) { var o = { taxed: tr.querySelector('.chip').getAttribute('aria-pressed') === 'true' }; tr.querySelectorAll('[data-k]').forEach(function (el) { var k = el.dataset.k; o[k] = k === 'name' || k === 'desc' ? el.value.trim() : parseFloat(el.value) || 0; }); return o; }); }
      function readSched() { return [].map.call(sched.children, function (r) { var o = {}; r.querySelectorAll('[data-s]').forEach(function (el) { o[el.dataset.s] = el.value; }); return o; }); }
      function calc() {
        var sub = 0, taxable = 0, items = read(); [].forEach.call(body.children, function (tr, n) { var a = Math.round(items[n].qty * items[n].price * 100) / 100; sub += a; if (items[n].taxed) taxable += a; tr.querySelector('.amt').textContent = money(a); });
        var disc = Math.min(sub, parseFloat(f.elements.discount.value) || 0), share = sub > 0 ? (sub - disc) / sub : 0, tax = Math.round(taxable * share * rate) / 100, total = sub - disc + tax, paid = (d.payments || []).reduce(function (a, p) { return a + p.amount; }, 0);
        sums.replaceChildren.apply(sums, [['Subtotal', money(sub)], disc ? ['Discount', '−' + money(disc)] : null, ['HST (' + rate + '%)', money(tax)], ['Total', money(total), 'tt'], inv ? ['Balance due', money(total - paid), 'bal'] : null].filter(Boolean).map(function (x) { return h('div' + (x[2] ? '.' + x[2] : ''), [h('dt', x[0]), h('dd', x[1])]); }));
      }
      var dl = h('datalist', { id: 'custs' }, data.customers.map(function (c) { return h('option', { value: c.name }, [c.company, c.email].filter(Boolean).join(' · ')); }));
      var cname = input('c_name', d.customer.name, { required: true, list: 'custs', placeholder: 'Search customers by name, or type a new one', autocomplete: 'off' });
      cname.addEventListener('change', function () { var c = data.customers.filter(function (x) { return x.name === cname.value; })[0]; if (!c) return; var v = f.elements; v.c_company.value = c.company || ''; v.c_email.value = c.email || ''; v.c_phone.value = c.phone || ''; v.c_address.value = c.address || ''; });
      var termsSel = h('select', { name: 'payment_terms', onchange: function () { if (this.value in DAYS) { var b = new Date(f.elements.date.value + 'T12:00:00'); if (!isNaN(b)) f.elements.due.value = isoDay(new Date(b.getTime() + DAYS[this.value] * 864e5)); } } }, Object.keys(TERMS).map(function (k) { return h('option', { value: k, selected: k === (d.payment_terms || 'custom') }, TERMS[k]); }));
      var f = h('form.paper', [
        h('div.ptop', [h('div.pbiz', [h('img', { src: '/logo.svg', alt: '', width: 80, height: 86 }), h('b', B.name), h('span', [B.address, [B.email, B.phone].filter(Boolean).join(' · '), B.hst ? 'HST/GST# ' + B.hst : ''].filter(Boolean).join('\n')), can('settings') ? h('button.link', { type: 'button', onclick: function () { go('settings'); } }, 'Edit business info') : null]),
          h('div.pmeta', [h('p.pnum', (inv ? 'Invoice #' : 'Quote #') + (isNew ? 'new' : d.number)), h('label', [h('span', 'Issue date'), input('date', d.date, { type: 'date', required: true })]), h('label', [h('span', inv ? 'Due date' : 'Valid until'), input('due', d.due, { type: 'date', oninput: function () { termsSel.value = 'custom'; } })]), inv ? h('label', [h('span', 'Payment terms'), termsSel]) : null, h('label', [h('span', 'Sales representative'), input('sales_rep', d.sales_rep || '', { placeholder: 'Optional' })])])]),
        field('Customer *', cname), dl,
        h('div.grid.two', [field('Company', input('c_company', d.customer.company || '')), field('Email', input('c_email', d.customer.email, { type: 'email' })), field('Phone', input('c_phone', d.customer.phone, { type: 'tel' })), field('Billing address', h('textarea', { name: 'c_address', rows: 2 }, d.customer.address))]),
        field(inv ? 'Invoice title' : 'Quote title', input('title', d.title || '', { placeholder: 'e.g. Main drain camera inspection and hydro-jetting' })),
        h('div.scroll.linebox', [h('table.data.lines', [h('thead', [h('tr', [h('th', 'Product or service'), h('th.num', 'Quantity'), h('th.num', 'Price'), h('th', 'Taxes'), h('th.num', 'Line total'), h('th', '')])]), body])]),
        h('button.btn.small.ghost', { type: 'button', onclick: function () { line({ name: '', desc: '', qty: 1, price: '', taxed: true }); } }, '+ Add line item'),
        h('div.pbottom', [h('div', [field('Notes', h('textarea', { name: 'notes', rows: 2, placeholder: 'e.g. Thanks for your business.' }, d.notes)), field('Terms', h('textarea', { name: 'terms', rows: 3, placeholder: 'e.g. Payment is due within 30 days.' }, d.terms || ''))]),
          h('div', [h('div.extra', [h('button.link', { type: 'button', onclick: function () { discWrap.hidden = false; discWrap.querySelector('input').focus(); } }, '+ Add discount'), inv ? h('button.link', { type: 'button', onclick: function () { srow({ label: sched.children.length ? 'Payment ' + (sched.children.length + 1) : 'Deposit', amount: '', due: today() }); } }, '+ Request deposit / instalments') : null]), discWrap, sums])]),
        inv ? h('div.schedwrap', [h('h2.sub', 'Payment schedule'), h('p.hint', 'Optional. List a deposit or instalments and when each is due. They are printed on the invoice.'), sched]) : null,
        h('p.err', { role: 'alert' })]);
      d.items.forEach(line); (d.schedule || []).forEach(srow); f.addEventListener('input', calc);
      function save(send) {
        if (!f.reportValidity()) return; var err = f.querySelector('.err'), v = f.elements; err.textContent = '';
        api('doc_save', { id: isNew ? '' : d.id, kind: kind, send: send, request: req ? req.id : '', customer: { name: v.c_name.value, company: v.c_company.value, phone: v.c_phone.value, email: v.c_email.value, address: v.c_address.value }, title: v.title.value, items: read(), date: v.date.value, due: v.due.value, payment_terms: inv ? v.payment_terms.value : 'custom', sales_rep: v.sales_rep.value, discount: v.discount.value, tax_rate: rate, schedule: inv ? readSched() : [], notes: v.notes.value, terms: v.terms.value })
          .then(function (x) { if (!x.ok) { err.textContent = x.error; err.scrollIntoView({ block: 'center' }); return; } if (send) { copy(x.doc.link); toast('Saved and marked as sent. The customer link is copied — paste it in a text or email.'); } else toast(isNew ? 'Draft saved as #' + x.doc.number + '.' : 'Saved.'); load(); });
      }
      f.addEventListener('submit', function (ev) { ev.preventDefault(); save(false); });
      var draft = isNew || d.status === 'draft';
      page(m, '', [head(isNew ? 'New ' + One : (inv ? 'Invoice #' : 'Quote #') + d.number, true, [h('button.btn.small.ghost', { type: 'button', onclick: list }, '← All ' + Title.toLowerCase()), !isNew ? h('a.btn.small.ghost', { href: d.link, target: '_blank', rel: 'noopener' }, 'Preview / PDF') : null, h('button.btn.small.ghost', { type: 'button', onclick: function () { save(false); } }, draft ? 'Save draft' : 'Save changes'), draft ? h('button.btn.small.dark', { type: 'button', onclick: function () { save(true); } }, 'Send ' + One) : h('button.btn.small.dark', { type: 'button', onclick: function () { copy(d.link); } }, 'Copy customer link')]), f]);
      m.querySelector('h1').remove(); calc();
    }
    load();
  }
  function isoDay(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }

  var VIEWS = {
    dashboard: function (m) {
      api('dashboard').then(function (j) {
        if (!j.ok) return page(m, 'Dashboard', [h('p.err', j.error)]);
        var c = j.requests, st = j.stats, b = j.billing, tiles = [['New requests', c['new'], 'requests']];
        if (st) tiles.push(['Visits today', st.today], ['Visits, 7 days', st.week], ['Visits, 30 days', st.total]);
        if (b) tiles.push(['Open quotes', b.quotes_open + (b.quotes_open ? ' · ' + money(b.quotes_open_total) : ''), 'quotes'], ['Unpaid invoices', b.unpaid + (b.unpaid ? ' · ' + money(b.unpaid_total) : ''), 'invoices'], ['Paid, last 30 days', money(b.paid_30), 'invoices']);
        var kids = [
          h('p.hello', 'Hello ' + state.user.name.split(' ')[0] + '. Here is how the website is doing.'),
          h('div.quick', [can('billing') ? h('button.btn', { type: 'button', onclick: function () { state.newDoc = 'quote'; go('quotes'); } }, '+ New quote') : null, can('billing') ? h('button.btn', { type: 'button', onclick: function () { state.newDoc = 'invoice'; go('invoices'); } }, '+ New invoice') : null, h('button.btn.ghost', { type: 'button', onclick: function () { go('requests'); } }, 'Open requests'), h('a.btn.ghost', { href: '/', target: '_blank', rel: 'noopener' }, 'View website')]),
          h('div.tiles', tiles.map(function (t) { return h(t[2] ? 'button.tile' : 'div.tile', t[2] ? { type: 'button', onclick: function () { go(t[2]); } } : null, [h('b', String(t[1])), h('span', t[0])]); }))];
        if (st) {
          var max = Math.max.apply(null, st.days.map(function (d) { return d.views; }).concat([1]));
          kids.push(h('div.card', [h('h2', 'Page views, last 30 days'), h('div.chart', { role: 'img', 'aria-label': st.total + ' page views in the last 30 days' }, st.days.map(function (d) { return h('i', { title: d.day + ': ' + d.views, style: 'height:' + Math.max(2, Math.round(d.views / max * 100)) + '%' }); })), h('p.axis', [h('span', st.days[0].day), h('span', 'today')]), st.total ? null : h('p.empty', 'Counting started when this panel was installed. Numbers appear here as people visit the website.')]));
          kids.push(h('div.cols', [h('div.card', [h('h2', 'Top pages'), bars(entries(st.pages))]), h('div.card', [h('h2', 'Where visitors come from'), bars(entries(st.refs))]), h('div.card', [h('h2', 'Devices'), bars(entries(st.devices))])]));
        }
        var two = [h('div.card', [h('h2', 'Latest requests'), j.latest.length ? h('ul.list', j.latest.map(function (r) { return h('li', [h('b', r.name), ' · ', r.type === 'estimate' ? 'Estimate' : 'Contact', r.estimate && r.estimate.service ? ' · ' + r.estimate.service : '', ' · ', when(r.time), ' ', h('span.pill.' + r.status, STATUS[r.status])]); })) : h('p.empty', 'No requests yet. Contact forms and estimate requests from the website show up here.')])];
        if (b) two.push(h('div.card', [h('h2', 'Latest quotes and invoices'), b.recent.length ? h('ul.list', b.recent.map(function (d) { return h('li', [h('b', (d.kind === 'invoice' ? 'Invoice #' : 'Quote #') + d.number), ' · ', d.name, ' · ', money(d.total), ' ', h('span.pill.' + d.status, DSTATUS[d.status] || d.status)]); })) : h('p.empty', 'Nothing yet. Use “New quote” or “New invoice” to make the first one.')]));
        kids.push(h('div.cols', two));
        page(m, 'Dashboard', kids);
      });
    },
    requests: function (m) {
      var filter = 'all', q = '', open = null, data = null;
      function svc(r) { return r.estimate && r.estimate.service ? r.estimate.service + (r.estimate.option ? ' — ' + r.estimate.option : '') : (r.type === 'estimate' ? 'Estimate' : 'General message'); }
      function draw() {
        var j = data, needle = q.toLowerCase();
        var list = j.requests.filter(function (r) { return (filter === 'all' ? r.status !== 'spam' : r.status === filter) && (!needle || [r.name, r.phone, r.email, r.postal, r.message, svc(r)].join(' ').toLowerCase().indexOf(needle) >= 0); });
        var tabs = h('div.tabs', [['all', 'All']].concat(entries(STATUS)).map(function (t) { return h('button' + (filter === t[0] ? '.on' : ''), { type: 'button', onclick: function () { filter = t[0]; draw(); } }, t[1] + ' (' + j.requests.filter(function (r) { return t[0] === 'all' ? r.status !== 'spam' : r.status === t[0]; }).length + ')'); }));
        var search = h('input.search', { type: 'search', placeholder: 'Search name, phone, email, service…', 'aria-label': 'Search requests', value: q, oninput: function () { q = this.value; var pos = this.selectionStart; draw(); var s = m.querySelector('.search'); s.focus(); s.setSelectionRange(pos, pos); } });
        var rows = []; list.forEach(function (r) {
          var isOpen = open === r.id;
          rows.push(h('tr.click' + (isOpen ? '.open' : '') + (r.status === 'new' ? '.unread' : ''), { tabindex: '0', onclick: function () { open = isOpen ? null : r.id; draw(); }, onkeydown: function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open = isOpen ? null : r.id; draw(); } } }, [
            h('td', when(r.time)), h('td', [h('b', r.name)]), h('td', svc(r)), h('td', r.estimate && r.estimate.range ? r.estimate.range : '—'), h('td', r.phone || '—'), h('td.wrap', r.email || '—'), h('td', r.postal || '—'), h('td', [h('span.pill.' + r.status, STATUS[r.status])])]));
          if (isOpen) rows.push(h('tr.detail', [h('td', { colspan: 8 }, [detail(r)])]));
        });
        page(m, 'Requests', [h('div.toolbar', [tabs, search, h('button.btn.small.ghost', { type: 'button', onclick: function () { csv(list); } }, 'Download CSV')]),
          list.length ? h('div.card.flush', [h('div.scroll', [h('table.data', [h('thead', [h('tr', ['Received', 'Name', 'Service', 'Estimate', 'Phone', 'Email', 'Postal', 'Status'].map(function (t) { return h('th', t); }))]), h('tbody', rows)])])]) : h('p.empty', j.requests.length ? 'Nothing matches.' : 'No requests yet. Contact forms and estimate requests from the website show up here.')]);
      }
      function detail(r) {
        var e = r.estimate || {}, facts = [['Received', when(r.time)], ['From page', r.page || '—'], ['Phone', r.phone ? h('a', { href: 'tel:' + r.phone.replace(/[^\d+]/g, '') }, r.phone) : '—'], ['Email', r.email ? h('a', { href: 'mailto:' + r.email }, r.email) : '—'], ['Postal code', r.postal || '—']];
        if (r.estimate) facts.push(['Service', e.service || '—'], ['Option', e.option || '—'], ['Quantity', e.qty || 1], ['Timing', e.timing === 'after' ? 'After hours' : 'Regular hours'], ['Property', e.property || '—'], ['First-time customer', e.firstTime ? 'Yes' : 'No'], ['Estimate shown', e.range || '—']);
        var sel = h('select', { name: 'status', 'aria-label': 'Status' }, entries(STATUS).map(function (s) { return h('option', { value: s[0], selected: s[0] === r.status }, s[1]); }));
        var f = h('form.detail-box', [
          h('dl.facts', facts.map(function (x) { return h('div', [h('dt', x[0]), h('dd', x[1])]); })),
          h('div.msgbox', [h('h3', 'Message'), h('p.msg', r.message || 'No message.')]),
          h('div.row', [field('Status', sel), field('Private note', h('textarea', { name: 'note', rows: 2, placeholder: 'Only the team sees this' }, r.note))]), h('p.err', { role: 'alert' }),
          h('div.actions', [h('button.btn.small', { type: 'submit' }, 'Save'),
            can('billing') ? h('button.btn.small.ghost', { type: 'button', onclick: function () { state.newDoc = 'quote'; state.prefill = r; go('quotes'); } }, 'Make a quote') : null,
            r.by ? h('small', 'Last updated by ' + r.by) : null,
            data.can_delete ? h('button.link.danger', { type: 'button', onclick: function () { if (!this.dataset.sure) { this.dataset.sure = 1; this.textContent = 'Click again to remove'; return; } api('request_delete', { id: r.id }).then(function (x) { if (x.ok) { toast('Request removed.'); load(); } else toast(x.error, true); }); } }, 'Remove') : null])]);
        return submitter(f, 'request_update', { id: r.id }, function () { toast('Saved.'); load(); });
      }
      function csv(list) {
        var cols = ['time', 'name', 'type', 'service', 'estimate', 'phone', 'email', 'postal', 'status', 'message', 'note'];
        var esc = function (v) { v = String(v == null ? '' : v); if (/^[=+\-@]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; };
        var out = [cols.join(',')].concat(list.map(function (r) { return [r.time, r.name, r.type, svc(r), r.estimate ? r.estimate.range : '', r.phone, r.email, r.postal, r.status, r.message, r.note].map(esc).join(','); })).join('\r\n');
        var a = h('a', { href: URL.createObjectURL(new Blob(['﻿' + out], { type: 'text/csv' })), download: 'requests.csv' }); document.body.appendChild(a); a.click(); a.remove();
      }
      function load() { api('requests').then(function (j) { if (!j.ok) return page(m, 'Requests', [h('p.err', j.error)]); data = j; draw(); }); }
      load();
    },
    quotes: function (m) { docsView(m, 'quote'); },
    invoices: function (m) { docsView(m, 'invoice'); },
    editor: function (m) {
      var cur = null, pg = null, frame = null, panel = null, sel = null, live = null, liveHtml = '', logBox = null, undoBtn = null, width = 'desktop';
      function nameOf(p) { return p === '/' ? 'Home' : p.replace(/^\/|\/$/g, '').replace(/[-\/]/g, ' '); }
      function loadPages(keep) {
        api('ed_pages').then(function (j) {
          if (!j.ok) return page(m, 'Website editor', [h('p.err', j.error)]);
          if (!cur) cur = j.pages[0].path;
          var pick = h('select', { 'aria-label': 'Page to edit', onchange: function () { cur = this.value; sel = null; openPage(); } }, j.pages.map(function (p) { return h('option', { value: p.path, selected: p.path === cur }, nameOf(p.path) + (p.changes ? ' · ' + p.changes + ' changed' : '')); }));
          var log = j.log.length ? h('ul.list.edlog', j.log.map(function (r) { return h('li', [h('b', nameOf(r.page)), ' · ', ({ text: 'text', img: 'picture', title: 'Google title', desc: 'Google description', hide: 'show / hide', extra: 'added block' })[r.type] || r.type, r.new ? ' · “' + r.new + '”' : '', h('small', when(r.time) + ' · ' + r.by)]); })) : h('p.empty', 'No changes yet.');
          if (keep) { var old = m.querySelector('.edbar select'); if (old) old.replaceWith(pick); logBox.replaceChildren(log); undoBtn.disabled = !j.log.length; return; }
          frame = h('iframe.edframe', { title: 'Page preview', src: 'about:blank' }); panel = h('div.edpanel'); logBox = h('div', [log]);
          undoBtn = h('button.btn.small.ghost', { type: 'button', disabled: !j.log.length, onclick: function () { api('ed_undo', {}).then(function (x) { if (!x.ok) return toast(x.error, true); cur = x.page; sel = null; toast('Last change undone.'); loadPages(true); openPage(scrollY()); }); } }, '↶ Undo last change');
          var sizes = h('div.seg', { role: 'group', 'aria-label': 'Preview size' }, [['desktop', 'Computer'], ['tablet', 'Tablet'], ['phone', 'Phone']].map(function (s) { return h('button' + (width === s[0] ? '.on' : ''), { type: 'button', onclick: function () { width = s[0]; sizes.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', b === this); }, this); frame.parentNode.className = 'edwrap ' + width; } }, s[1]); }));
          page(m, 'Website editor', [h('p.hello', 'Click any text, button or picture in the preview and change it right there. Nothing goes live until you press Save.'),
            h('div.edbar', [pick, sizes, undoBtn, h('a.btn.small.ghost', { href: cur, target: '_blank', rel: 'noopener', id: 'edopen' }, 'Open page ↗')]),
            h('div.edgrid', [h('div.edwrap.' + width, [frame]), h('div', [panel, h('div.card', [h('h2', 'Recent changes'), logBox])])])]);
          frame.addEventListener('load', hook); openPage();
        });
      }
      function openPage(scroll) {
        var a = document.getElementById('edopen'); if (a) a.href = cur; live = null;
        api('ed_page', null, '&path=' + encodeURIComponent(cur)).then(function (j) { if (!j.ok) return toast(j.error, true); pg = j; frame.dataset.scroll = scroll || 0; frame.src = cur + '?edit=' + Date.now(); drawPanel(); });
      }
      function doc() { try { return frame.contentDocument; } catch (e) { return null; } }
      function stopLive(restore) { if (!live) return; if (restore) live.innerHTML = liveHtml; live.removeAttribute('contenteditable'); live.classList.remove('rs-sel'); live = null; }
      function startLive(el) { stopLive(true); live = el; liveHtml = el.innerHTML; el.setAttribute('contenteditable', 'true'); el.classList.add('rs-sel'); el.focus(); }
      function hook() {
        var d = doc(); if (!d || !d.body || !pg) return;
        var st = d.createElement('style'); st.textContent = '[data-e],[data-ei],[data-x]{cursor:pointer!important;outline:2px dashed transparent;outline-offset:3px;transition:outline-color .15s}[data-e]:hover,[data-ei]:hover,[data-x]:hover{outline-color:#2CC4DA}.rs-sel{outline:3px solid #E8A317!important;cursor:text!important}[data-x]{box-shadow:inset 3px 0 0 #2CC4DA}[data-e][hidden]{display:block!important;opacity:.35;outline:2px dashed #C4211D}.rv,[data-split]{opacity:1!important;transform:none!important}'; d.head.appendChild(st);
        d.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation(); if (live && live.contains(ev.target)) return;
          var el = ev.target.closest('[data-x],[data-e],[data-ei]'); if (!el) return;
          if (el.hasAttribute('data-ei')) { stopLive(true); d.querySelectorAll('.rs-sel').forEach(function (x) { x.classList.remove('rs-sel'); }); el.classList.add('rs-sel'); sel = { type: 'img', key: el.getAttribute('data-ei') }; }
          else if (el.hasAttribute('data-x')) { var parts = el.getAttribute('data-x').split(':'); sel = { type: 'extra', key: parts[0], id: parts[1] }; startLive(el); }
          else { sel = { type: 'text', key: el.getAttribute('data-e') }; startLive(el); }
          drawPanel();
        }, true);
        d.addEventListener('submit', function (ev) { ev.preventDefault(); }, true);
        d.addEventListener('keydown', function (ev) { if (!live) return; if (ev.key === 'Enter') { ev.preventDefault(); d.execCommand('insertLineBreak'); } if (ev.key === 'Escape') { stopLive(true); sel = null; drawPanel(); } }, true);
        d.addEventListener('paste', function (ev) { if (!live) return; ev.preventDefault(); d.execCommand('insertText', false, (ev.clipboardData || window.clipboardData).getData('text/plain')); }, true);
        var y = +frame.dataset.scroll || 0; if (y) frame.contentWindow.scrollTo(0, y);
      }
      function scrollY() { try { return frame.contentWindow.scrollY; } catch (e) { return 0; } }
      function saved(msg) { sel = null; toast(msg); loadPages(true); openPage(scrollY()); }
      function post(body, msg) { body.path = cur; return api('ed_save', body).then(function (x) { if (!x.ok) { toast(x.error, true); return; } saved(msg); }); }
      function counter(inp, good) { var c = h('small.count'); function up() { var n = inp.value.length; c.textContent = n + ' characters · Google usually shows about ' + good; c.classList.toggle('over', n > good + 10); } inp.addEventListener('input', up); up(); return c; }
      function tools() {
        var d = doc(), bar = h('div.richbar', [h('button', { type: 'button', title: 'Bold', onclick: function () { live.focus(); d.execCommand('bold'); } }, 'B'), h('button', { type: 'button', title: 'Italic (shown in the accent colour in headings)', onclick: function () { live.focus(); d.execCommand('italic'); } }, 'I'),
          h('button', { type: 'button', onclick: function () { var s = d.getSelection(); if (!s.rangeCount || s.isCollapsed || !live.contains(s.anchorNode)) return toast('In the preview, select the words that should become a link first.', true); var r = s.getRangeAt(0), row = h('form.linkrow', [input('url', '', { placeholder: 'https://… or /contact/ or tel:2892337221', 'aria-label': 'Link address', required: true }), h('button.btn.small', { type: 'submit' }, 'Add link')]); row.addEventListener('submit', function (e) { e.preventDefault(); var u = row.elements.url.value.trim(); if (!/^(https?:\/\/|mailto:|tel:|\/|#)/.test(u)) return toast('A link starts with https://, /, tel: or mailto:', true); s.removeAllRanges(); s.addRange(r); d.execCommand('createLink', false, u); row.remove(); }); bar.after(row); row.elements.url.focus(); } }, 'Link'),
          h('button', { type: 'button', onclick: function () { live.focus(); d.execCommand('unlink'); } }, 'Remove link')]);
        return bar;
      }
      function cancelBtn() { return h('button.link', { type: 'button', onclick: function () { stopLive(true); var d = doc(); if (d) d.querySelectorAll('.rs-sel').forEach(function (x) { x.classList.remove('rs-sel'); }); sel = null; drawPanel(); } }, 'Cancel'); }
      function drawPanel() {
        var kids = [], t = sel && pg.text[sel.key];
        if (sel && sel.type === 'text' && t && live) {
          var isBtn = t.tag === 'a', href = isBtn ? input('href', t.href, { 'aria-label': 'Where the button goes' }) : null, canAdd = ['a', 'td', 'th', 'dt', 'dd', 'summary', 'figcaption'].indexOf(t.tag) < 0;
          var addBox = h('div.addbox', { hidden: true }), openAdd = function (tag, label) { var ta = h('textarea', { rows: 3, 'aria-label': 'New ' + label, placeholder: 'Type the new ' + label + '…' }); addBox.hidden = false; addBox.replaceChildren(h('h2.sub', 'New ' + label + ' below'), ta, h('div.actions', [h('button.btn.small', { type: 'button', onclick: function () { stopLive(true); post({ type: 'extra', key: sel.key, op: 'add', tag: tag, value: ta.value.replace(/&/g, '&amp;').replace(/</g, '&lt;') }, 'Added and live.'); } }, 'Add to the page')])); ta.focus(); };
          kids.push(h('div.card', [h('h2', isBtn ? 'Edit button' : t.tag === 'h1' ? 'Edit main heading' : /^h\d$/.test(t.tag) ? 'Edit heading' : t.tag === 'li' ? 'Edit list item' : 'Edit text'),
            h('p.hint', t.tag === 'h1' ? 'Type in the preview. This is the page’s main heading; Google gives it a lot of weight, so keep the main keyword in it.' : 'Type directly in the preview (orange outline). Select words to make them bold or a link.'), isBtn ? null : tools(),
            isBtn ? field('Where the button goes', href, 'For example /contact/ or tel:2892337221 or https://…') : null,
            h('div.actions', [h('button.btn', { type: 'button', onclick: function () { var body = { type: 'text', key: sel.key, value: live.innerHTML }; if (isBtn) body.href = href.value; post(body, 'Saved and live.'); } }, 'Save'), cancelBtn(), t.changed ? h('button.link.danger', { type: 'button', onclick: function () { stopLive(true); post({ type: 'text', key: sel.key, reset: true }, 'Back to the original.'); } }, 'Back to original') : null]),
            canAdd || t.tag !== 'h1' ? h('h2.sub', 'More') : null,
            canAdd ? h('div.morebtns', t.tag === 'li' ? [h('button.btn.small.ghost', { type: 'button', onclick: function () { openAdd('li', 'list item'); } }, '+ List item below')] : [h('button.btn.small.ghost', { type: 'button', onclick: function () { openAdd('p', 'paragraph'); } }, '+ Paragraph below'), h('button.btn.small.ghost', { type: 'button', onclick: function () { openAdd('h3', 'small heading'); } }, '+ Heading below')]) : null,
            addBox,
            t.tag !== 'h1' ? h('button.btn.small.ghost', { type: 'button', onclick: function () { stopLive(true); post({ type: 'hide', key: sel.key, hidden: !t.hidden }, t.hidden ? 'Showing again on the website.' : 'Hidden from the website.'); } }, t.hidden ? 'Show this on the website again' : 'Hide this from the website') : null]));
        } else if (sel && sel.type === 'extra' && t && live) {
          kids.push(h('div.card', [h('h2', 'Edit added block'), h('p.hint', 'This block was added in the editor. Type in the preview.'), tools(),
            h('div.actions', [h('button.btn', { type: 'button', onclick: function () { post({ type: 'extra', key: sel.key, op: 'save', id: sel.id, value: live.innerHTML }, 'Saved and live.'); } }, 'Save'), cancelBtn(), h('button.link.danger', { type: 'button', onclick: function () { stopLive(true); post({ type: 'extra', key: sel.key, op: 'del', id: sel.id }, 'Block removed.'); } }, 'Delete this block')])]));
        } else if (sel && sel.type === 'img' && pg.img[sel.key]) {
          var im = pg.img[sel.key], alt = input('alt', im.alt, { 'aria-label': 'Picture description' }), file = h('input', { type: 'file', accept: 'image/jpeg,image/png,image/webp', 'aria-label': 'New picture' }), prev = h('img.edprev', { src: im.src, alt: '' });
          file.addEventListener('change', function () { var f = file.files[0]; if (!f) return; var r = new FileReader(); r.onload = function () { prev.src = r.result; }; r.readAsDataURL(f); });
          var upload = function () {
            var f = file.files[0]; if (!f) return toast('Choose a picture first.', true); if (!/^image\/(jpeg|png|webp)$/.test(f.type)) return toast('Use a JPG, PNG or WebP picture.', true);
            shrink(f).then(function (blob) { var fd = new FormData(); fd.append('path', cur); fd.append('key', sel.key); fd.append('file', blob, 'picture.jpg'); toast('Uploading…');
              return fetch('/api/admin.php?a=ed_image', { method: 'POST', credentials: 'same-origin', headers: { 'X-CSRF': state.csrf }, body: fd }).then(function (r) { return r.json(); }); })
              .then(function (x) { if (!x.ok) return toast(x.error || 'Upload failed.', true); saved('New picture is live.'); }, function () { toast('The picture could not be uploaded.', true); });
          };
          kids.push(h('div.card', [h('h2', 'Edit picture'), prev, field('Description of the picture', alt, 'Say what is in the picture. Google and screen readers read this.'), h('div.actions', [h('button.btn.small', { type: 'button', onclick: function () { post({ type: 'img', key: sel.key, value: alt.value }, 'Description saved.'); } }, 'Save description')]),
            h('h2.sub', 'Replace the picture'), file, h('p.hint', 'JPG, PNG or WebP. It is resized and optimised automatically.'), h('div.actions', [h('button.btn.small', { type: 'button', onclick: upload }, 'Upload and replace'), im.changed ? h('button.link.danger', { type: 'button', onclick: function () { post({ type: 'img', key: sel.key, reset: true }, 'Back to the original picture.'); } }, 'Back to original') : null, cancelBtn()])]));
        } else kids.push(h('div.card', [h('h2', 'Nothing selected'), h('p.empty', 'Click a heading, paragraph, button or picture in the preview. Editable items get a blue dashed outline when you point at them.')]));
        var hid = Object.keys(pg.text).filter(function (k) { return pg.text[k].hidden; });
        if (hid.length) kids.push(h('div.card', [h('h2', 'Hidden on this page (' + hid.length + ')'), h('ul.list', hid.map(function (k) { var tmp = document.createElement('div'); tmp.innerHTML = pg.text[k].html; return h('li', [tmp.textContent.slice(0, 70) + ' ', h('button.link', { type: 'button', onclick: function () { stopLive(true); post({ type: 'hide', key: k, hidden: false }, 'Showing again on the website.'); } }, 'Show again')]); }))]));
        var ti = input('title', pg.title), de = h('textarea', { name: 'desc', rows: 3 }, pg.desc);
        var seo = function (type, el, msg, reset) { stopLive(true); post(reset ? { type: type, reset: true } : { type: type, value: el.value }, msg); };
        kids.push(h('div.card', [h('h2', 'How this page looks on Google'), h('div.gprev', [h('span', location.host + (cur === '/' ? '' : ' › ' + cur.replace(/^\/|\/$/g, '').replace(/\//g, ' › '))), h('b', pg.title), h('p', pg.desc)]), field('Page title', ti), counter(ti, 60), h('div.actions', [h('button.btn.small', { type: 'button', onclick: function () { seo('title', ti, 'Title saved.'); } }, 'Save title'), pg.title_changed ? h('button.link.danger', { type: 'button', onclick: function () { seo('title', ti, 'Back to the original title.', true); } }, 'Back to original') : null]),
          field('Description under the title', de), counter(de, 155), h('div.actions', [h('button.btn.small', { type: 'button', onclick: function () { seo('desc', de, 'Description saved.'); } }, 'Save description'), pg.desc_changed ? h('button.link.danger', { type: 'button', onclick: function () { seo('desc', de, 'Back to the original description.', true); } }, 'Back to original') : null])]));
        var g = kids[kids.length - 1].querySelector('.gprev'); ti.addEventListener('input', function () { g.querySelector('b').textContent = ti.value; }); de.addEventListener('input', function () { g.querySelector('p').textContent = de.value; });
        panel.replaceChildren.apply(panel, kids);
      }
      // make big phone photos small enough to upload anywhere
      function shrink(f) { return new Promise(function (ok, bad) { var r = new FileReader(); r.onerror = bad; r.onload = function () { var i = new Image(); i.onerror = bad; i.onload = function () { var s = Math.min(1, 2000 / i.naturalWidth), c = document.createElement('canvas'); c.width = Math.round(i.naturalWidth * s); c.height = Math.round(i.naturalHeight * s); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); c.toBlob(function (b) { b ? ok(b) : bad(); }, 'image/jpeg', 0.9); }; i.src = r.result; }; r.readAsDataURL(f); }); }
      loadPages();
    },
    customers: function (m) {
      var q = '';
      function load() {
        api('customers').then(function (j) {
          if (!j.ok) return page(m, 'Website members', [h('p.err', j.error)]);
          var draw = function () {
            var n = q.toLowerCase(), list = j.customers.filter(function (c) { return !n || [c.name, c.email, c.phone].join(' ').toLowerCase().indexOf(n) >= 0; });
            var op = function (c, o, msg) { return function () { api('customer_update', { id: c.id, op: o }).then(function (x) { toast(x.ok ? msg : x.error, !x.ok); if (x.ok) load(); }); }; };
            var search = h('input.search', { type: 'search', placeholder: 'Search name, email, phone', 'aria-label': 'Search members', value: q, oninput: function () { q = this.value; var pos = this.selectionStart; draw(); var s = m.querySelector('.search'); s.focus(); s.setSelectionRange(pos, pos); } });
            var csv = function () { var esc = function (v) { v = String(v == null ? '' : v); if (/^[=+\-@]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; }; var out = ['name,email,phone,email confirmed,wants promotions,joined'].concat(list.map(function (c) { return [c.name, c.email, c.phone, c.verified ? 'yes' : 'no', c.marketing ? 'yes' : 'no', c.created].map(esc).join(','); })).join('\r\n'); var a = h('a', { href: URL.createObjectURL(new Blob(['﻿' + out], { type: 'text/csv' })), download: 'website-members.csv' }); document.body.appendChild(a); a.click(); a.remove(); };
            page(m, 'Website members', [h('p.hello', 'Customers who created an account on the website. They see their own quotes and invoices once their email is confirmed, plus your promotions.'),
              h('div.tiles', [['Members', j.customers.length], ['Email confirmed', j.customers.filter(function (c) { return c.verified; }).length], ['Want promotions', j.customers.filter(function (c) { return c.marketing; }).length]].map(function (t) { return h('div.tile', [h('b', String(t[1])), h('span', t[0])]); })),
              h('div.toolbar', [search, h('button.btn.small.ghost', { type: 'button', onclick: csv }, 'Download CSV')]),
              list.length ? h('div.card.flush', [h('div.scroll', [h('table.data.docs', [h('thead', [h('tr', ['Member', 'Phone', 'Email', 'Promotions', 'Joined', 'Last sign-in', ''].map(function (t) { return h('th', t); }))]), h('tbody', list.map(function (c) {
                return h('tr' + (c.disabled ? '.dim' : ''), [h('td', [h('b', c.name), h('small', c.email)]), h('td', c.phone || '—'), h('td', [h('span.pill.' + (c.verified ? 'paid' : 'partial'), c.verified ? 'Confirmed' : 'Not confirmed')]), h('td', c.marketing ? 'Yes' : 'No'), h('td', when(c.created)), h('td', when(c.last_login)),
                  h('td', [c.verified ? null : h('button.link', { type: 'button', title: 'Only do this when you are sure the email belongs to this customer', onclick: op(c, 'verify', 'Email marked as confirmed.') }, 'Confirm by hand'), ' ', h('button.link', { type: 'button', onclick: op(c, c.disabled ? 'enable' : 'disable', 'Saved.') }, c.disabled ? 'Turn back on' : 'Turn off'), ' ', h('button.link.danger', { type: 'button', onclick: function () { if (!this.dataset.sure) { this.dataset.sure = 1; this.textContent = 'Click again to delete'; return; } op(c, 'delete', 'Member deleted.')(); } }, 'Delete')])]);
              }))])])]) : h('p.empty', j.customers.length ? 'Nothing matches.' : 'No members yet. Customers sign up from the person icon at the top of the website.')]);
          };
          draw();
        });
      }
      load();
    },
    promos: function (m) {
      function load() {
        api('promos').then(function (j) {
          if (!j.ok) return page(m, 'Promotions', [h('p.err', j.error)]);
          var today = new Date().toISOString().slice(0, 10);
          function editor(p) {
            var f = h('form.card', [h('h2', p.id ? 'Edit promotion' : 'New promotion'), field('Title', input('title', p.title, { required: true, placeholder: 'e.g. 10% off drain cleaning this winter' })), field('Details', h('textarea', { name: 'text', rows: 3, placeholder: 'What the customer gets and any conditions' }, p.text)),
              h('div.grid', [field('Promo code', input('code', p.code, { placeholder: 'Optional' })), field('Starts', input('starts', p.starts, { type: 'date' })), field('Ends', input('ends', p.ends, { type: 'date' }))]), h('label.check', [h('input', { type: 'checkbox', name: 'active', checked: p.active !== false }), 'Show this to signed-in customers']), h('p.err', { role: 'alert' }),
              h('div.actions', [h('button.btn', { type: 'submit' }, 'Save promotion'), p.id ? h('button.link', { type: 'button', onclick: load }, 'Cancel') : null])]);
            return submitter(f, 'promos', { id: p.id || '', op: 'save' }, function () { toast('Promotion saved.'); load(); });
          }
          page(m, 'Promotions', [h('p.hello', 'Offers shown to customers after they sign in to their account on the website.'),
            j.promos.length ? h('div.card.flush', [h('div.scroll', [h('table.data.docs', [h('thead', [h('tr', ['Promotion', 'Code', 'Starts', 'Ends', 'Status', ''].map(function (t) { return h('th', t); }))]), h('tbody', j.promos.map(function (p) {
              var live = p.active && (!p.ends || p.ends >= today) && (!p.starts || p.starts <= today);
              return h('tr', [h('td', [h('b', p.title), h('small', p.text.slice(0, 90))]), h('td', p.code || '—'), h('td', p.starts || '—'), h('td', p.ends || '—'), h('td', [h('span.pill.' + (live ? 'paid' : 'void'), live ? 'Showing' : !p.active ? 'Off' : p.ends && p.ends < today ? 'Ended' : 'Not started')]),
                h('td', [h('button.link', { type: 'button', onclick: function () { var slot = m.querySelector('.promoform'); slot.replaceChildren(editor(p)); slot.scrollIntoView({ block: 'center' }); } }, 'Edit'), ' ', h('button.link.danger', { type: 'button', onclick: function () { if (!this.dataset.sure) { this.dataset.sure = 1; this.textContent = 'Click again to delete'; return; } api('promos', { id: p.id, op: 'delete' }).then(function () { toast('Promotion deleted.'); load(); }); } }, 'Delete')])]);
            }))])])]) : h('p.empty', 'No promotions yet.'),
            h('div.promoform', [editor({ title: '', text: '', code: '', starts: '', ends: '', active: true })])]);
        });
      }
      load();
    },
    seo: function (m) {
      var month = new Date().toISOString().slice(0, 7), audit = null;
      function pct(now, prev) { if (!prev) return now ? 'new' : '—'; var p = Math.round((now - prev) / prev * 100); return (p > 0 ? '▲ +' : p < 0 ? '▼ ' : '') + p + '%'; }
      function runAudit(btn, out) {
        btn.disabled = true; out.replaceChildren(h('p.loading', 'Checking every page…'));
        fetch('/sitemap.xml', { cache: 'no-store' }).then(function (r) { return r.text(); }).then(function (xml) {
          var urls = (xml.match(/<loc>[^<]+<\/loc>/g) || []).map(function (x) { return new URL(x.replace(/<\/?loc>/g, '')).pathname; }), issues = [], ok = 0, titles = {}, descs = {};
          return urls.reduce(function (chain, path) { return chain.then(function () { return fetch(path, { cache: 'no-store' }).then(function (r) { return r.text().then(function (t) { return [r.status, t]; }); }).then(function (x) {
            var bad = [], d = new DOMParser().parseFromString(x[1], 'text/html'), add = function (s) { bad.push(s); issues.push({ page: path, issue: s }); };
            if (x[0] !== 200) add('Page answers with code ' + x[0]);
            var t = (d.title || '').trim(), de = (d.querySelector('meta[name=description]') || {}).content || '', c = (d.querySelector('link[rel=canonical]') || {}).href || '', rb = (d.querySelector('meta[name=robots]') || {}).content || '';
            if (!t) add('No page title'); else { if (t.length > 62) add('Title is long (' + t.length + ' characters; aim for 60)'); if (titles[t]) add('Same title as ' + titles[t]); titles[t] = path; }
            if (!de) add('No Google description'); else { if (de.length > 162) add('Description is long (' + de.length + '; aim for 155)'); if (de.length < 70) add('Description is short (' + de.length + ')'); if (descs[de]) add('Same description as ' + descs[de]); descs[de] = path; }
            var h1 = d.querySelectorAll('h1').length; if (h1 !== 1) add(h1 ? h1 + ' main headings (should be 1)' : 'No main heading');
            if (!c) add('No canonical address'); else if (new URL(c).pathname !== path) add('Canonical points to another page');
            if (/noindex/i.test(rb)) add('Hidden from Google (noindex)');
            var ld = d.querySelectorAll('script[type="application/ld+json"]'); if (!ld.length) add('No structured data'); else [].forEach.call(ld, function (s) { try { JSON.parse(s.textContent); } catch (e) { add('Structured data has an error'); } });
            var noalt = [].filter.call(d.querySelectorAll('main img'), function (i) { return !i.hasAttribute('alt'); }).length; if (noalt) add(noalt + ' picture(s) without a description');
            var words = ((d.querySelector('main') || d.body).textContent || '').trim().split(/\s+/).length; if (words < 150) add('Thin content (' + words + ' words)');
            if (!bad.length) ok++;
          }); }); }, Promise.resolve()).then(function () { return { pages: urls.length, ok: ok, issues: issues }; });
        }).then(function (res) {
          audit = res; btn.disabled = false;
          out.replaceChildren(h('p' + (res.issues.length ? '.err' : '.ok'), res.ok + ' of ' + res.pages + ' pages passed every check.'), res.issues.length ? h('div.scroll', [h('table.data', [h('thead', [h('tr', [h('th', 'Page'), h('th', 'To fix')])]), h('tbody', res.issues.map(function (i) { return h('tr', [h('td', i.page), h('td', i.issue)]); }))])]) : null, h('p.hint', 'Press “Save report” to include this check in the report.'));
        }, function () { btn.disabled = false; out.replaceChildren(h('p.err', 'The check could not run. Try again.')); });
      }
      function load() {
        api('report', null, '&month=' + month).then(function (j) {
          if (!j.ok) return page(m, 'SEO report', [h('p.err', j.error)]);
          var A = j.auto, S = A.stats, P = A.prev_stats, L = A.leads, PL = A.prev_leads, sv = j.saved || {}, v = function (k) { return sv[k] == null ? '' : sv[k]; };
          audit = null;
          var months = []; for (var i = 0; i < 14; i++) { var d = new Date(); d.setDate(1); d.setMonth(d.getMonth() - i); months.push(d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2)); }
          var pick = h('select', { 'aria-label': 'Month', onchange: function () { month = this.value; load(); } }, months.map(function (x) { return h('option', { value: x, selected: x === month }, new Date(x + '-15').toLocaleDateString('en-CA', { month: 'long', year: 'numeric' }) + (j.months.indexOf(x) >= 0 ? ' · saved' : '')); }));
          var auditOut = h('div', sv.audit ? [h('p.hint', 'Last saved check: ' + sv.audit.ok + ' of ' + sv.audit.pages + ' pages passed (' + when(sv.audit.at) + ').')] : null), auditBtn = h('button.btn.small.ghost', { type: 'button', onclick: function () { runAudit(auditBtn, auditOut); } }, 'Run the website health check');
          var num = function (name, label, hint, step) { return field(label, input(name, v(name), { type: 'number', min: '0', step: step || '1' }), hint); };
          var f = h('form', [
            h('div.card', [h('h2', 'Summary for the customer'), field('In two or three sentences: how did the month go?', h('textarea', { name: 'summary', rows: 3, placeholder: 'e.g. Visits from Google grew for the second month, led by the new North York and Scarborough pages…' }, v('summary')))]),
            h('div.card', [h('h2', 'Google Search Console'), h('p.hint', 'Copy these from Search Console → Performance, with the date range set to this month.'), h('div.grid', [num('gsc_clicks', 'Total clicks'), num('gsc_impressions', 'Total impressions'), num('gsc_position', 'Average position', null, '0.1'), num('pages_indexed', 'Pages indexed', 'Search Console → Pages')]),
              field('Top search terms', h('textarea', { name: 'queries', rows: 5, placeholder: 'One per line: search term | clicks | position\nplumber north york | 14 | 8.2' }, v('queries')))]),
            h('div.card', [h('h2', 'Google Business Profile'), h('p.hint', 'From the profile’s Performance page. Leave empty if you do not have access.'), h('div.grid', [num('gbp_views', 'Profile views'), num('gbp_calls', 'Calls'), num('gbp_directions', 'Direction requests'), num('reviews', 'Number of reviews'), num('rating', 'Average rating', null, '0.1')])]),
            h('div.card', [h('h2', 'Website health check'), h('p.hint', 'Checks every page in the sitemap for title, description, heading, canonical, structured data, picture descriptions and thin content.'), auditBtn, auditOut]),
            h('div.card', [h('h2', 'Work and plan'), field('Work completed this month', h('textarea', { name: 'work', rows: 6, placeholder: 'One item per line' }, v('work'))), field('Plan for next month', h('textarea', { name: 'plan', rows: 5, placeholder: 'One item per line' }, v('plan')))]),
            h('p.err', { role: 'alert' }), h('div.actions', [h('button.btn', { type: 'submit' }, 'Save report'), j.link ? h('a.btn.ghost', { href: j.link, target: '_blank', rel: 'noopener' }, 'Open the report / PDF') : null, j.link ? h('button.btn.ghost', { type: 'button', onclick: function () { (navigator.clipboard ? navigator.clipboard.writeText(j.link) : Promise.reject()).then(function () { toast('Report link copied.'); }, function () { toast(j.link); }); } }, 'Copy link for the customer') : null])]);
          f.addEventListener('submit', function (ev) { ev.preventDefault(); var body = formData(f); body.month = month; if (audit) body.audit = audit; var btn = f.querySelector('button[type=submit]'); btn.disabled = true;
            api('report', body).then(function (x) { btn.disabled = false; if (!x.ok) { f.querySelector('.err').textContent = x.error; return; } toast('Report saved.'); load(); }); });
          var tiles = [['Page views', S.views, P.views], ['Visits from search engines', S.search, P.search], ['Website requests', L.requests, PL.requests], ['Estimate requests', L.estimate, PL.estimate], ['Quotes sent', L.quotes, PL.quotes], ['New website members', L.members, PL.members]];
          page(m, 'SEO report', [h('p.hello', 'One report per month for the customer. The website numbers fill in by themselves; add the Google numbers and your notes, save, and send the link or the PDF.'),
            h('div.toolbar', [pick, sv.saved ? h('small', 'Saved ' + when(sv.saved) + ' by ' + sv.by) : h('small', 'Not saved yet')]),
            h('div.tiles', tiles.map(function (t) { return h('div.tile', [h('b', String(t[1])), h('span', t[0]), h('small', pct(t[1], t[2]) + ' vs last month')]); })),
            h('div.cols', [h('div.card', [h('h2', 'Top pages this month'), bars(entries(S.pages))]), h('div.card', [h('h2', 'Where visitors came from'), bars(entries(S.refs))])]), f]);
        });
      }
      load();
    },
    comments: function (m) {
      function load() {
        api('comments').then(function (j) {
          if (!j.ok) return page(m, 'Blog comments', [h('p.err', j.error)]);
          page(m, 'Blog comments', [j.comments.length ? h('div', j.comments.map(function (c) {
            function op(o, label, cls) { return h('button.' + (cls || 'btn.small.ghost'), { type: 'button', onclick: function () { api('comment_update', { post: c.post, id: c.id, op: o }).then(function (x) { if (x.ok) { toast('Done.'); load(); } else toast(x.error, true); }); } }, label); }
            return h('div.card.req' + (c.hidden ? '.dim' : ''), [h('header', [h('b', c.name), c.hidden ? h('span.pill.spam', 'Hidden') : h('span.pill.done', 'Visible'), h('small', when(c.time) + ' · ' + c.post)]), c.email ? h('p.contact', c.email) : null, h('p.msg', c.text), h('div.actions', [c.hidden ? op('show', 'Show on website') : op('hide', 'Hide from website'), op('delete', 'Delete', 'link.danger')])]);
          })) : h('p.empty', 'No comments yet.')]);
        });
      }
      load();
    },
    members: function (m) {
      function load() {
        api('members').then(function (j) {
          if (!j.ok) return page(m, 'Members & roles', [h('p.err', j.error)]);
          var rows = j.members.map(function (u) {
            var self = u.id === state.user.id;
            var sel = h('select', { 'aria-label': 'Role for ' + u.name, disabled: self, onchange: function () { api('member_update', { id: u.id, role: this.value }).then(function (x) { toast(x.ok ? 'Role changed.' : x.error, !x.ok); load(); }); } }, entries(ROLE).map(function (r) { return h('option', { value: r[0], selected: r[0] === u.role }, r[1]); }));
            return h('tr' + (u.disabled ? '.dim' : ''), [h('td', [h('b', u.name + (self ? ' (you)' : '')), h('small', u.email)]), h('td', [sel]), h('td', when(u.last_login)), h('td', self ? '' : [
              h('button.link', { type: 'button', onclick: function () { api('member_update', { id: u.id, disabled: !u.disabled }).then(function (x) { toast(x.ok ? 'Saved.' : x.error, !x.ok); load(); }); } }, u.disabled ? 'Turn back on' : 'Turn off'), ' ',
              h('button.link.danger', { type: 'button', onclick: function () { if (!this.dataset.sure) { this.dataset.sure = 1; this.textContent = 'Click again to remove'; return; } api('member_delete', { id: u.id }).then(function (x) { toast(x.ok ? 'Member removed.' : x.error, !x.ok); load(); }); } }, 'Remove')])]);
          });
          var out = h('div.invite-out');
          var f = h('form.card', [h('h2', 'Invite a member'), h('div.grid', [field('Name', input('name', '', { required: true })), field('Email', input('email', '', { type: 'email', required: true })), field('Role', h('select', { name: 'role' }, entries(ROLE).map(function (r) { return h('option', { value: r[0], selected: r[0] === 'staff' }, r[1]); })))]), h('p.err', { role: 'alert' }), h('button.btn', { type: 'submit' }, 'Create invitation link'), out]);
          submitter(f, 'invite', null, function (x) {
            var box = input('link', x.link, { readonly: true, 'aria-label': 'Invitation link' });
            out.replaceChildren(h('p', 'Invitation created. Send this link to the person. It works once and expires in 7 days. It will not be shown again.'), h('div.row', [box, h('button.btn.small', { type: 'button', onclick: function () { box.select(); (navigator.clipboard ? navigator.clipboard.writeText(x.link) : Promise.reject()).then(function () { toast('Link copied.'); }, function () { document.execCommand('copy'); }); } }, 'Copy')]));
            f.reset();
          });
          page(m, 'Members & roles', [
            h('div.card', [h('h2', 'Members (' + j.members.length + ')'), h('div.scroll', [h('table', [h('thead', [h('tr', [h('th', 'Member'), h('th', 'Role'), h('th', 'Last sign-in'), h('th', '')])]), h('tbody', rows)])])]),
            j.invites.length ? h('div.card', [h('h2', 'Open invitations'), h('ul.list', j.invites.map(function (i) { return h('li', [h('b', i.name || i.email), ' · ', i.email, ' · ', ROLE[i.role], ' · expires ', when(i.expires), ' ', h('button.link.danger', { type: 'button', onclick: function () { api('invite_cancel', { id: i.id }).then(load); } }, 'Cancel')]); }))]) : null,
            f,
            h('div.card', [h('h2', 'What each role can do'), h('ul.list', entries(ROLE).map(function (r) { return h('li', [h('b', r[1] + ': '), ROLE_HELP[r[0]]]); }))])]);
        });
      }
      load();
    },
    settings: function (m) {
      api('settings').then(function (j) {
        if (!j.ok) return page(m, 'Business settings', [h('p.err', j.error)]);
        var s = j.settings;
        function ta(name, rows) { return h('textarea', { name: name, rows: rows }, s[name]); }
        var f = h('form', [
          h('div.card', [h('h2', 'Name, address, phone'), h('div.grid', [field('Business name', input('business_name', s.business_name)), field('Phone', input('phone', s.phone, { type: 'tel' })), field('Public email', input('email', s.email, { type: 'email' }))]), field('Address', ta('address', 2))]),
          h('div.card', [h('h2', 'Hours & areas'), field('Hours', ta('hours', 3), 'One line per day or range.'), field('Service areas', ta('service_areas', 3), 'Cities and neighbourhoods, separated by commas.')]),
          h('div.card', [h('h2', 'Website forms'), h('div.grid', [field('Send new requests to', input('notify_email', s.notify_email, { type: 'email' }), 'Leave empty to keep requests only in this panel.'), field('Send from', input('from_email', s.from_email, { type: 'email' }), 'A mailbox on this website’s own domain.')]), h('label.check', [h('input', { type: 'checkbox', name: 'comments_open', checked: !!s.comments_open }), 'Visitors can leave comments on blog articles'])]),
          h('div.card', [h('h2', 'Quotes & invoices'), h('div.grid', [field('HST number', input('hst_number', s.hst_number), 'Printed on invoices.'), field('HST %', input('tax_rate', s.tax_rate, { type: 'number', step: '0.01', min: '0', max: '30', placeholder: '13' }))]), field('Standard terms on quotes', ta('quote_note', 3), 'For example how long the price is valid and what it covers.'), field('Standard terms on invoices', ta('invoice_note', 3), 'For example how to pay (e-transfer address) and when payment is due.')]),
          h('div.card', [h('h2', 'Profiles'), h('div.grid', [field('Google reviews link', input('google_reviews_url', s.google_reviews_url, { type: 'url', placeholder: 'https://' })), field('Facebook', input('facebook_url', s.facebook_url, { type: 'url', placeholder: 'https://' })), field('Instagram', input('instagram_url', s.instagram_url, { type: 'url', placeholder: 'https://' }))])]),
          h('p.err', { role: 'alert' }), h('button.btn', { type: 'submit' }, 'Save settings')]);
        submitter(f, 'settings', null, function () { toast('Settings saved.'); });
        page(m, 'Business settings', [f]);
      });
    },
    account: function (m) {
      var f = h('form.card', [h('h2', 'Change password'), field('Current password', input('current', '', { type: 'password', required: true, autocomplete: 'current-password' })), field('New password', input('new', '', { type: 'password', required: true, minlength: 10, autocomplete: 'new-password' }), 'At least 10 characters, with letters and numbers.'), field('Repeat the new password', input('again', '', { type: 'password', required: true, autocomplete: 'new-password' })), h('p.err', { role: 'alert' }), h('button.btn', { type: 'submit' }, 'Change password')]);
      f.addEventListener('submit', function (ev) { if (f.elements['new'].value !== f.elements.again.value) { ev.preventDefault(); ev.stopImmediatePropagation(); f.querySelector('.err').textContent = 'The two new passwords are not the same.'; } });
      submitter(f, 'password', null, function () { f.reset(); toast('Password changed. Other devices were signed out.'); });
      page(m, 'My account', [h('div.card', [h('h2', 'Profile'), h('ul.list', [h('li', [h('b', 'Name: '), state.user.name]), h('li', [h('b', 'Email: '), state.user.email]), h('li', [h('b', 'Role: '), ROLE[state.user.role] + ' — ' + ROLE_HELP[state.user.role]])])]), f]);
    }
  };

  function boot() {
    var mt = location.hash.match(/^#invite=([a-f0-9]{48})$/);
    api('me').then(function (j) {
      if (!j.ok) return authShell('Admin is unavailable', j.error, h('div'));
      state.user = j.user; state.perms = j.perms || []; state.csrf = j.csrf;
      if (mt && !j.user) return inviteScreen(mt[1]);
      if (!j.user) return loginScreen(j.setup);
      if (mt) history.replaceState(null, '', '/admin/');
      go(VIEWS[state.view] ? state.view : 'dashboard');
    });
  }
  // a setup or invitation link pasted into an already-open admin tab only changes the #part, so start again
  window.addEventListener('hashchange', function () { if (/^#invite=/.test(location.hash)) boot(); });
  boot();
})();
