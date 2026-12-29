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

  // === Lightbox (ONLY if it exists on the page) ===
  const lightbox = document.querySelector(".lightbox");

  if (lightbox) {
    const lightboxImage = lightbox.querySelector(".lightbox-image");
    const lightboxCaption = lightbox.querySelector(".lightbox-caption");
    const lightboxTriggers = document.querySelectorAll(".starlink-page .hero-frame");
    const galleryLightboxLinks = document.querySelectorAll(".gallery-lightbox");
    let lastFocus = null;

    const openLightbox = (src, alt, caption) => {
      if (!lightboxImage) return;
      lastFocus = document.activeElement;
      lightboxImage.src = src;
      lightboxImage.alt = alt || "";
      if (lightboxCaption) {
        lightboxCaption.textContent = caption || "";
      }
      lightbox.classList.add("is-open");
      lightbox.setAttribute("aria-hidden", "false");
      const closeBtn = lightbox.querySelector("[data-close='true']");
      if (closeBtn && closeBtn.focus) closeBtn.focus();
    };

    const closeLightbox = () => {
      lightbox.classList.remove("is-open");
      lightbox.setAttribute("aria-hidden", "true");
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    lightboxTriggers.forEach((figure) => {
      const image = figure.querySelector("img");
      const caption = figure.querySelector("figcaption");
      if (!image) return;

      const openFromFigure = () => {
        openLightbox(image.getAttribute("src"), image.getAttribute("alt"), caption ? caption.textContent : "");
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
        openLightbox(
          link.getAttribute("href"),
          image ? image.getAttribute("alt") : "",
          link.dataset.caption || (caption ? caption.textContent : "")
        );
      });
    });

    lightbox.addEventListener("click", (e) => {
      if (e.target.dataset.close === "true" || e.target === lightbox) {
        closeLightbox();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && lightbox.classList.contains("is-open")) {
        closeLightbox();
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
      updateActiveChip();
      updateConditionalFields();
    }

    const validatePhone = () => {
      if (!phoneInput) return true;
      const digits = phoneInput.value.replace(/\D/g, "");
      const isValid = digits.length >= 9 && digits.length <= 10;
      phoneInput.setCustomValidity(isValid ? "" : "Please enter a valid Australian phone number.");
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
