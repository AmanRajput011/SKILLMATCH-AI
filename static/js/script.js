/* =========================================================
                   1. DOM CONTENT LOADED
============================================================ */
 
document.addEventListener('DOMContentLoaded', () => {

  const nav = document.getElementById('landingNav');
  const backTop = document.getElementById('backTop');

  // Update navbar and back-to-top button on scroll
  const onScroll = () => {

    if (nav) {
      nav.classList.toggle('scrolled', window.scrollY > 30);
    }

    if (backTop) {
      backTop.classList.toggle('visible', window.scrollY > 500);
    }

  };

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();


/* ======================================================
                2. RIPPLE BUTTON EFFECT
========================================================= */

  document.querySelectorAll(
    '.primary-btn, .secondary-btn, .submit-btn, .back-btn, .nav-outline, .nav-cta, .upload-btn'
  ).forEach(btn => {

    btn.classList.add('ripple-btn');

    btn.addEventListener('click', e => {

      const r = btn.getBoundingClientRect();
      const s = Math.max(r.width, r.height);

      const x = e.clientX - r.left - s / 2;
      const y = e.clientY - r.top - s / 2;

      const ripple = document.createElement('span');

      ripple.className = 'ripple';
      ripple.style.width = ripple.style.height = `${s}px`;
      ripple.style.left = `${x}px`;
      ripple.style.top = `${y}px`;

      btn.appendChild(ripple);

      setTimeout(() => ripple.remove(), 650);

    });

  });


/* ======================================================
              3. SMOOTH SCROLL NAVIGATION
========================================================= */

  document.querySelectorAll('a[href^="#"]').forEach(a => {

    a.addEventListener('click', e => {

      const target = a.getAttribute('href');
      const t = document.querySelector(target);

      if (t) {
        e.preventDefault();

        t.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }

    });

  });


  // Back to top button
  if (backTop) {

    backTop.addEventListener('click', () => {

      window.scrollTo({
        top: 0,
        behavior: 'smooth'
      });

    });

  }

/* ======================================================
               4. SCROLL REVEAL ANIMATION
========================================================= */

  const reveal = document.querySelectorAll('.reveal:not(.active)');

  if ('IntersectionObserver' in window) {

    const io = new IntersectionObserver(es => {

      es.forEach(en => {

        if (en.isIntersecting) {

          en.target.classList.add('active');
          io.unobserve(en.target);

        }

      });

    }, {
      threshold: 0.12
    });

    reveal.forEach(el => io.observe(el));

  } else {

    reveal.forEach(el => el.classList.add('active'));

  }

/* ======================================================
                 5. ANIMATED COUNTERS
========================================================= */

  const counters = document.querySelectorAll('.count-up');
  const runCounter = el => {

    if (el.dataset.done) return;

    el.dataset.done = '1';

    const target = parseFloat(el.dataset.count || 0);
    const suffix = el.dataset.suffix || '';

    const start = performance.now();
    const duration = 900;

    const tick = now => {

      const p = Math.min((now - start) / duration, 1);

      const value = Math.round(
        target * (1 - Math.pow(1 - p, 3))
      );

      el.textContent = value + suffix;

      if (p < 1) {
        requestAnimationFrame(tick);
      }

    };

    requestAnimationFrame(tick);

  };

  if ('IntersectionObserver' in window) {

    const cio = new IntersectionObserver(es => {

      es.forEach(en => {

        if (en.isIntersecting) {

          runCounter(en.target);
          cio.unobserve(en.target);

        }

      });

    }, {
      threshold: 0.7
    });

    counters.forEach(c => cio.observe(c));

  } else {

    counters.forEach(runCounter);

  }

/* ======================================================
                6. RESUME FILE UPLOAD
========================================================= */

  const input = document.getElementById('resume');
  const name = document.getElementById('file-name');
  const drop = document.getElementById('dropZone');

  if (input && name) {

    const show = () => {

      name.textContent = input.files.length
        ? `✓ ${input.files[0].name}`
        : 'No file selected';

      if (input.files.length && drop) {

        drop.classList.remove('dragging');
        drop.classList.add('file-ready');

      }

    };

    input.addEventListener('change', show);

    // Drag and drop functionality
    if (drop) {

      ['dragenter', 'dragover'].forEach(ev => {

        drop.addEventListener(ev, e => {

          e.preventDefault();
          drop.classList.add('dragging');

        });

      });


      ['dragleave', 'drop'].forEach(ev => {

        drop.addEventListener(ev, e => {

          e.preventDefault();
          drop.classList.remove('dragging');

        });

      });


      drop.addEventListener('drop', e => {

        if (e.dataTransfer.files.length) {

          try {
            input.files = e.dataTransfer.files;
          } catch (_) {
          }

          show();

        }

      });

    }

  }


 /* ======================================================
          7. PROFILE FORM PROCESSING ANIMATION
========================================================== */

  const form = document.getElementById('profileForm');
  const submit = document.getElementById('submitBtn');
  const sequence = document.getElementById('analysisSequence');

  if (form && submit) {

    form.addEventListener('submit', () => {

      form.classList.add('processing');

      submit.disabled = true;

      submit.innerHTML =
        '◌ AI ENGINE PROCESSING <span>...</span>';


      if (sequence) {

        const items = [...sequence.children];

        items.forEach((item, i) => {

          setTimeout(() => {
            item.classList.add('active');
          }, i * 520);

        });

      }

    });

  }


/* ======================================================
           8. HISTORY SEARCH FILTER
========================================================= */

  const search = document.getElementById('historySearch');
  const cards = document.querySelectorAll('.history-card');
  const empty = document.getElementById('historyEmpty');

  if (search && cards.length) {

    search.addEventListener('input', () => {

      const q = search.value.toLowerCase().trim();

      let n = 0;

      cards.forEach(c => {

        const ok = c.dataset.search.toLowerCase().includes(q);

        c.hidden = !ok;

        if (ok) n++;

      });

      if (empty) {
        empty.hidden = n !== 0;
      }

    });

  }


/* ======================================================
            9. MAGNETIC BUTTON EFFECT
========================================================= */

  document.querySelectorAll('.magnetic-btn').forEach(btn => {

    btn.addEventListener('pointermove', e => {

      const r = btn.getBoundingClientRect();

      const x = (e.clientX - r.left - r.width / 2) * 0.08;
      const y = (e.clientY - r.top - r.height / 2) * 0.08;

      btn.style.transform = `translate(${x}px,${y}px)`;

    });


    btn.addEventListener('pointerleave', () => {

      btn.style.transform = '';

    });

  });

});


