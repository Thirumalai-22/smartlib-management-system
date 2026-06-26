/**
 * SmartLib — Chart.js Dashboard Charts
 * Fetches data from /api/analytics/summary and renders all charts
 */
$(function () {
  if (!$('#loanChart, #langChart, #catChart').length) return;

  const palette = {
    primary: '#1B2B4B', accent: '#D4A853',
    success: '#2E7D5E', danger: '#B5341A',
    colors: ['#1B2B4B','#D4A853','#2E7D5E','#B5341A','#4A6FA5','#8B5E3C','#3D7A6B','#7B4F9E','#C2703A','#5C7A4E']
  };

  Chart.defaults.font.family = "'DM Sans', sans-serif";
  Chart.defaults.color = '#6B6B6B';

  $.getJSON('/api/analytics/summary', function (res) {
    if (res.status !== 'success') return;
    const d = res.data;

    /* ── Loan Trend (Line Chart) ─────────────────── */
    if ($('#loanChart').length && d.monthly_loans) {
      new Chart(document.getElementById('loanChart'), {
        type: 'line',
        data: {
          labels: d.monthly_loans.map(m => m.month),
          datasets: [{
            label: 'Loans',
            data: d.monthly_loans.map(m => m.count),
            borderColor: palette.accent,
            backgroundColor: 'rgba(212,168,83,.1)',
            tension: 0.4, fill: true, pointRadius: 4,
            pointBackgroundColor: palette.accent
          }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            x: { grid: { display: false } },
            y: { beginAtZero: true, grid: { color: 'rgba(0,0,0,.04)' } }
          }
        }
      });
    }

    /* ── Language Distribution (Donut) ───────────── */
    if ($('#langChart').length && d.language_distribution) {
      new Chart(document.getElementById('langChart'), {
        type: 'doughnut',
        data: {
          labels: d.language_distribution.map(l => l.language),
          datasets: [{
            data: d.language_distribution.map(l => l.count),
            backgroundColor: palette.colors,
            borderWidth: 2, borderColor: '#fff'
          }]
        },
        options: {
          responsive: true, maintainAspectRatio: false,
          cutout: '65%',
          plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, padding: 10, font: { size: 11 } } } }
        }
      });
    }

    /* ── Top Books (Horizontal Bar) ──────────────── */
    if ($('#topBooksChart').length && d.top_books) {
      new Chart(document.getElementById('topBooksChart'), {
        type: 'bar',
        data: {
          labels: d.top_books.map(b => b.title.length > 20 ? b.title.substring(0, 20) + '…' : b.title),
          datasets: [{
            label: 'Borrows',
            data: d.top_books.map(b => b.count),
            backgroundColor: palette.colors,
            borderRadius: 4
          }]
        },
        options: {
          indexAxis: 'y',
          responsive: true, maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            x: { beginAtZero: true, grid: { color: 'rgba(0,0,0,.04)' } },
            y: { grid: { display: false } }
          }
        }
      });
    }

  });

  /* ── Chart period toggle ─────────────────────── */
  $(document).on('click', '#loanChartToggle button', function () {
    $('#loanChartToggle button').removeClass('active');
    $(this).addClass('active');
  });
});
