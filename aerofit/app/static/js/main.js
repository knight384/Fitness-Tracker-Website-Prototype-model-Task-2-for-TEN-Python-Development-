/**
 * AERO-FIT  ·  main.js
 * Shared client-side utilities loaded on every page.
 */

/* ── Chart.js global defaults ────────────────────────────────────────────── */
(function applyChartDefaults() {
  if (typeof Chart === 'undefined') return;

  Chart.defaults.color            = '#baccb0';
  Chart.defaults.borderColor      = 'rgba(255,255,255,0.05)';
  Chart.defaults.font.family      = "'Inter', system-ui, sans-serif";
  Chart.defaults.font.size        = 12;
  Chart.defaults.plugins.legend.display = false;
  Chart.defaults.plugins.tooltip.backgroundColor = '#201f1f';
  Chart.defaults.plugins.tooltip.borderColor      = 'rgba(255,255,255,0.08)';
  Chart.defaults.plugins.tooltip.borderWidth      = 1;
  Chart.defaults.plugins.tooltip.titleColor       = '#e5e2e1';
  Chart.defaults.plugins.tooltip.bodyColor        = '#baccb0';
  Chart.defaults.plugins.tooltip.padding          = 10;
  Chart.defaults.plugins.tooltip.cornerRadius     = 8;
  Chart.defaults.animation.duration               = 600;
  Chart.defaults.animation.easing                 = 'easeInOutQuart';
})();


/* ── Flash message auto-dismiss (5 s) ───────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[class*="flash-"]').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity 0.5s';
      el.style.opacity    = '0';
      setTimeout(() => el.remove(), 500);
    }, 5000);
  });
});


/* ── Sidebar mobile toggle ───────────────────────────────────────────────── */
function toggleSidebar() {
  const sidebar = document.getElementById('mobile-sidebar');
  const overlay = document.getElementById('mobile-overlay');
  if (!sidebar) return;
  const isOpen = !sidebar.classList.contains('-translate-x-full');
  if (isOpen) {
    sidebar.classList.add('-translate-x-full');
    overlay?.classList.add('hidden');
    document.body.style.overflow = '';
  } else {
    sidebar.classList.remove('-translate-x-full');
    overlay?.classList.remove('hidden');
    document.body.style.overflow = 'hidden';
  }
}


/* ── Confirm-delete helper ───────────────────────────────────────────────── */
function confirmDelete(message) {
  return window.confirm(message || 'Are you sure you want to delete this?');
}


/* ── Number counter animation ────────────────────────────────────────────── */
function animateCounter(el, target, duration = 800, suffix = '') {
  let start     = 0;
  const step    = timestamp => {
    if (!start) start = timestamp;
    const progress = Math.min((timestamp - start) / duration, 1);
    const value    = Math.floor(progress * target);
    el.textContent = value.toLocaleString() + suffix;
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

/* Run counter animations on elements with data-counter attribute */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-counter]').forEach(el => {
    const target = parseFloat(el.dataset.counter) || 0;
    const suffix = el.dataset.suffix || '';
    const obs = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          animateCounter(el, target, 800, suffix);
          obs.unobserve(el);
        }
      });
    }, { threshold: 0.3 });
    obs.observe(el);
  });
});


/* ── Fade-up observer for .fade-up elements ──────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity   = '1';
        e.target.style.transform = 'translateY(0)';
      }
    });
  }, { threshold: 0.1 });

  document.querySelectorAll('.fade-up').forEach(el => {
    el.style.opacity   = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
    obs.observe(el);
  });
});


/* ── Quick-amount setter (water page) ────────────────────────────────────── */
function setAmount(val) {
  const input = document.getElementById('amountInput');
  if (input) {
    input.value = val;
    input.focus();
  }
}