/* ==========================================================
          10. NAVIGATION AND PANEL MANAGEMENT
============================================================= */

// Extracted inline page scripts

(() => {

  "use strict";

  const navItems = Array.from(
    document.querySelectorAll(".nav-item")
  );

  const panels = {
    start: null
  };

  const formSection = document.getElementById("get-started");


  // Show selected panel
  function showPanel(name, moveFocus = false) {

    navItems.forEach(item => {

      const active = item.dataset.panel === name;

      item.classList.toggle("active", active);

      if (active) {
        item.setAttribute("aria-current", "page");
      } else {
        item.removeAttribute("aria-current");
      }

    });


    if (name === "start") {

      formSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });

      if (moveFocus) {

        document.getElementById("name").focus({
          preventScroll: true
        });

      }

    }

  }

  // Navigation item click events
  navItems.forEach(item => {

    item.addEventListener("click", () => {

      showPanel(item.dataset.panel, true);

    });

  });

  // Get started buttons
  document.querySelectorAll("[data-go-start]").forEach(button => {

    button.addEventListener("click", () => {

      showPanel("start", true);

    });

  });


/* ======================================================
            11. RESUME FILE VALIDATION
========================================================= */

  const fileInput = document.getElementById("resume");
  const fileHelp = document.getElementById("resumeHelp");

  const form = document.getElementById("profileForm");
  const error = document.getElementById("formError");
  const submit = document.getElementById("submitBtn");

  const maxBytes = 10 * 1024 * 1024;

  const allowedExtensions = [".pdf", ".docx"];


  // Validate selected resume
  fileInput.addEventListener("change", () => {

    const file = fileInput.files && fileInput.files.length
      ? fileInput.files[0]
      : null;

    error.hidden = true;


    if (!file) {

      fileHelp.textContent =
        "No file selected. You can choose a different file before submitting.";

      return;

    }


    fileHelp.textContent = file.name;

    const lowerName = file.name.toLowerCase();


    // Check file extension
    if (!allowedExtensions.some(ext => lowerName.endsWith(ext))) {

      error.textContent =
        "Unsupported file type. Please choose a PDF or DOCX resume.";

      error.hidden = false;

    }

    // Check file size
    else if (file.size > maxBytes) {

      error.textContent =
        "This file exceeds the 10 MB upload limit. Please choose a smaller file.";

      error.hidden = false;

    }

  });


/* ======================================================
       12. PROFILE FORM VALIDATION AND SUBMISSION
========================================================= */

  form.addEventListener("submit", event => {

    const file = fileInput.files && fileInput.files.length
      ? fileInput.files[0]
      : null;

    const skills = document
      .getElementById("skills")
      .value.trim();

    error.hidden = true;

    // Check skills or resume
    if (!skills && !file) {

      event.preventDefault();

      error.textContent =
        "Enter at least one skill or select a PDF/DOCX resume before submitting.";

      error.hidden = false;

      (!skills
        ? document.getElementById("skills")
        : fileInput
      ).focus();

      return;

    }

    // Validate resume format and size
    if (
      file &&
      (
        !allowedExtensions.some(ext =>
          file.name.toLowerCase().endsWith(ext)
        ) ||
        file.size > maxBytes
      )
    ) {

      event.preventDefault();

      error.textContent = file.size > maxBytes
        ? "This file exceeds the 10 MB upload limit."
        : "Please select a PDF or DOCX resume.";

      error.hidden = false;

      fileInput.focus();

      return;

    }

    // Disable button after submission
    submit.disabled = true;

    submit.textContent =
      "Submitting to SKILLMATCH AI…";

  });

})();