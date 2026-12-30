/* ==========================================================================
   OVS Portal — Shared UI Helpers
   ========================================================================== */

(function () {
  // 1. Mobile Admin Sidebar Toggle
  window.toggleAdminSidebar = function () {
    const sidebar = document.getElementById('adminSidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    if (!sidebar) return;
    sidebar.classList.toggle('open');
    if (backdrop) backdrop.classList.toggle('show');
  };

  window.closeAdminSidebar = function () {
    const sidebar = document.getElementById('adminSidebar');
    const backdrop = document.getElementById('sidebarBackdrop');
    if (sidebar) sidebar.classList.remove('open');
    if (backdrop) backdrop.classList.remove('show');
  };

  // 2. Mobile Voter Navbar Toggle
  window.toggleVoterNav = function () {
    const nav = document.getElementById('voterNav');
    if (nav) nav.classList.toggle('open');
  };

  // 3. Password Visibility Toggle
  window.togglePassword = function (btn) {
    const wrap = btn.closest('.input-icon-wrap');
    if (!wrap) return;
    const input = wrap.querySelector('input');
    if (!input) return;
    const isPassword = input.type === 'password';
    input.type = isPassword ? 'text' : 'password';
    btn.setAttribute('aria-label', isPassword ? 'Hide password' : 'Show password');
    btn.innerHTML = isPassword
      ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/><line x1="1" y1="1" x2="23" y2="23"/></svg>'
      : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>';
  };

  // 4. Compute vote-share percentages & animate progress bars on result cards
  function hydrateResultCards() {
    document.querySelectorAll('[data-result-group]').forEach(function (group) {
      const rows = group.querySelectorAll('[data-votes]');
      let total = 0;
      let maxVotes = 0;
      rows.forEach(function (row) {
        const v = parseInt(row.getAttribute('data-votes'), 10) || 0;
        total += v;
        if (v > maxVotes) maxVotes = v;
      });
      const leaders = Array.from(rows).filter(function (row) {
        return maxVotes > 0 && (parseInt(row.getAttribute('data-votes'), 10) || 0) === maxVotes;
      });
      const isTie = leaders.length > 1;

      rows.forEach(function (row) {
        const v = parseInt(row.getAttribute('data-votes'), 10) || 0;
        const pct = total > 0 ? Math.round((v / total) * 1000) / 10 : 0;
        const pctEl = row.querySelector('[data-pct]');
        if (pctEl) pctEl.textContent = '(' + pct + '%)';

        const bar = row.querySelector('.progress-bar');
        if (bar) {
          if (maxVotes > 0 && v === maxVotes) {
            bar.classList.add(isTie ? 'is-tie' : 'is-winner');
          }
          requestAnimationFrame(function () {
            bar.style.width = pct + '%';
          });
        }
      });

      const totalEl = group.querySelector('[data-total-votes]');
      if (totalEl) totalEl.textContent = total + (total === 1 ? ' total vote' : ' total votes');
    });
  }

  // 5. Auto-dismiss flash alerts marked data-auto-dismiss
  function initAutoDismiss() {
    document.querySelectorAll('[data-auto-dismiss]').forEach(function (el) {
      const delay = parseInt(el.getAttribute('data-auto-dismiss'), 10) || 4000;
      setTimeout(function () {
        el.style.transition = 'opacity 0.35s ease, transform 0.35s ease';
        el.style.opacity = '0';
        el.style.transform = 'translateY(-6px)';
        setTimeout(function () {
          el.remove();
        }, 360);
      }, delay);
    });
  }

  // 6. Populate initials cleanly on .avatar[data-name] without <img>
  function hydrateInitials() {
    document.querySelectorAll('[data-initials]').forEach(function (el) {
      const raw = (el.getAttribute('data-initials') || '').trim();
      if (!raw) {
        el.textContent = '?';
        return;
      }
      const parts = raw.split(/\s+/).filter(Boolean);
      const initials = parts.length >= 2
        ? parts[0][0] + parts[parts.length - 1][0]
        : raw.slice(0, 2);
      el.textContent = initials.toUpperCase();
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    hydrateInitials();
    hydrateResultCards();
    initAutoDismiss();
  });
})();
