/* Future Proof - analytics & conversion events (GA4 + Google Ads).
 * The gtag() loader/config is in each page's <head> (_partials/gtag.html).
 *
 * What is measured:
 *  - click_to_call (GA4 event)    : someone tapped/clicked a phone link. This is INTENT, not a call.
 *  - Completed calls (Google Ads) : only measurable with Google Ads call tracking (Google forwarding
 *                                   number). Create a "Calls from a website" conversion action in
 *                                   Google Ads and paste its label into CALL_CONVERSION below.
 *  - form_start (GA4)             : first interaction with a quote form.
 *  - generate_lead (GA4) + Ads lead conversion: fired on thankyou.html ONLY after a successful
 *                                   form submission in this browser tab, exactly once, with a
 *                                   transaction_id so Google Ads also de-duplicates.
 */
(function () {
  'use strict';

  var CFG = {
    LEAD_CONVERSION: 'AW-17678695746/zHiCCMWq1LQbEML67e1B', // existing quote-form conversion
    CALL_CONVERSION: '',        // e.g. 'AW-17678695746/AbC...' ("Calls from a website" action). '' = off
    CALL_CLICK_CONVERSION: '',  // optional Ads conversion for phone-link CLICKS (secondary). '' = GA4 only
    PHONE_DISPLAY: '0493 819 163',
    LEAD_KEY: 'fp_pending_lead',
    LEAD_MAX_AGE_MS: 30 * 60 * 1000
  };

  function store(kind) {
    try { return window[kind]; } catch (e) { return null; }
  }

  // Controlled test mode: open any page with ?fp_test=1 (persists for this tab). GA4 events are sent with
  // debug_mode (visible in GA4 DebugView), the Google Ads conversion is NOT sent, and script.js labels the
  // enquiry email as a test. Use ?fp_test=0 to switch it off.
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
      if (args[1] === 'conversion') return;  // never count test submissions/clicks as Ads conversions
      args[2] = args[2] || {};
      args[2].debug_mode = true;
      args[2].fp_test = true;
    }
    window.gtag.apply(window, args);
  }

  // 1) Completed-call measurement via Google forwarding numbers (off until a label is configured).
  if (CFG.CALL_CONVERSION) {
    track('config', CFG.CALL_CONVERSION, { phone_conversion_number: CFG.PHONE_DISPLAY });
  }

  // 2) Phone-link clicks (intent).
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
    if (CFG.CALL_CLICK_CONVERSION) track('event', 'conversion', { send_to: CFG.CALL_CLICK_CONVERSION });
  }, true);

  // 3) Quote forms: form_start once per form.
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
      } catch (e) { /* storage full/blocked: conversion simply won't be recorded */ }
    }
  };

  // 4) Thank-you page: record the lead once, only if a genuine submission just happened.
  if (document.body && document.body.hasAttribute('data-lead-confirmation')) {
    var ss = store('sessionStorage');
    var lead = null;
    try { lead = ss && JSON.parse(ss.getItem(CFG.LEAD_KEY) || 'null'); } catch (e) { lead = null; }
    if (ss) { try { ss.removeItem(CFG.LEAD_KEY); } catch (e) { /* ignore */ } }
    if (lead && lead.id && (Date.now() - lead.t) < CFG.LEAD_MAX_AGE_MS) {
      track('event', 'generate_lead', { form_name: lead.form, service: lead.service, transaction_id: lead.id });
      track('event', 'conversion', { send_to: CFG.LEAD_CONVERSION, transaction_id: lead.id });
    }
  }
})();
