/* ═══════════════════════════════════════════════════════════════
   SecureIntegrity — Main JavaScript
   ═══════════════════════════════════════════════════════════════ */

'use strict';

document.addEventListener('DOMContentLoaded', () => {
    initFlashes();
    initNavHighlight();
    initCharts();
});

/* ─── Flash messages ────────────────────────────────────────── */
function initFlashes() {
    document.querySelectorAll('.flash').forEach(el => {
        const close = el.querySelector('.flash-close');
        if (close) close.addEventListener('click', () => dismissFlash(el));
        setTimeout(() => dismissFlash(el), 5500);
    });
}

function dismissFlash(el) {
    el.style.transition = 'all 0.3s ease';
    el.style.opacity = '0';
    el.style.transform = 'translateX(110%)';
    setTimeout(() => el?.remove(), 320);
}

/* ─── Sidebar nav active highlight ─────────────────────────── */
function initNavHighlight() {
    const path = window.location.pathname;
    document.querySelectorAll('.nav-item').forEach(link => {
        const href = link.getAttribute('href') || '';
        // Match if pathname starts with the link href (except root)
        if (href && href !== '/' && path.startsWith(href)) {
            link.classList.add('active');
        }
    });
}

/* ─── Modal helpers ─────────────────────────────────────────── */
window.openModal = function (id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('open');
};
window.closeModal = function (id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('open');
};

// Close on backdrop click
document.addEventListener('click', e => {
    if (e.target.classList.contains('modal-bg')) {
        e.target.classList.remove('open');
    }
});

// Close on Escape key
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-bg.open')
            .forEach(el => el.classList.remove('open'));
    }
});

/* ─── Scan button loading state ─────────────────────────────── */
window.startScan = function (id) {
    const btn = document.getElementById(`scan-btn-${id}`);
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="spin">↻</span> Scanning…';
    }
};

/* ─── Mark all alerts read (AJAX) ──────────────────────────── */
window.markAllRead = function () {
    fetch('/monitor/alerts/mark-read', {
        method: 'POST',
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
    }).then(() => {
        document.querySelectorAll('.a-item.unread').forEach(el => el.classList.remove('unread'));
        document.querySelectorAll('.alert-count-badge').forEach(el => {
            el.textContent = '0'; el.style.display = 'none';
        });
        document.querySelectorAll('.nav-badge').forEach(el => el.remove());
    });
};

/* ─── Clipboard copy ────────────────────────────────────────── */
window.copyText = function (text, btnEl) {
    navigator.clipboard.writeText(text).then(() => {
        const orig = btnEl.textContent;
        btnEl.textContent = '✓ Copied';
        btnEl.style.color = 'var(--green)';
        setTimeout(() => { btnEl.textContent = orig; btnEl.style.color = ''; }, 1600);
    });
};

/* ─── Charts ────────────────────────────────────────────────── */
function initCharts() {
    if (typeof Chart === 'undefined') return;

    // Global Chart.js defaults
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255,255,255,0.05)';
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 12;

    const tooltipDefaults = {
        backgroundColor: '#161e2e',
        borderColor: 'rgba(255,255,255,0.1)',
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8,
        titleColor: '#e2e8f0',
        bodyColor: '#94a3b8',
    };

    /* ── Scan History Line Chart ── */
    const scanEl = document.getElementById('scanHistoryChart');
    if (scanEl) {
        const labels   = JSON.parse(scanEl.dataset.labels   || '[]');
        const modified = JSON.parse(scanEl.dataset.modified || '[]');
        const deleted  = JSON.parse(scanEl.dataset.deleted  || '[]');
        const added    = JSON.parse(scanEl.dataset.added    || '[]');

        new Chart(scanEl, {
            type: 'line',
            data: {
                labels,
                datasets: [
                    {
                        label: 'Modified', data: modified,
                        borderColor: '#f59e0b', backgroundColor: 'rgba(245,158,11,0.07)',
                        tension: 0.4, fill: true, pointRadius: 4, pointHoverRadius: 6,
                        pointBackgroundColor: '#f59e0b',
                    },
                    {
                        label: 'Deleted', data: deleted,
                        borderColor: '#ef4444', backgroundColor: 'rgba(239,68,68,0.07)',
                        tension: 0.4, fill: true, pointRadius: 4, pointHoverRadius: 6,
                        pointBackgroundColor: '#ef4444',
                    },
                    {
                        label: 'Added', data: added,
                        borderColor: '#22c55e', backgroundColor: 'rgba(34,197,94,0.07)',
                        tension: 0.4, fill: true, pointRadius: 4, pointHoverRadius: 6,
                        pointBackgroundColor: '#22c55e',
                    },
                ],
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: { position: 'top', labels: { boxWidth: 10, padding: 18 } },
                    tooltip: tooltipDefaults,
                },
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 }, grid: { color: 'rgba(255,255,255,0.04)' } },
                    x: { grid: { display: false } },
                },
            },
        });
    }

    /* ── Status Donut ── */
    const donutEl = document.getElementById('statusDonutChart');
    if (donutEl) {
        const clean   = parseInt(donutEl.dataset.clean   || '0');
        const changed = parseInt(donutEl.dataset.changed || '0');

        new Chart(donutEl, {
            type: 'doughnut',
            data: {
                labels: ['Clean', 'Changes Detected'],
                datasets: [{
                    data: [clean, changed],
                    backgroundColor: ['rgba(34,197,94,0.65)', 'rgba(239,68,68,0.65)'],
                    borderColor: ['#22c55e', '#ef4444'],
                    borderWidth: 1,
                    hoverOffset: 8,
                }],
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                cutout: '72%',
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 18, boxWidth: 10 } },
                    tooltip: tooltipDefaults,
                },
            },
        });
    }
}
