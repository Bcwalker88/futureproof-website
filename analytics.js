/* Future Proof - GA4 analytics events.
 * The gtag() loader/config is in each page's <head> (_partials/gtag.html).
 *
 * Google Ads status (Dec 2026):
 *  - Google Ads tag and Ads conversion calls remain intentionally disabled (no paid campaigns).
 *  - Future-ready: when paid campaigns start, either (a) link GA4 <-> Google Ads and import the
 *    GA4 key event 'generate_lead' directly (recommended, zero code changes), or (b) add a single
 *    conversion dispatch inside onGenuineLead() below without modifying any HTML page.
 *
 * What is measured (GA4, genuine customer visits only):
 *  - click_to_call : someone tapped/clicked a phone link. This is INTENT, not a completed call.
 *  - form_start    : first interaction with a quote form.
 *  - gbp_link_click: click on the footer "Read our Google reviews" link (only once GBP_URL is set).
 *  - generate_lead : fired on thankyou.html ONLY after a genuine (non-test) form submission in this
 *                    browser tab, exactly once, with a unique transaction_id.
 *
 * Test enquiry exclusion (?fp_test=1):
 *  - Opening any page with ?fp_test=1 (persists for this tab; ?fp_test=0 clears it) labels the
 *    Formspree email as a test AND completely excludes the session and submission from GA4
 *    generate_lead, form_start and click_to_call reporting so test enquiries never inflate lead counts.
 *
 * Privacy: only fixed page labels and page paths (no query string) are added. Nothing typed into a
 * form is sent except the Service dropdown choice (a fixed list); name, phone, email, address and
 * suburb fields never are.
 */
