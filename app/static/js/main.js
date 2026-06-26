/**
 * SmartLib — Main JavaScript
 * Global handlers, AJAX setup, sidebar, toasts, dark mode
 */
$(function () {

  /* ── CSRF setup for AJAX ─────────────────────── */
  const csrfToken = $('input[name=csrf_token]').val() ||
    document.cookie.split(';').find(c => c.trim().startsWith('csrf_token='))?.split('=')[1] || '';

  $.ajaxSetup({
    beforeSend: function (xhr) {
      xhr.setRequestHeader('X-CSRFToken', csrfToken);
    }
  });

  /* ── Sidebar toggle (mobile) ─────────────────── */
  $('#sidebarToggle').on('click', function () {
    $('#sidebar').toggleClass('open');
  });

  /* ── Mark active nav link ────────────────────── */
  const currentPath = window.location.pathname;
  $('.sidebar-nav a').each(function () {
    if ($(this).attr('href') === currentPath) $(this).addClass('active');
  });

  /* ── Quick search (sidebar) ──────────────────── */
  let searchTimer;
  $('#quickSearch').on('input', function () {
    clearTimeout(searchTimer);
    const q = $(this).val().trim();
    if (q.length < 2) return;
    searchTimer = setTimeout(() => {
      window.location.href = '/books/?q=' + encodeURIComponent(q);
    }, 500);
  });

  /* ── Dark mode toggle ────────────────────────── */
  const savedTheme = localStorage.getItem('sl-theme') || 'dark';
  applyTheme(savedTheme);

  $('#themeToggle').on('click', function () {
    const current = $('html').attr('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    localStorage.setItem('sl-theme', next);
  });

  function applyTheme(t) {
    $('html').attr('data-theme', t);
    $('#themeIcon').toggleClass('fa-moon', t === 'light').toggleClass('fa-sun', t === 'dark');
  }

  /* ── Loading state on form submit ────────────── */
  $(document).on('submit', 'form', function () {
    const btn = $(this).find('[type=submit]');
    if (btn.length && !btn.hasClass('no-loader')) {
      btn.prop('disabled', true).addClass('btn-loading');
      const orig = btn.html();
      btn.data('orig', orig);
      btn.html('<span class="spinner-border spinner-border-sm me-1"></span>Please wait…');
    }
  });

  /* ── Flash messages → SweetAlert2 toasts ────── */
  const flashEl = document.getElementById('flash-messages-data');
  if (flashEl) {
    try {
      const messages = JSON.parse(flashEl.textContent);
      const SwalToast = Swal.mixin({
        toast: true,
        position: 'top-end',
        showConfirmButton: false,
        timer: 4500,
        timerProgressBar: true,
        didOpen: (toast) => {
          toast.addEventListener('mouseenter', Swal.stopTimer);
          toast.addEventListener('mouseleave', Swal.resumeTimer);
        }
      });
      // Fire toasts with a small stagger so they don't overlap
      messages.forEach(([category, message], i) => {
        const iconMap = { success: 'success', danger: 'error', warning: 'warning', info: 'info' };
        setTimeout(() => {
          SwalToast.fire({ icon: iconMap[category] || 'info', title: message });
        }, i * 600);
      });
    } catch (e) { /* ignore parse errors */ }
  }

  /* ── Auto dismiss legacy alerts (fallback) ───── */
  setTimeout(() => {
    $('.alert.alert-dismissible').fadeOut(400, function () { $(this).remove(); });
  }, 5000);

  /* ── Toast notification helper ───────────────── */
  window.showToast = function (message, type = 'success') {
    const icons = { success: 'fa-circle-check', error: 'fa-circle-xmark', warning: 'fa-triangle-exclamation' };
    const toast = $(`
      <div class="sl-toast ${type}">
        <i class="fa-solid ${icons[type] || 'fa-circle-info'}"></i>
        <span>${message}</span>
      </div>`);
    $('#toastContainer').append(toast);
    setTimeout(() => toast.fadeOut(300, () => toast.remove()), 4000);
  };

  /* ── SweetAlert2 confirm for delete ─────────── */
  $(document).on('click', '[data-confirm]', function (e) {
    e.preventDefault();
    const form = $(this).closest('form');
    const msg = $(this).data('confirm') || 'Are you sure?';
    Swal.fire({
      title: 'Confirm Action',
      text: msg,
      icon: 'warning',
      showCancelButton: true,
      confirmButtonColor: '#B5341A',
      cancelButtonColor: '#1B2B4B',
      confirmButtonText: 'Yes, proceed',
      cancelButtonText: 'Cancel'
    }).then(result => {
      if (result.isConfirmed) form.submit();
    });
  });

  /* ── Book card hover quick actions ───────────── */
  $(document).on('mouseenter', '.book-card', function () {
    $(this).find('.book-quick-actions').stop(true).fadeIn(150);
  }).on('mouseleave', '.book-card', function () {
    $(this).find('.book-quick-actions').stop(true).fadeOut(150);
  });

  /* ── Table sort ──────────────────────────────── */
  $(document).on('click', '.smart-table thead th[data-sort]', function () {
    const col = $(this).data('sort');
    const asc = $(this).hasClass('sort-asc');
    const url = new URL(window.location.href);
    url.searchParams.set('sort', col);
    url.searchParams.set('order', asc ? 'desc' : 'asc');
    window.location.href = url.toString();
  });

  /* ── Upvote buttons (Procurement) ────────────── */
  $(document).on('click', '.upvote-btn', function () {
    const btn = $(this);
    const requestId = btn.data('request-id');
    $.post(`/api/procurement/upvote/${requestId}`, {}, function (res) {
      if (res.status === 'success') {
        btn.find('.upvote-count').text(res.data.count);
        btn.toggleClass('upvoted', res.data.action === 'added');
        showToast(res.data.action === 'added' ? 'Upvoted!' : 'Upvote removed', 'success');
      }
    }, 'json');
  });

});

/* ── ISBN Autofill ──────────────────────────────── */
$(document).on('blur', '#isbn', function () {
  const isbn = $(this).val().trim();
  if (!isbn || isbn.length < 10) return;

  // Show loading
  const indicator = $('#isbnLoadingIndicator');
  indicator.show();
  $('#isbn-status').html('<small class="text-muted"><i class="fa-solid fa-spinner fa-spin"></i> Looking up ISBN…</small>');

  $.getJSON(`/api/books/isbn/${isbn}`, function (res) {
    if (res.status === 'success') {
      const d = res.data;
      if (d.title)          $('#title').val(d.title);
      if (d.author_name)    $('#author_name').val(d.author_name);
      if (d.publisher)      $('#publisher').val(d.publisher);
      if (d.description)    $('#description').val(d.description);
      if (d.cover_image_url) {
        $('#cover_image_url').val(d.cover_image_url);
        $('#coverPreview').attr('src', d.cover_image_url).show();
      }
      if (d.publish_year)   $('#publication_year').val(d.publish_year);
      if (d.pages)          $('#pages').val(d.pages);
      $('#isbn-status').html('<small class="text-success"><i class="fa-solid fa-circle-check"></i> Book details loaded!</small>');
    } else {
      $('#isbn-status').html('<small class="text-warning"><i class="fa-solid fa-triangle-exclamation"></i> Not found. Please fill manually.</small>');
    }
  }).fail(function () {
    $('#isbn-status').html('<small class="text-danger">Lookup failed. Please fill manually.</small>');
  }).always(function () {
    indicator.hide();
  });
});
