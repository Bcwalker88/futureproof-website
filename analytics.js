/* Future Proof - GA4 analytics events.
 * The gtag() loader/config is in each page's <head> (_partials/gtag.html).
 * The Google Ads tag and Ads conversions were removed in Dec 2026 (no paid campaigns). If Ads campaigns
 * restart, import the GA4 key event generate_lead into Google Ads (GA4 <-> Ads link) instead of re-adding a tag.
 *
 * What is measured (GA4):
 *  - click_to_call : someone tapped/clicked a phone link. This is INTENT, not a completed call.
 *  - form_start    : first interaction with a quote form.
 *  - generate_lead : fired on thankyou.html ONLY after a successful form submission in this browser
 *                    tab, exactly once, with a transaction_id (unique per lead).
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

  // Controlled test mode: open any page with ?fp_test=1 (persists for this tab). GA4 events are sent with
  // debug_mode (visible in GA4 DebugView) and script.js labels the enquiry email as a test.
  // Use ?fp_test=0 to switch it off.
  var TEST = (function () {
    var ss = store('sessionStorage');
    var m = /[?&]fp_test=([01])/.exec(window.location.search);
    try {
      if (m && ss) { if (m[1] === '1') ss.setItem('fp_test', '1'); else ss.removeItem('fp_test'); }
      return !!(ss && ss.getItem('fp_test') === '1');
    } catch (e) { return !!(m && m[1] === '1'); }
  })();

  function track() {
    if (typeof window.gtag !== 'function') return;
    var args = Array.prototype.slice.call(arguments);
    if (TEST && args[0] === 'event') {
      args[2] = args[2] || {};
      args[2].debug_mode = true;
      args[2].fp_test = true;
    }
    window.gtag.apply(window, args);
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
    track('event', 'click_to_call', {
      call_source: callSource(a),
      link_url: a.getAttribute('href'),
      page_location: window.location.href
    });
  }, true);

  // 2) Quote forms: form_start once per form.
  function formName(form) {
    return form.classList.contains('hero-quick-form') ? 'homepage_quick_quote' : 'quote_page_form';
  }
  document.addEventListener('focusin', function (e) {
    var form = e.target && e.target.closest ? e.target.closest('#quote-form') : null;
    if (!form || form.getAttribute('data-started')) return;
    form.setAttribute('data-started', '1');
    track('event', 'form_start', { form_name: formName(form) });
  });

  // Called by script.js after Formspree confirms the submission, right before redirecting.
  window.FPTracking = {
    isTest: function () { return TEST; },
    markLeadPending: function (form) {
      var ss = store('sessionStorage');
      if (!ss) return;
      var service = form && form.querySelector('#service') ? form.querySelector('#service').value : '';
      var id = 'lead-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 8);
      try {
        ss.setItem(CFG.LEAD_KEY, JSON.stringify({ id: id, form: form ? formName(form) : '', service: service, t: Date.now() }));
      } catch (e) { /* storage full/blocked: the lead event simply will not be recorded */ }
    }
  };

  // 3) Thank-you page: record the lead once, only if a genuine submission just happened.
  if (document.body && document.body.hasAttribute('data-lead-confirmation')) {
    var ss = store('sessionStorage');
    var lead = null;
    try { lead = ss && JSON.parse(ss.getItem(CFG.LEAD_KEY) || 'null'); } catch (e) { lead = null; }
    if (ss) { try { ss.removeItem(CFG.LEAD_KEY); } catch (e) { /* ignore */ } }
    if (lead && lead.id && (Date.now() - lead.t) < CFG.LEAD_MAX_AGE_MS) {
      track('event', 'generate_lead', { form_name: lead.form, service: lead.service, transaction_id: lead.id });
    }
  }
})();
