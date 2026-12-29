document.addEventListener("DOMContentLoaded", () => {
  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // === Shared scroll-lock helper (works cleanly with normal document/window scrolling) ===
  let mobileMenuOpen = false;
  let lightboxOpen = false;
  const syncScrollLock = () => {
    const locked = mobileMenuOpen || lightboxOpen;
    document.documentElement.classList.toggle("is-scroll-locked", locked);
    document.body.classList.toggle("is-scroll-locked", locked);
  };

  // === Subtle header elevation on scroll ===
  const updateHeaderScrolled = () => {
    document.body.classList.toggle("is-scrolled", window.scrollY > 16);
  };
  updateHeaderScrolled();
  window.addEventListener("scroll", updateHeaderScrolled, { passive: true });

  // === Reveal-on-scroll: fast, early-triggering, GPU-composited ===
  const revealTargets = document.querySelectorAll("[data-reveal]");
  const revealOnScroll = (els) => {
    if (!els.length) return;
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.01, rootMargin: "0px 0px 40px 0px" }
    );
    els.forEach((el) => observer.observe(el));
  };

  if ("IntersectionObserver" in window && revealTargets.length && !prefersReducedMotion()) {
    const initial = new IntersectionObserver((entries) => {
      initial.disconnect();
      const pending = [];
      const viewportH = window.innerHeight;
      entries.forEach((entry) => {
        if (entry.isIntersecting || entry.boundingClientRect.top < viewportH + 40) {
          entry.target.classList.add("is-visible");
        } else {
          pending.push(entry.target);
        }
      });
      document.body.classList.add("js-ready");
      revealOnScroll(pending);
    });
    revealTargets.forEach((el) => initial.observe(el));
  } else {
    revealTargets.forEach((el) => el.classList.add("is-visible"));
    document.body.classList.add("js-ready");
  }

  // === Mobile / tablet menu with smooth slide, dimmed backdrop, scroll lock & header alignment ===
  const siteHeader = document.querySelector("header");
  const navToggle = document.querySelector(".nav-toggle");
  const mobileNav = document.querySelector(".mobile-nav");
  let mobileBackdrop = null;

  if (navToggle && mobileNav) {
    mobileBackdrop = document.createElement("div");
    mobileBackdrop.className = "mobile-nav-backdrop";
    mobileBackdrop.setAttribute("aria-hidden", "true");
    document.body.appendChild(mobileBackdrop);
  }

  const syncMobileNavTop = () => {
    if (!siteHeader || !mobileNav) return;
    const bottom = Math.round(siteHeader.getBoundingClientRect().bottom);
    if (bottom > 0) {
      mobileNav.style.setProperty("--mobile-nav-top", bottom + "px");
    }
  };

  const setMobileNav = (open) => {
    if (!navToggle || !mobileNav) return;
    mobileMenuOpen = !!open;
    if (open) syncMobileNavTop();
    mobileNav.classList.toggle("open", open);
    if (mobileBackdrop) mobileBackdrop.classList.toggle("open", open);
    document.body.classList.toggle("mobile-nav-open", open);
    navToggle.setAttribute("aria-expanded", String(open));
    navToggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    syncScrollLock();
  };

  window.addEventListener(
    "resize",
    () => {
      if (mobileMenuOpen) {
        if (window.innerWidth > 1180) {
          setMobileNav(false);
        } else {
          syncMobileNavTop();
        }
      }
    },
    { passive: true }
  );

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
    if (mobileBackdrop) {
      mobileBackdrop.addEventListener("click", () => {
        setMobileNav(false);
        navToggle.focus();
      });
    }
  }

  // === Services dropdown: works with hover (mouse), click/tap (touch) and keyboard ===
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
    dropdowns.forEach((dd) => {
      if (!dd.contains(e.target)) setDropdown(dd, false);
    });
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

  // === Smooth FAQ <details> expansion (progressive enhancement, respects reduced motion) ===
  document.querySelectorAll("details").forEach((details) => {
    const summary = details.querySelector(":scope > summary");
    if (!summary) return;
    const contentNodes = Array.from(details.childNodes).filter((node) => node !== summary);
    if (!contentNodes.length) return;

    let panel = details.querySelector(":scope > .faq-panel");
    if (!panel) {
      panel = document.createElement("div");
      panel.className = "faq-panel";
      contentNodes.forEach((node) => panel.appendChild(node));
      details.appendChild(panel);
    }

    let currentAnim = null;
    summary.addEventListener("click", (e) => {
      if (prefersReducedMotion() || typeof panel.animate !== "function") return;
      e.preventDefault();
      if (currentAnim) {
        currentAnim.cancel();
        currentAnim = null;
      }

      const easing = "cubic-bezier(0.22, 1, 0.36, 1)";
      if (!details.open) {
        details.open = true;
        const targetHeight = panel.scrollHeight;
        currentAnim = panel.animate(
          [
            { maxHeight: "0px", opacity: 0 },
            { maxHeight: targetHeight + "px", opacity: 1 }
          ],
          { duration: 220, easing }
        );
        currentAnim.onfinish = () => {
          panel.style.maxHeight = "";
          panel.style.opacity = "";
          currentAnim = null;
        };
      } else {
        const startHeight = panel.scrollHeight;
        currentAnim = panel.animate(
          [
            { maxHeight: startHeight + "px", opacity: 1 },
            { maxHeight: "0px", opacity: 0 }
          ],
          { duration: 200, easing }
        );
        currentAnim.onfinish = () => {
          details.open = false;
          panel.style.maxHeight = "";
          panel.style.opacity = "";
          currentAnim = null;
        };
      }
    });
  });

  // === Unified smooth lightbox (thumbnail instant preview, WebP + fallback, prev/next, swipe, focus trap) ===
  const lightbox = document.querySelector(".lightbox");

  if (lightbox) {
    const lightboxImage = lightbox.querySelector(".lightbox-image, #lightbox-img");
    const lightboxCaption = lightbox.querySelector(".lightbox-caption, #lightbox-caption");
    const lightboxContent = lightbox.querySelector(".lightbox-content");
    const closeBtn = lightbox.querySelector(".lightbox-close, button[data-close='true']");
    const lightboxTriggers = document.querySelectorAll(".starlink-page .hero-frame");
    const galleryLightboxLinks = document.querySelectorAll(".gallery-lightbox, .job-lightbox");
    let lastFocus = null;
    let currentIndex = -1;
    let loadSeq = 0;

    const toWebpCandidate = (src) => {
      if (!src || /\.webp(?:\?|$)/i.test(src)) return src;
      return src.replace(/\.(?:jpe?g|png)(?=\?|$)/i, ".webp");
    };

    const items = [];

    lightboxTriggers.forEach((figure) => {
      const image = figure.querySelector("img");
      const caption = figure.querySelector("figcaption");
      if (!image) return;
      const idx = items.length;
      items.push({
        src: image.getAttribute("src"),
        fallback: image.getAttribute("src"),
        thumbEl: image,
        alt: image.getAttribute("alt") || "",
        caption: caption ? caption.textContent.trim() : ""
      });
      const openFromFigure = () => openLightboxAt(idx);
      figure.addEventListener("click", openFromFigure);
      figure.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openFromFigure();
        }
      });
    });

    galleryLightboxLinks.forEach((link) => {
      const image = link.querySelector("img");
      const figure = link.closest("figure");
      const caption = figure ? figure.querySelector("figcaption") : null;
      const href = link.getAttribute("href");
      const idx = items.length;
      items.push({
        src: link.dataset.webp || href,
        fallback: link.dataset.fallback || href,
        thumbEl: image,
        alt: image ? image.getAttribute("alt") || "" : "",
        caption: (link.dataset.caption || (caption ? caption.textContent : "")).trim()
      });
      link.addEventListener("click", (e) => {
        e.preventDefault();
        openLightboxAt(idx);
      });
    });

    let prevBtn = null;
    let nextBtn = null;
    let counterEl = null;

    if (items.length > 1 && lightboxContent) {
      prevBtn = document.createElement("button");
      prevBtn.type = "button";
      prevBtn.className = "lightbox-nav lightbox-nav-prev";
      prevBtn.setAttribute("aria-label", "Previous photo");
      prevBtn.textContent = "‹";

      nextBtn = document.createElement("button");
      nextBtn.type = "button";
      nextBtn.className = "lightbox-nav lightbox-nav-next";
      nextBtn.setAttribute("aria-label", "Next photo");
      nextBtn.textContent = "›";

      lightboxContent.appendChild(prevBtn);
      lightboxContent.appendChild(nextBtn);

      prevBtn.addEventListener("click", () => stepLightbox(-1));
      nextBtn.addEventListener("click", () => stepLightbox(1));

      if (lightboxCaption) {
        counterEl = document.createElement("span");
        counterEl.className = "lightbox-counter";
        counterEl.setAttribute("aria-live", "polite");
      }
    }

    const getFocusable = () => {
      if (!lightboxContent) return closeBtn ? [closeBtn] : [];
      return Array.from(
        lightboxContent.querySelectorAll(
          'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])'
        )
      ).filter((el) => !el.hasAttribute("hidden"));
    };

    const renderCaption = (item, idx) => {
      if (!lightboxCaption) return;
      lightboxCaption.textContent = item.caption || item.alt || "";
      if (counterEl && items.length > 1) {
        counterEl.textContent = (idx + 1) + " / " + items.length;
        lightboxCaption.appendChild(counterEl);
      }
    };

    const showItem = (idx) => {
      if (!lightboxImage || !items.length) return;
      currentIndex = ((idx % items.length) + items.length) % items.length;
      const item = items[currentIndex];
      const seq = ++loadSeq;

      lightboxImage.alt = item.alt || "";
      renderCaption(item, currentIndex);

      // Show already-loaded thumbnail immediately so the viewer never collapses to a thin strip
      const thumbSrc =
        item.thumbEl && item.thumbEl.complete && item.thumbEl.naturalWidth > 0
          ? item.thumbEl.currentSrc || item.thumbEl.getAttribute("src")
          : "";
      const webpSrc = toWebpCandidate(item.src);
      const fallback = item.fallback || item.src;

      if (thumbSrc) {
        lightboxImage.src = thumbSrc;
      }

      if (webpSrc && webpSrc !== thumbSrc) {
        const loader = new Image();
        loader.onload = () => {
          if (seq === loadSeq && lightboxOpen) {
            lightboxImage.src = webpSrc;
          }
        };
        loader.onerror = () => {
          if (seq === loadSeq && lightboxOpen && fallback && fallback !== webpSrc) {
            lightboxImage.src = fallback;
          }
        };
        loader.src = webpSrc;
      } else if (!thumbSrc && webpSrc) {
        lightboxImage.onerror = () => {
          if (lightboxImage.src !== fallback && fallback !== webpSrc) {
            lightboxImage.onerror = null;
            lightboxImage.src = fallback;
          }
        };
        lightboxImage.src = webpSrc;
      }
    };

    const stepLightbox = (delta) => {
      if (!lightboxOpen || items.length < 2) return;
      showItem(currentIndex + delta);
    };

    const openLightboxAt = (idx) => {
      if (!lightboxImage || !items[idx]) return;
      lastFocus = document.activeElement;
      lightboxOpen = true;
      showItem(idx);
      lightbox.classList.add("is-open");
      lightbox.setAttribute("aria-hidden", "false");
      syncScrollLock();
      requestAnimationFrame(() => { if (lightboxOpen && closeBtn && closeBtn.focus) closeBtn.focus(); });
    };

    const closeLightbox = () => {
      if (!lightbox.classList.contains("is-open")) return;
      lightboxOpen = false;
      lightbox.classList.remove("is-open");
      lightbox.setAttribute("aria-hidden", "true");
      syncScrollLock();
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    lightbox.addEventListener("click", (e) => {
      if (e.target.dataset.close === "true" || e.target === lightbox) {
        closeLightbox();
      }
    });

    // Touch swipe left/right between photos
    if (lightboxContent && items.length > 1) {
      let touchStartX = 0;
      let touchStartY = 0;
      lightboxContent.addEventListener(
        "touchstart",
        (e) => {
          if (e.touches.length !== 1) return;
          touchStartX = e.touches[0].clientX;
          touchStartY = e.touches[0].clientY;
        },
        { passive: true }
      );
      lightboxContent.addEventListener(
        "touchend",
        (e) => {
          if (!e.changedTouches.length) return;
          const dx = e.changedTouches[0].clientX - touchStartX;
          const dy = e.changedTouches[0].clientY - touchStartY;
          if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.2) {
            stepLightbox(dx < 0 ? 1 : -1);
          }
        },
        { passive: true }
      );
    }

    document.addEventListener("keydown", (e) => {
      if (!lightbox.classList.contains("is-open")) return;
      if (e.key === "Escape") {
        closeLightbox();
        return;
      }
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        stepLightbox(-1);
        return;
      }
      if (e.key === "ArrowRight") {
        e.preventDefault();
        stepLightbox(1);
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
    quoteForm.noValidate = true;

    const serviceSelect = quoteForm.querySelector("#service");
    const chipButtons = document.querySelectorAll(".service-chip[data-service]");
    const phoneInput = quoteForm.querySelector("#phone");
    const submitButton = quoteForm.querySelector(".btn-quote-submit");
    const submitLabel = submitButton ? submitButton.textContent : "";
    const feedback = quoteForm.querySelector("#quote-feedback");
    const redirectUrl = quoteForm.dataset.redirect || "/thankyou.html";

    // Smoothly hide mobile sticky CTA bar while typing in the quote form so it doesn't crowd the keyboard
    const isFormInput = (el) => el && /^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName) && el.type !== "checkbox" && el.type !== "radio";
    quoteForm.addEventListener("focusin", (e) => {
      if (isFormInput(e.target)) {
        document.body.classList.add("form-input-focused");
      }
    });
    quoteForm.addEventListener("focusout", (e) => {
      if (!quoteForm.contains(e.relatedTarget) || !isFormInput(e.relatedTarget)) {
        document.body.classList.remove("form-input-focused");
      }
    });

    // Inline field error helpers
    const getFieldContainer = (field) =>
      field.closest(".form-row, .hero-form-row, .consent-row") || field.parentElement;

    const setFieldError = (field, message) => {
      const container = getFieldContainer(field);
      if (!container) return;
      const errId = (field.id || field.name || "field") + "-error";
      let errEl = container.querySelector(".field-error");
      if (message) {
        field.setAttribute("aria-invalid", "true");
        if (!errEl) {
          errEl = document.createElement("span");
          errEl.className = "field-error";
          errEl.id = errId;
          errEl.setAttribute("role", "alert");
          container.appendChild(errEl);
        }
        errEl.textContent = message;
        field.setAttribute("aria-describedby", errId);
      } else {
        field.removeAttribute("aria-invalid");
        if (field.getAttribute("aria-describedby") === errId) {
          field.removeAttribute("aria-describedby");
        }
        if (errEl) errEl.remove();
      }
    };

    const getFriendlyMessage = (field) => {
      if (field === phoneInput && field.value.trim()) {
        return "Please enter a valid Australian phone number (e.g. 04XX XXX XXX, +61 4XX XXX XXX, or 08 XXXX XXXX).";
      }
      if (field.validity.valueMissing) {
        if (field.type === "checkbox") return "Please tick this box so we can contact you about your quote.";
        if (field.tagName === "SELECT") return "Please choose an option.";
        return "Please fill in this field.";
      }
      if (field.validity.typeMismatch && field.type === "email") {
        return "Please enter a valid email address.";
      }
      return field.validationMessage || "Please check this field.";
    };

    // Roof type / storeys only matter for roof work: required for those services, optional otherwise.
    const conditionalRows = quoteForm.querySelectorAll("[data-required-for]");
    const updateConditionalFields = () => {
      const service = serviceSelect ? serviceSelect.value : "";
      conditionalRows.forEach((row) => {
        const needed = row.dataset.requiredFor.split("|").includes(service);
        const field = row.querySelector("select, input");
        const note = row.querySelector(".optional-note");
        if (field) {
          field.required = needed;
          if (!needed) setFieldError(field, "");
        }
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
        setFieldError(serviceSelect, "");
        if (feedback) {
          feedback.textContent = "";
          feedback.classList.remove("is-success", "is-sending", "is-error");
        }
      });
    });

    if (serviceSelect) {
      serviceSelect.addEventListener("change", () => {
        updateActiveChip();
        updateConditionalFields();
        setFieldError(serviceSelect, "");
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
        const match = options.find(
          (opt) =>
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
      else if (/^4\d{8}$/.test(digits)) digits = "0" + digits;
      return digits;
    };

    const isValidAustralianPhone = (raw) => {
      const norm = normaliseAustralianPhone(raw);
      if (!norm) return false;
      if (/^04\d{8}$/.test(norm)) return true;
      if (/^0[2378]\d{8}$/.test(norm)) return true;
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

    // Clear inline errors as soon as the visitor edits a field
    Array.from(quoteForm.elements).forEach((el) => {
      if (!el.name || el.name === "_gotcha") return;
      const clearIfValid = () => {
        if (el === phoneInput) validatePhone();
        if (el.checkValidity()) setFieldError(el, "");
        if (feedback && feedback.classList.contains("is-error")) {
          feedback.textContent = "";
          feedback.classList.remove("is-error");
        }
      };
      el.addEventListener("input", clearIfValid);
      el.addEventListener("change", clearIfValid);
    });

    quoteForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      validatePhone();

      let firstInvalid = null;
      Array.from(quoteForm.elements).forEach((el) => {
        if (!el.name || el.name === "_gotcha" || el.type === "hidden" || el.disabled) return;
        if (!el.checkValidity()) {
          setFieldError(el, getFriendlyMessage(el));
          if (!firstInvalid) firstInvalid = el;
        } else {
          setFieldError(el, "");
        }
      });

      if (firstInvalid) {
        if (feedback) {
          feedback.textContent = "Please check the highlighted fields above and try again.";
          feedback.classList.remove("is-success", "is-sending");
          feedback.classList.add("is-error");
        }
        firstInvalid.focus({ preventScroll: false });
        return;
      }

      if (feedback) {
        feedback.textContent = "Sending your quote request...";
        feedback.classList.remove("is-success", "is-error");
        feedback.classList.add("is-sending");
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
          feedback.textContent =
            error && error.name === "AbortError"
              ? "The request timed out. Please try again or call 0493 819 163."
              : "Something went wrong sending your request. Please try again or call 0493 819 163.";
          feedback.classList.remove("is-success", "is-sending");
          feedback.classList.add("is-error");
        }

        if (submitButton) {
          submitButton.classList.remove("is-submitting");
          submitButton.disabled = false;
          submitButton.textContent = submitLabel;
        }
      }
    });
  }
});