(function () {
  'use strict';

  var CFG = {
    LEAD_KEY: 'fp_pending_lead',
    LEAD_MAX_AGE_MS: 30 * 60 * 1000
  };

  function store(kind) {
    try { return window[kind]; } catch (e) { return null; }
  }

  // Controlled test mode: open any page with ?fp_test=1 (persists for this tab).
  // Formspree emails are clearly labelled as tests and GA4 conversion events are suppressed.
  var TEST = (function () {
    var ss = store('sessionStorage');
    var m = /[?&]fp_test=([01])/.exec(window.location.search);
    try {
      if (m && ss) { if (m[1] === '1') ss.setItem('fp_test', '1'); else ss.removeItem('fp_test'); }
      return !!(ss && ss.getItem('fp_test') === '1');
    } catch (e) { return !!(m && m[1] === '1'); }
  })();

  function isTestFormValues(form) {
    if (!form) return false;
    var nameEl = form.querySelector('#name');
    var emailEl = form.querySelector('#email');
    var nameVal = nameEl ? String(nameEl.value || '').trim() : '';
    var emailVal = emailEl ? String(emailEl.value || '').trim() : '';
    return /^(?:test\s+enquiry|automated\s+test)\b/i.test(nameVal) || /^test[-_.]/i.test(emailVal);
  }

  // ---- Page context + landing page --------------------------------------------------------------------------
  var LANDING_KEY = 'fp_landing';
  var VISIT_GAP_MS = 30 * 60 * 1000;

  function clip(v, fallback) {
    v = (v == null ? '' : String(v)).replace(/[^a-z0-9_\-\/.]/gi, '').slice(0, 100);
    return v || fallback;
  }
  function cleanPath(p) {
    p = String(p || '/').split(/[?#]/)[0];
    if (p !== '/' && !/\.[a-z0-9]+$/i.test(p) && p.slice(-1) !== '/') p += '.html';
    return clip(p, '/');
  }
  function pageContext() {
    var b = document.body;
    var a = function (n, d) { return clip(b && b.getAttribute(n), d); };
    return { path: cleanPath(window.location.pathname), type: a('data-page-type', 'other'),
             service: a('data-page-service', 'general'), suburb: a('data-page-suburb', 'none') };
  }
  var PAGE = pageContext();

  var LANDING = (function () {
    var stores = [store('localStorage'), store('sessionStorage')];
    var now = Date.now(), saved = null, s = null, i;
    for (i = 0; i < stores.length && !s; i++) {
      try { stores[i].setItem('fp_probe', '1'); stores[i].removeItem('fp_probe'); s = stores[i]; } catch (e) { s = null; }
    }
    if (!s) return PAGE;
    try { saved = JSON.parse(s.getItem(LANDING_KEY) || 'null'); } catch (e) { saved = null; }
    var fresh = saved && saved.path && (now - saved.t) < VISIT_GAP_MS;
    var landing = fresh ? saved : (PAGE.type === 'thank_you' || PAGE.type === 'not_found' ? null : PAGE);
    if (!landing) return { path: '(unknown)', type: 'other', service: 'general', suburb: 'none' };
    try {
      s.setItem(LANDING_KEY, JSON.stringify({ path: landing.path, type: landing.type, service: landing.service,
                                               suburb: landing.suburb, t: now }));
    } catch (e) { /* ignore */ }
    return landing;
  })();

  function contextParams(pg) {
    pg = pg || PAGE;
    return { page_type: pg.type, page_service: pg.service, page_suburb: pg.suburb,
             entry_page: clip(LANDING.path, '(unknown)'), entry_service: clip(LANDING.service, 'general'),
             entry_suburb: clip(LANDING.suburb, 'none') };
  }
  function withContext(params, pg) {
    var c = contextParams(pg), k;
    for (k in c) if (Object.prototype.hasOwnProperty.call(c, k)) params[k] = c[k];
    return params;
  }

  function track() {
    var args = Array.prototype.slice.call(arguments);
    if (TEST) {
      if (typeof console !== 'undefined' && console.info) {
        console.info('[FPTracking] Test mode active — excluded from GA4:', args[1], args[2] || {});
      }
      return;
    }
    if (typeof window.gtag !== 'function') return;
    window.gtag.apply(window, args);
  }

  // Future-ready single dispatch point for genuine lead conversions.
  // GA4 'generate_lead' can be imported directly into Google Ads via GA4 <-> Ads linking.
  function onGenuineLead(payload, fromPage) {
    track('event', 'generate_lead', withContext(payload, fromPage));
  }

  // 1) Phone-link clicks (intent).
  function callSource(a) {
    if (a.getAttribute('data-call-source')) return a.getAttribute('data-call-source');
    var sec = a.closest('header, footer, section, aside, main, nav');
    if (!sec) return 'page';
    return sec.id || (typeof sec.className === 'string' && sec.className.split(' ')[0]) || sec.tagName.toLowerCase();
  }
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href^="tel:"]') : null;
    if (!a) return;
    track('event', 'click_to_call', withContext({
      call_source: callSource(a),
      link_url: a.getAttribute('href'),
      page_location: window.location.href
    }));
  }, true);

  // 1b) Google Business Profile link in the footer (only present once GBP_URL is set in _tools/build.py).
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-gbp-link]') : null;
    if (a) track('event', 'gbp_link_click', withContext({ link_text: clip(a.textContent.trim().replace(/\s+/g, '_'), 'link') }));
  }, true);

  // 2) Quote forms: form_start once per form.
  function formName(form) {
    return form.classList.contains('hero-quick-form') ? 'homepage_quick_quote' : 'quote_page_form';
  }
  document.addEventListener('focusin', function (e) {
    var form = e.target && e.target.closest ? e.target.closest('#quote-form') : null;
    if (!form || form.getAttribute('data-started')) return;
    form.setAttribute('data-started', '1');
    track('event', 'form_start', withContext({ form_name: formName(form) }));
  });

  // Called by script.js after Formspree confirms the submission, right before redirecting.
  window.FPTracking = {
    isTest: function () { return TEST; },
    lastExcludedTestLead: null,
    markLeadPending: function (form) {
      var ss = store('sessionStorage');
      if (!ss) return;
      var service = form && form.querySelector('#service') ? form.querySelector('#service').value : '';
      var id = 'lead-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
      var isTestLead = TEST || isTestFormValues(form);
      try {
        ss.setItem(CFG.LEAD_KEY, JSON.stringify({
          id: id,
          form: form ? formName(form) : '',
          service: service,
          t: Date.now(),
          test: isTestLead,
          page: PAGE,
          landing: LANDING
        }));
      } catch (e) { /* storage full/blocked */ }
    }
  };

  // 3) Thank-you page: record the lead once, ONLY for genuine (non-test) submissions.
  if (document.body && document.body.hasAttribute('data-lead-confirmation')) {
    var ss = store('sessionStorage');
    var lead = null;
    try { lead = ss && JSON.parse(ss.getItem(CFG.LEAD_KEY) || 'null'); } catch (e) { lead = null; }
    if (ss) { try { ss.removeItem(CFG.LEAD_KEY); } catch (e) { /* ignore */ } }
    if (lead && lead.id && (Date.now() - lead.t) < CFG.LEAD_MAX_AGE_MS) {
      if (TEST || lead.test) {
        window.FPTracking.lastExcludedTestLead = lead;
        if (typeof console !== 'undefined' && console.info) {
          console.info('[FPTracking] Test enquiry excluded from GA4 generate_lead reporting:', lead.id);
        }
      } else {
        var from = lead.page || { path: '(unknown)', type: 'other', service: 'general', suburb: 'none' };
        if (lead.landing && lead.landing.path) LANDING = lead.landing;
        onGenuineLead(
          {
            form_name: lead.form,
            service: lead.service,
            transaction_id: lead.id,
            lead_page: clip(from.path, '(unknown)')
          },
          {
            type: clip(from.type, 'other'),
            service: clip(from.service, 'general'),
            suburb: clip(from.suburb, 'none')
          }
        );
      }
    }
  }
})();
