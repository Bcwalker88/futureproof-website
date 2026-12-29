document.addEventListener("DOMContentLoaded", () => {
  // === Reveal-on-scroll: content already on screen is shown immediately (no hidden hero / LCP delay) ===
  // Positions come from an IntersectionObserver (the browser's own layout pass) rather than
  // getBoundingClientRect(), which would force a synchronous full-page layout at DOMContentLoaded.
  // Nothing is hidden until classified: on-screen content stays visible, off-screen content is hidden instantly.
  const revealTargets = document.querySelectorAll("[data-reveal]");
  const revealOnScroll = (els) => {
    if (!els.length) return;
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });
    els.forEach((el) => observer.observe(el));
  };
  if ("IntersectionObserver" in window && revealTargets.length) {
    const initial = new IntersectionObserver((entries) => {
      initial.disconnect();
      const pending = [];
      const viewportH = window.innerHeight; // layout is already up to date inside this callback: no forced reflow
      const scrollY = window.scrollY + document.body.scrollTop; // <body> is the scroller (html, body { height: 100% })
      entries.forEach((entry) => {
        // Shown immediately: anything in the first screen of the page, or on screen now (anchor links,
        // restored scroll position). Everything else is revealed as it scrolls into view.
        if (entry.intersectionRatio >= 0.2 || entry.boundingClientRect.top + scrollY < viewportH) entry.target.classList.add("is-visible");
        else pending.push(entry.target);
      });
      document.body.classList.add("js-ready");
      revealOnScroll(pending);
    });
    revealTargets.forEach((el) => initial.observe(el));
  } else {
    revealTargets.forEach((el) => el.classList.add("is-visible"));
    document.body.classList.add("js-ready");
  }

  // === Mobile / tablet menu ===
  const navToggle = document.querySelector(".nav-toggle");
  const mobileNav = document.querySelector(".mobile-nav");

  const setMobileNav = (open) => {
    if (!navToggle || !mobileNav) return;
    mobileNav.classList.toggle("open", open);
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  };

  // "Services" in the mobile menu expands/collapses its links (open by default on service pages)
  document.querySelectorAll(".mobile-group-toggle").forEach((btn) => {
    const group = btn.closest(".mobile-group");
    if (!group) return;
    const setGroup = (open) => {
      group.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", String(open));
    };
    setGroup(!!group.querySelector("[aria-current]"));
    btn.addEventListener("click", () => setGroup(!group.classList.contains("open")));
  });

  if (navToggle && mobileNav) {
    navToggle.addEventListener("click", () => setMobileNav(!mobileNav.classList.contains("open")));
    mobileNav.addEventListener("click", (e) => {
      if (e.target.closest("a")) setMobileNav(false);
    });
  }

  // === Services dropdown: works with click/tap (touch tablets have no hover) and keyboard ===
  const dropdowns = document.querySelectorAll(".main-nav .dropdown");
  const setDropdown = (dd, open) => {
    dd.classList.toggle("open", open);
    const btn = dd.querySelector(".dropbtn");
    if (btn) btn.setAttribute("aria-expanded", String(open));
  };
  dropdowns.forEach((dd) => {
    const btn = dd.querySelector(".dropbtn");
    if (!btn) return;
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      setDropdown(dd, !dd.classList.contains("open"));
    });
    dd.addEventListener("focusout", (e) => {
      if (!dd.contains(e.relatedTarget)) setDropdown(dd, false);
    });
  });
  document.addEventListener("click", (e) => {
    dropdowns.forEach((dd) => { if (!dd.contains(e.target)) setDropdown(dd, false); });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    dropdowns.forEach((dd) => {
      if (dd.classList.contains("open")) {
        setDropdown(dd, false);
        const btn = dd.querySelector(".dropbtn");
        if (btn) btn.focus();
      }
    });
    if (mobileNav && mobileNav.classList.contains("open")) {
      setMobileNav(false);
      navToggle.focus();
    }
  });

  // === Unified accessible lightbox (WebP with JPEG fallback, focus trap, Escape, focus restore) ===
  const lightbox = document.querySelector(".lightbox");

  if (lightbox) {
    const lightboxImage = lightbox.querySelector(".lightbox-image, #lightbox-img");
    const lightboxCaption = lightbox.querySelector(".lightbox-caption, #lightbox-caption");
    const lightboxContent = lightbox.querySelector(".lightbox-content");
    const closeBtn = lightbox.querySelector(".lightbox-close, button[data-close='true']");
    const lightboxTriggers = document.querySelectorAll(".starlink-page .hero-frame");
    const galleryLightboxLinks = document.querySelectorAll(".gallery-lightbox, .job-lightbox");
    let lastFocus = null;

    const getFocusable = () => {
      if (!lightboxContent) return closeBtn ? [closeBtn] : [];
      return Array.from(
        lightboxContent.querySelectorAll(
          'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])'
        )
      ).filter((el) => !el.hasAttribute("hidden"));
    };

    const toWebpCandidate = (src) => {
      if (!src || /\.webp(?:\?|$)/i.test(src)) return src;
      return src.replace(/\.(?:jpe?g|png)(?=\?|$)/i, ".webp");
    };

    const openLightbox = (src, alt, caption, fallbackSrc) => {
      if (!lightboxImage || !src) return;
      lastFocus = document.activeElement;
      const webpSrc = toWebpCandidate(src);
      const fallback = fallbackSrc || src;
      lightboxImage.onerror = () => {
        if (lightboxImage.src !== fallback && fallback !== webpSrc) {
          lightboxImage.onerror = null;
          lightboxImage.src = fallback;
        }
      };
      lightboxImage.src = webpSrc;
      lightboxImage.alt = alt || "";
      if (lightboxCaption) {
        lightboxCaption.textContent = caption || "";
      }
      lightbox.classList.add("is-open");
      lightbox.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      if (closeBtn && closeBtn.focus) closeBtn.focus();
    };

    const closeLightbox = () => {
      if (!lightbox.classList.contains("is-open")) return;
      lightbox.classList.remove("is-open");
      lightbox.setAttribute("aria-hidden", "true");
      if (lightboxImage) {
        lightboxImage.onerror = null;
        lightboxImage.removeAttribute("src");
        lightboxImage.alt = "";
      }
      if (lightboxCaption) lightboxCaption.textContent = "";
      document.body.style.overflow = "";
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    lightboxTriggers.forEach((figure) => {
      const image = figure.querySelector("img");
      const caption = figure.querySelector("figcaption");
      if (!image) return;

      const openFromFigure = () => {
        openLightbox(
          image.getAttribute("src"),
          image.getAttribute("alt"),
          caption ? caption.textContent : "",
          image.getAttribute("src")
        );
      };

      figure.addEventListener("click", openFromFigure);
      figure.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openFromFigure();
        }
      });
    });

    galleryLightboxLinks.forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        const image = link.querySelector("img");
        const figure = link.closest("figure");
        const caption = figure ? figure.querySelector("figcaption") : null;
        const href = link.getAttribute("href");
        openLightbox(
          link.dataset.webp || href,
          image ? image.getAttribute("alt") : "",
          link.dataset.caption || (caption ? caption.textContent : ""),
          link.dataset.fallback || href
        );
      });
    });

    lightbox.addEventListener("click", (e) => {
      if (e.target.dataset.close === "true" || e.target === lightbox) {
        closeLightbox();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (!lightbox.classList.contains("is-open")) return;
      if (e.key === "Escape") {
        closeLightbox();
        return;
      }
      if (e.key === "Tab") {
        const focusable = getFocusable();
        if (!focusable.length) return;
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (e.shiftKey) {
          if (document.activeElement === first || !lightbox.contains(document.activeElement)) {
            e.preventDefault();
            last.focus();
          }
        } else {
          if (document.activeElement === last || !lightbox.contains(document.activeElement)) {
            e.preventDefault();
            first.focus();
          }
        }
      }
    });
  }

  // === Quote form enhancements ===
  const quoteForm = document.querySelector("#quote-form");

  if (quoteForm) {
    const serviceSelect = quoteForm.querySelector("#service");
    const chipButtons = document.querySelectorAll(".service-chip[data-service]");
    const phoneInput = quoteForm.querySelector("#phone");
    const submitButton = quoteForm.querySelector(".btn-quote-submit");
    const submitLabel = submitButton ? submitButton.textContent : "";
    const feedback = quoteForm.querySelector("#quote-feedback");
    const redirectUrl = quoteForm.dataset.redirect || "/thankyou.html";

    // Roof type / storeys only matter for roof work: required for those services, optional otherwise.
    const conditionalRows = quoteForm.querySelectorAll("[data-required-for]");
    const updateConditionalFields = () => {
      const service = serviceSelect ? serviceSelect.value : "";
      conditionalRows.forEach((row) => {
        const needed = row.dataset.requiredFor.split("|").includes(service);
        const field = row.querySelector("select, input");
        const note = row.querySelector(".optional-note");
        if (field) field.required = needed;
        if (note) note.hidden = needed;
      });
    };

    const updateActiveChip = () => {
      chipButtons.forEach((chip) => {
        const active = !!serviceSelect && chip.dataset.service === serviceSelect.value;
        chip.classList.toggle("is-active", active);
        chip.setAttribute("aria-pressed", String(active));
      });
    };

    chipButtons.forEach((chip) => {
      chip.addEventListener("click", () => {
        if (!serviceSelect) return;
        serviceSelect.value = chip.dataset.service;
        updateActiveChip();
        updateConditionalFields();
        if (feedback) feedback.textContent = "";
      });
    });

    if (serviceSelect) {
      serviceSelect.addEventListener("change", () => {
        updateActiveChip();
        updateConditionalFields();
      });
      // Prefill service and suburb from URL query parameters (?service=...&suburb=...)
      const params = new URLSearchParams(window.location.search);
      const serviceParam = (params.get("service") || "").trim().toLowerCase();
      if (serviceParam) {
        const aliasMap = {
          antenna: "Antenna Installation",
          "antenna-installation": "Antenna Installation",
          starlink: "Starlink Installation",
          "starlink-installation": "Starlink Installation",
          wifi: "Home & Wi-Fi Upgrades",
          homewifi: "Home & Wi-Fi Upgrades",
          "wifi-installation": "Home & Wi-Fi Upgrades",
          nbn: "NBN Relocation & Troubleshooting",
          "nbn-relocation": "NBN Relocation & Troubleshooting",
          data: "Data Cabling & I.T. Services",
          datait: "Data Cabling & I.T. Services",
          "data-cabling": "Data Cabling & I.T. Services",
          tvmount: "TV Wall Mounting",
          "tv-wall-mounting": "TV Wall Mounting",
          tv: "TV Wall Mounting",
          cctv: "CCTV & Security Cameras",
          security: "CCTV & Security Cameras"
        };
        const mapped = aliasMap[serviceParam];
        const options = Array.from(serviceSelect.options);
        const match = options.find((opt) =>
          (mapped && opt.value === mapped) ||
          opt.value.toLowerCase() === serviceParam ||
          opt.text.toLowerCase() === serviceParam
        );
        if (match) serviceSelect.value = match.value;
      }
      const suburbParam = (params.get("suburb") || "").trim();
      const suburbInput = quoteForm.querySelector("#suburb");
      if (suburbParam && suburbInput && !suburbInput.value) {
        suburbInput.value = suburbParam;
      }

      updateActiveChip();
      updateConditionalFields();
    }

    const normaliseAustralianPhone = (raw) => {
      const cleaned = (raw || "").trim().replace(/[\s().-]+/g, "");
      if (!cleaned) return "";
      let digits = cleaned;
      if (digits.startsWith("+61")) digits = "0" + digits.slice(3);
      else if (digits.startsWith("0061")) digits = "0" + digits.slice(4);
      else if (/^61[23478]\d{8}$/.test(digits)) digits = "0" + digits.slice(2);
      return digits;
    };

    const isValidAustralianPhone = (raw) => {
      const norm = normaliseAustralianPhone(raw);
      if (!/^\d+$/.test(norm)) return false;
      // Reject obvious fake repeated digits (e.g. 0400000000, 0811111111)
      if (/^0[23478](\d)\1{7}$/.test(norm)) return false;
      // Mobile: 04XX XXX XXX
      if (/^04\d{8}$/.test(norm)) return true;
      // Landline (NSW/ACT 02, VIC/TAS 03, QLD 07, WA/SA/NT 08)
      if (/^0[2378]\d{8}$/.test(norm)) return true;
      // 1300 / 1800 (10 digits) and 13 (6 digits)
      if (/^(?:1300|1800)\d{6}$/.test(norm) || /^13\d{4}$/.test(norm)) return true;
      return false;
    };

    const validatePhone = () => {
      if (!phoneInput) return true;
      const isValid = isValidAustralianPhone(phoneInput.value);
      phoneInput.setCustomValidity(
        isValid ? "" : "Please enter a valid Australian phone number (e.g. 04XX XXX XXX, +61 4XX XXX XXX, or 08 XXXX XXXX)."
      );
      return isValid;
    };

    if (phoneInput) {
      phoneInput.addEventListener("input", () => {
        validatePhone();
        if (feedback) feedback.textContent = "";
      });
    }

    quoteForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      validatePhone();

      if (!quoteForm.checkValidity()) {
        quoteForm.reportValidity();
        if (feedback) {
          feedback.textContent = "Please check the highlighted fields and try again.";
          feedback.classList.remove("is-success");
        }
        return;
      }

      if (feedback) {
        feedback.textContent = "Submitting your quote request...";
        feedback.classList.add("is-success");
      }

      if (submitButton) {
        submitButton.classList.add("is-submitting");
        submitButton.disabled = true;
        submitButton.textContent = "Sending...";
      }

      try {
        const payload = new FormData(quoteForm);
        // Controlled test mode (?fp_test=1, see analytics.js): label the enquiry email clearly as a test.
        if (window.FPTracking && window.FPTracking.isTest && window.FPTracking.isTest()) {
          payload.append("_subject", "TEST enquiry - please ignore (website form test)");
          payload.append("Test submission", "YES - website form test, please ignore");
        }
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 15000);
        let response;
        try {
          response = await fetch(quoteForm.action, {
            method: "POST",
            body: payload,
            headers: { Accept: "application/json" },
            signal: controller.signal
          });
        } finally {
          clearTimeout(timeoutId);
        }

        if (!response.ok) {
          throw new Error("Quote request failed");
        }

        // Lets thankyou.html record exactly one generate_lead event for this genuine submission.
        if (window.FPTracking) window.FPTracking.markLeadPending(quoteForm);
        window.location.href = redirectUrl;
      } catch (error) {
        if (feedback) {
          feedback.textContent = (error && error.name === "AbortError")
            ? "The request timed out. Please try again or call 0493 819 163."
            : "Something went wrong sending your request. Please try again or call 0493 819 163.";
          feedback.classList.remove("is-success");
        }

        if (submitButton) {
          submitButton.classList.remove("is-submitting");
          submitButton.disabled = false;
          submitButton.textContent = submitLabel;
        }
      }
    });
  }

  // === Page fade overlay on scroll ===
  let scrollFadeTimeout = null;

  const handleScrollFade = () => {
    document.body.classList.add("scroll-fade-active");
    if (scrollFadeTimeout) clearTimeout(scrollFadeTimeout);
    scrollFadeTimeout = setTimeout(() => {
      document.body.classList.remove("scroll-fade-active");
    }, 180);
  };

  window.addEventListener("scroll", handleScrollFade, { passive: true });
});
