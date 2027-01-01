// The feedback form (render-product-pages.py, `feedback` block). The form
// ships hidden; this shows it, fills it in from the link, and sends it.
//
// LINK CONTRACT: /feedback/?app=<id>&type=<feedback|bug|feature>&v=<version>.
// Shipped apps carry it, so it never changes. Every part is optional and a
// bad value is ignored.
//
// The limits below mirror the endpoint (Project-626Labs, functions/src/
// domains/siteFeedback/validate.ts), which decides; here they only save a
// round trip. The message stays in the box until the server confirms it.
(function () {
  'use strict';
  var form = document.querySelector('form.feedback');
  if (!form || !window.fetch) return;

  var MIN = 10;
  var MIN_ELAPSED_MS = 3000;
  var TIMEOUT_MS = 20000;
  var VERSION = /^[0-9A-Za-z][0-9A-Za-z .+_()-]{0,39}$/;
  var PROMPTS = {
    feedback: "What's on your mind?",
    bug: 'What were you doing, and what happened?',
    feature: 'What would you like it to do?'
  };
  var FAILED = "That didn't send. Your text is still here. Try again, or copy it and email us.";

  var app = form.elements.app;
  var message = form.elements.message;
  var version = form.elements.version;
  var platform = form.elements.platform;
  var details = form.querySelector('#fb-details');
  var prompt = form.querySelector('label[for="fb-message"]');
  var problem = form.querySelector('.problem');
  var button = form.querySelector('button[type="submit"]');
  var sent = document.querySelector('.feedback-sent');
  var openedAt = performance.now();
  var linkedApp = null; // the app whose version the link filled in
  var sending = false;

  function kind() { return form.elements.type.value; }

  function update() {
    prompt.textContent = PROMPTS[kind()];
    // A version from the link is shown for every kind, so nothing is sent unseen.
    details.hidden = !(kind() === 'bug' || linkedApp);
  }

  function setError(field, text) {
    form.querySelector('#' + field.id + '-err').textContent = text;
    if (text) field.setAttribute('aria-invalid', 'true');
    else field.removeAttribute('aria-invalid');
  }

  function check() {
    var bad = [];
    function rule(field, ok, text) {
      setError(field, ok ? '' : text);
      if (!ok) bad.push({ field: field, name: text.split(':')[0] });
    }
    rule(app, app.value !== '', 'App: pick one from the list.');
    rule(message, message.value.trim().length >= MIN, 'Message: write at least ' + MIN + ' characters.');
    var v = version.value.trim();
    rule(version, details.hidden || v === '' || VERSION.test(v), 'App version: use something like 1.48.0, or leave it empty.');
    return bad;
  }

  function fromLink() {
    var q = new URLSearchParams(location.search);
    var id = q.get('app');
    if (id && Array.prototype.some.call(app.options, function (o) { return o.value === id; })) app.value = id;
    var type = q.get('type');
    if (Object.prototype.hasOwnProperty.call(PROMPTS, type)) form.elements.type.value = type;
    var v = (q.get('v') || '').trim();
    if (app.value && VERSION.test(v)) { version.value = v; linkedApp = app.value; }
  }

  function post(body) {
    var abort = new AbortController();
    var timer = setTimeout(function () { abort.abort(); }, TIMEOUT_MS);
    return fetch(form.getAttribute('data-endpoint'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'omit',
      body: JSON.stringify(body),
      signal: abort.signal
    }).then(function (r) {
      return r.json().then(function (d) { return { status: r.status, data: d || {} }; });
    }).finally(function () { clearTimeout(timer); });
  }

  function answer(r) {
    if (r.status === 201 && r.data.reference) {
      sent.querySelector('code').textContent = r.data.reference;
      message.value = '';
      form.hidden = true;
      sent.hidden = false;
      sent.focus();
      return;
    }
    // A password in the text, or a limit: the server's own words say what to do.
    if ((r.status === 422 || r.status === 429) && r.data.message) problem.textContent = r.data.message;
    else problem.textContent = FAILED;
    if (r.status === 422) message.focus();
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (sending) return;
    problem.textContent = '';
    var bad = check();
    if (bad.length) {
      problem.textContent = 'Check this first: ' + bad.map(function (b) { return b.name.toLowerCase(); }).join(', ') + '.';
      bad[0].field.focus();
      return;
    }
    var body = { app: app.value, type: kind(), message: message.value, leaveEmpty: form.elements.leaveEmpty.value };
    if (!details.hidden) {
      if (version.value.trim()) body.version = version.value.trim();
      if (platform.value) body.platform = platform.value;
    }
    sending = true;
    button.disabled = true;
    button.textContent = 'Sending';
    // The server quietly drops anything faster than 3 seconds as a script.
    // A person who pastes and sends at once waits out the rest of it here.
    var wait = Math.max(0, MIN_ELAPSED_MS + 100 - (performance.now() - openedAt));
    new Promise(function (done) { setTimeout(done, wait); })
      .then(function () {
        body.elapsedMs = Math.round(performance.now() - openedAt);
        return post(body);
      })
      .then(answer, function () { problem.textContent = FAILED; })
      .then(function () {
        sending = false;
        button.disabled = false;
        button.textContent = 'Send';
      });
  });

  form.addEventListener('change', function (ev) {
    if (ev.target === app && linkedApp && app.value !== linkedApp) {
      // The link's version belongs to the app it came from.
      version.value = '';
      setError(version, '');
      linkedApp = null;
    }
    update();
  });
  form.addEventListener('input', function (ev) {
    if (ev.target.getAttribute('aria-invalid')) setError(ev.target, '');
  });
  sent.querySelector('button').addEventListener('click', function () {
    sent.hidden = true;
    form.hidden = false;
    message.focus();
  });

  fromLink();
  update();
  form.hidden = false;
})();
