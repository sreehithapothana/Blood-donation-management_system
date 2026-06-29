/**
 * BloodLink — main.js
 * Client-side helpers: flash auto-dismiss, form enhancements
 */

document.addEventListener('DOMContentLoaded', function () {

  // ── AUTO-DISMISS FLASH MESSAGES ──────────────────────────────
  const flashContainer = document.getElementById('flash-container');
  if (flashContainer) {
    setTimeout(function () {
      const alerts = flashContainer.querySelectorAll('.alert');
      alerts.forEach(function (alert) {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        bsAlert.close();
      });
    }, 4500); // Auto-dismiss after 4.5 seconds
  }

  // ── ACTIVE NAV LINK ENHANCEMENT ──────────────────────────────
  // Already handled via Jinja2 conditional classes in base.html

  // ── DATE FIELD: Set today's date as default for new donation forms ──
  const donationDateInput = document.querySelector('#log-donation-form input[type="date"]');
  if (donationDateInput && !donationDateInput.value) {
    const today = new Date().toISOString().split('T')[0];
    donationDateInput.value = today;
  }

  // ── CONFIRM BEFORE SUBMIT for delete forms ────────────────────
  // (Bootstrap modals handle this — no extra JS needed)

  // ── STOCK TABLE: Highlight critically low rows ────────────────
  const stockTable = document.getElementById('stock-table');
  if (stockTable) {
    const rows = stockTable.querySelectorAll('tbody tr');
    rows.forEach(function (row) {
      const unitInput = row.querySelector('input[type="number"]');
      if (unitInput) {
        const units = parseInt(unitInput.value, 10);
        if (units === 0) {
          row.classList.add('table-dark');
        } else if (units <= 10) {
          row.classList.add('table-danger');
        } else if (units <= 30) {
          row.classList.add('table-warning');
        }
      }
    });
  }

  // ── TOOLTIP INIT ─────────────────────────────────────────────
  const tooltipElements = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipElements.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

});