/* ── Tab switcher (profile page) ─────────────────────────────────────────── */
function switchTab(activeId) {
  const allTabs = document.querySelectorAll('.tab-panel');
  const allBtns = document.querySelectorAll('.tab-btn');

  allTabs.forEach(panel => panel.classList.add('hidden'));
  allBtns.forEach(btn   => {
    btn.classList.remove('bg-surface-container-high', 'text-on-surface');
    btn.classList.add('text-on-surface-variant');
  });

  const activePanel = document.getElementById('tab-' + activeId);
  const activeBtn   = document.getElementById('tab-btn-' + activeId);
  activePanel?.classList.remove('hidden');
  activeBtn?.classList.add('bg-surface-container-high', 'text-on-surface');
  activeBtn?.classList.remove('text-on-surface-variant');

  history.replaceState(null, '', '#' + activeId);
}

/* Restore tab from hash on load */
document.addEventListener('DOMContentLoaded', () => {
  const hash = window.location.hash.replace('#', '');
  const validTabs = ['account', 'body', 'water', 'password'];
  if (validTabs.includes(hash)) {
    switchTab(hash);
  } else if (document.getElementById('tab-account')) {
    switchTab('account');
  }
});


/* ── Workout category filter (workouts page) ─────────────────────────────── */
function filterCategory(cat) {
  const url = new URL(window.location.href);
  if (cat) {
    url.searchParams.set('category', cat);
  } else {
    url.searchParams.delete('category');
  }
  window.location.href = url.toString();
}


/* ── Live BMI calculator (body metrics tab) ──────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  const hInput  = document.querySelector('[name="height_cm"]');
  const wInput  = document.querySelector('[name="weight_kg"]');
  const preview = document.getElementById('bmiPreview');
  const display = document.getElementById('bmiValue');
  if (!hInput || !wInput) return;

  function updateBMI() {
    const h = parseFloat(hInput.value);
    const w = parseFloat(wInput.value);
    if (h > 0 && w > 0) {
      const bmi = (w / Math.pow(h / 100, 2)).toFixed(1);
      let cat, color;
      if      (bmi < 18.5) { cat = 'Underweight';   color = '#60a5fa'; }
      else if (bmi < 25)   { cat = 'Normal Weight';  color = '#39ff14'; }
      else if (bmi < 30)   { cat = 'Overweight';     color = '#facc15'; }
      else                 { cat = 'Obese';           color = '#ffb4ab'; }

      if (display) {
        display.textContent  = bmi;
        display.style.color  = color;
      }
      const catEl = document.getElementById('bmiCategory');
      if (catEl) catEl.textContent = cat;
      preview?.classList.remove('hidden');
    } else {
      preview?.classList.add('hidden');
    }
  }

  hInput.addEventListener('input', updateBMI);
  wInput.addEventListener('input', updateBMI);
  updateBMI();
});


/* ── Responsive table: add horizontal scroll wrapper on mobile ───────────── */
document.addEventListener('DOMContentLoaded', () => {
  if (window.innerWidth < 640) {
    document.querySelectorAll('.aero-table').forEach(t => {
      if (t.parentElement.classList.contains('overflow-x-auto')) return;
      const wrap = document.createElement('div');
      wrap.className = 'overflow-x-auto';
      t.parentNode.insertBefore(wrap, t);
      wrap.appendChild(t);
    });
  }
});


/* ── Toast notification helper (for future JS-driven actions) ────────────── */
function showToast(message, type = 'info', duration = 3500) {
  const colors = {
    success: 'flash-success',
    danger : 'flash-danger',
    info   : 'flash-info',
    warning: 'flash-warning',
  };
  const toast = document.createElement('div');
  toast.className = `${colors[type] || colors.info} fixed bottom-6 right-6 z-[999]
                     px-5 py-3 rounded-xl font-body-sm text-sm shadow-xl
                     flex items-center gap-3 max-w-xs`;
  toast.innerHTML = `<span>${message}</span>
    <button onclick="this.parentElement.remove()" class="ml-2 opacity-60 hover:opacity-100">✕</button>`;
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.transition = 'opacity 0.4s';
    toast.style.opacity    = '0';
    setTimeout(() => toast.remove(), 400);
  }, duration);
}
