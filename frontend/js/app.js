/**
 * MediScan AI — Main Application Controller
 * Vanilla JS SPA with state management and API integration.
 */

const API_BASE = window.location.origin + '/api';
let currentReportId = null;
let pollInterval = null;
let allReports = [];

// ─── State Management ─────────────────────────────────────────────────────────

function showView(viewName) {
  document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
  document.getElementById(`view-${viewName}`).classList.add('active');

  // Update sidebar nav
  document.querySelectorAll('.sidebar-nav-item').forEach(btn => btn.classList.remove('active'));
  const navBtn = document.getElementById(`nav-${viewName}`);
  if (navBtn) navBtn.classList.add('active');

  if (viewName === 'dashboard') loadDashboard();
}

// ─── File Upload ──────────────────────────────────────────────────────────────

const uploadZone = document.getElementById('upload-zone');
const fileInput = document.getElementById('file-input');

uploadZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', () => {
  uploadZone.classList.remove('drag-over');
});

uploadZone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) processFile(file);
});

fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (file) processFile(file);
  fileInput.value = ''; // Reset so same file can be re-uploaded
});

async function processFile(file) {
  // Validate
  const allowed = ['.pdf', '.png', '.jpg', '.jpeg', '.txt'];
  const ext = '.' + file.name.split('.').pop().toLowerCase();
  if (!allowed.includes(ext)) {
    showToast(`❌ File type "${ext}" not supported. Use: PDF, PNG, JPG, TXT`, 'error');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showToast('❌ File too large. Maximum size is 10 MB.', 'error');
    return;
  }

  // Show processing view
  showView('processing');
  document.getElementById('processing-filename').textContent = file.name;
  setProcessingStep('step-upload', 'active');

  try {
    const formData = new FormData();
    formData.append('file', file);

    setProcessingStep('step-upload', 'done');
    setProcessingStep('step-parse', 'active');

    const response = await fetch(`${API_BASE}/reports/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Upload failed');
    }

    const report = await response.json();
    currentReportId = report.id;

    setProcessingStep('step-parse', 'done');
    setProcessingStep('step-ai', 'active');

    // Poll for completion
    startPolling(report.id, file.name);

  } catch (err) {
    showToast(`❌ ${err.message}`, 'error');
    showView('upload');
  }
}

function setProcessingStep(stepId, state) {
  const step = document.getElementById(stepId);
  if (!step) return;
  step.classList.remove('active', 'done');
  if (state === 'active') step.classList.add('active');
  if (state === 'done') step.classList.add('done');
}

// ─── Polling ──────────────────────────────────────────────────────────────────

function startPolling(reportId, filename) {
  let attempts = 0;
  const MAX_ATTEMPTS = 60; // 2 minutes max

  pollInterval = setInterval(async () => {
    attempts++;
    if (attempts > MAX_ATTEMPTS) {
      clearInterval(pollInterval);
      showToast('⏱️ Analysis is taking longer than expected. Check Dashboard later.', 'info');
      showView('upload');
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/reports/${reportId}`);
      if (!response.ok) return;

      const report = await response.json();

      if (report.status === 'done') {
        clearInterval(pollInterval);
        setProcessingStep('step-ai', 'done');
        setProcessingStep('step-flag', 'done');
        setProcessingStep('step-done', 'done');

        await new Promise(r => setTimeout(r, 600));
        renderResults(report);
        loadSidebarHistory();
        showToast('✅ Analysis complete!', 'success');

      } else if (report.status === 'error') {
        clearInterval(pollInterval);
        showToast(`❌ Analysis failed: ${report.error_message || 'Unknown error'}`, 'error');
        showView('upload');

      } else if (report.status === 'processing') {
        setProcessingStep('step-ai', 'active');
      }

    } catch (err) {
      console.warn('Poll error:', err);
    }
  }, 2000);
}

// ─── Results Rendering ────────────────────────────────────────────────────────

function renderResults(report) {
  currentReportId = report.id;
  const analysis = report.analysis;

  // Header
  document.getElementById('results-title').textContent =
    analysis ? analysis.report_type : report.filename;
  document.getElementById('results-subtitle').textContent =
    `${report.filename}${report.patient_name ? ' • ' + report.patient_name : ''}${report.report_date ? ' • ' + report.report_date : ''}`;

  // Risk Badge
  const riskBadge = document.getElementById('results-risk-badge');
  const riskConfig = {
    normal: { icon: '✅', label: 'All Normal', cls: 'normal' },
    monitor: { icon: '⚠️', label: 'Monitor', cls: 'monitor' },
    urgent: { icon: '🚨', label: 'Urgent', cls: 'urgent' },
  };
  const risk = riskConfig[analysis?.risk_level] || riskConfig.normal;
  riskBadge.className = `risk-badge ${risk.cls}`;
  riskBadge.textContent = `${risk.icon} ${risk.label}`;

  // Summary
  document.getElementById('summary-text').textContent =
    analysis?.summary || 'No summary available.';

  // Stats
  const metrics = analysis?.metrics || [];
  const normal = metrics.filter(m => m.status === 'normal').length;
  const flagged = metrics.filter(m => m.status === 'low' || m.status === 'high').length;
  const critical = metrics.filter(m => m.status === 'critical').length;

  document.getElementById('stat-total').textContent = metrics.length;
  document.getElementById('stat-normal').textContent = normal;
  document.getElementById('stat-flagged').textContent = flagged;
  document.getElementById('stat-critical').textContent = critical;

  // Metrics Table
  renderMetricsTable(metrics);

  // Recommendations
  const recList = document.getElementById('recommendations-list');
  const recs = analysis?.recommendations || [];
  recList.innerHTML = recs.length
    ? recs.map(r => `<li>${escapeHtml(r)}</li>`).join('')
    : '<li>Consult your healthcare provider for personalised guidance.</li>';

  // Disclaimer
  if (analysis?.disclaimer) {
    document.getElementById('disclaimer-text').textContent = analysis.disclaimer;
  }

  showView('results');
}

function renderMetricsTable(metrics) {
  const container = document.getElementById('metrics-container');

  if (!metrics.length) {
    container.innerHTML = '<div class="empty-state"><p>No lab values extracted.</p></div>';
    return;
  }

  // Group by category
  const groups = {};
  metrics.forEach(m => {
    const cat = m.category || 'Other';
    if (!groups[cat]) groups[cat] = [];
    groups[cat].push(m);
  });

  const categoryIcons = {
    'CBC': '🩸', 'Lipid': '💉', 'Metabolic': '⚗️', 'Liver': '🫀',
    'Thyroid': '🦋', 'Vitamins': '💊', 'Other': '🔬',
  };

  container.innerHTML = Object.entries(groups).map(([cat, items]) => `
    <div class="category-group">
      <div class="category-title">
        ${categoryIcons[cat] || '🔬'} ${escapeHtml(cat)}
        <span style="color: var(--text-muted); font-weight: 400;">(${items.length})</span>
      </div>
      <table class="metrics-table">
        <thead>
          <tr>
            <th>Test Name</th>
            <th>Value</th>
            <th>Reference Range</th>
            <th>Status</th>
            <th>Trend</th>
          </tr>
        </thead>
        <tbody>
          ${items.map(m => renderMetricRow(m)).join('')}
        </tbody>
      </table>
    </div>
  `).join('');
}

function renderMetricRow(m) {
  const statusLabel = { normal: '✓ Normal', low: '↓ Low', high: '↑ High', critical: '⚡ Critical' };
  const refRange = (m.reference_min != null && m.reference_max != null)
    ? `${m.reference_min} – ${m.reference_max} ${escapeHtml(m.unit || '')}`
    : `${escapeHtml(m.unit || '')}`;

  // Calculate position for range bar
  let barPercent = 50;
  if (m.reference_min != null && m.reference_max != null) {
    const range = m.reference_max - m.reference_min;
    barPercent = Math.min(100, Math.max(0, ((m.value - m.reference_min) / range) * 100));
  }

  return `
    <tr>
      <td class="metric-name">${escapeHtml(m.name)}</td>
      <td class="metric-value" style="color: ${statusColor(m.status)};">
        ${m.value} <span style="font-size:0.75rem; color: var(--text-muted);">${escapeHtml(m.unit || '')}</span>
      </td>
      <td class="metric-reference">${refRange}</td>
      <td>
        <span class="metric-status-chip ${m.status}">${statusLabel[m.status] || m.status}</span>
      </td>
      <td>
        <div class="range-bar-container">
          <div class="range-bar">
            <div class="range-bar-fill ${m.status}" style="width: ${barPercent}%;"></div>
          </div>
        </div>
      </td>
    </tr>
  `;
}

function statusColor(status) {
  return {
    normal: 'var(--accent-green)',
    low: 'var(--accent-primary)',
    high: 'var(--accent-yellow)',
    critical: 'var(--accent-critical)',
  }[status] || 'var(--text-primary)';
}

// ─── Dashboard ────────────────────────────────────────────────────────────────

async function loadDashboard() {
  const grid = document.getElementById('dashboard-grid');
  grid.innerHTML = '<div style="grid-column:1/-1; text-align:center; padding: 40px;"><div class="spinner"></div></div>';

  try {
    const response = await fetch(`${API_BASE}/reports/?limit=50`);
    const reports = await response.json();
    allReports = reports;

    if (!reports.length) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column:1/-1;">
          <div class="empty-state-icon">📋</div>
          <h3>No reports yet</h3>
          <p>Upload your first medical report to get started</p>
        </div>`;
      return;
    }

    grid.innerHTML = reports.map(r => reportCard(r)).join('');
  } catch (err) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><p>Failed to load reports</p></div>`;
  }
}

function reportCard(report) {
  const fileIcons = { pdf: '📄', image: '🖼️', text: '📝' };
  const riskColors = { normal: 'var(--accent-green)', monitor: 'var(--accent-yellow)', urgent: 'var(--accent-red)' };
  const date = new Date(report.created_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });

  return `
    <div class="report-card" onclick="openReport('${report.id}')">
      <div class="report-card-header">
        <div style="display:flex; align-items:center; gap: 12px;">
          <div class="report-card-icon">${fileIcons[report.file_type] || '📄'}</div>
          <div>
            <div class="report-card-name" title="${escapeHtml(report.filename)}">${escapeHtml(report.filename)}</div>
            <div class="report-card-date">${date}</div>
          </div>
        </div>
        ${report.risk_level ? `<span class="metric-status-chip ${report.risk_level === 'urgent' ? 'critical' : 'normal'}" style="font-size:0.7rem;">
          ${report.risk_level}
        </span>` : ''}
      </div>
      ${report.patient_name ? `<div style="font-size:0.8rem; color: var(--text-secondary); margin-top: 4px;">👤 ${escapeHtml(report.patient_name)}</div>` : ''}
      <div class="report-card-status">
        <div class="status-dot ${report.status}"></div>
        <span style="font-size: 0.78rem; color: var(--text-muted);">${report.status}</span>
        ${report.risk_level ? `<span style="margin-left:auto; width:8px; height:8px; border-radius:50%; background:${riskColors[report.risk_level] || 'transparent'}; display:inline-block;"></span>` : ''}
      </div>
    </div>`;
}

async function openReport(reportId) {
  try {
    const response = await fetch(`${API_BASE}/reports/${reportId}`);
    if (!response.ok) throw new Error('Not found');
    const report = await response.json();
    renderResults(report);
  } catch (err) {
    showToast('❌ Failed to load report', 'error');
  }
}

// ─── Delete Report ────────────────────────────────────────────────────────────

async function deleteCurrentReport() {
  if (!currentReportId) return;
  if (!confirm('Delete this report? This cannot be undone.')) return;

  try {
    const response = await fetch(`${API_BASE}/reports/${currentReportId}`, { method: 'DELETE' });
    if (response.status === 204) {
      currentReportId = null;
      showToast('🗑️ Report deleted', 'info');
      showView('upload');
      loadSidebarHistory();
    }
  } catch (err) {
    showToast('❌ Failed to delete report', 'error');
  }
}

// ─── Sidebar History ──────────────────────────────────────────────────────────

async function loadSidebarHistory() {
  const container = document.getElementById('sidebar-history');
  try {
    const response = await fetch(`${API_BASE}/reports/?limit=10`);
    const reports = await response.json();

    if (!reports.length) {
      container.innerHTML = `
        <div class="empty-state" style="padding: 20px;">
          <div style="font-size: 2rem; margin-bottom: 8px;">📋</div>
          <p style="font-size: 0.78rem; color: var(--text-muted);">No reports yet</p>
        </div>`;
      return;
    }

    container.innerHTML = reports.map(r => `
      <div class="history-item" onclick="openReport('${r.id}')">
        <div class="history-item-name">${escapeHtml(r.filename)}</div>
        <div class="history-item-meta">
          <div class="status-dot ${r.status}" style="width:6px; height:6px; flex-shrink:0;"></div>
          ${r.status}
          ${r.risk_level ? `• <span style="color: ${r.risk_level === 'urgent' ? 'var(--accent-red)' : r.risk_level === 'monitor' ? 'var(--accent-yellow)' : 'var(--accent-green)'};">${r.risk_level}</span>` : ''}
        </div>
      </div>
    `).join('');
  } catch (err) {
    container.innerHTML = '<p style="padding:12px; font-size:0.78rem; color:var(--text-muted);">Failed to load</p>';
  }
}

// ─── Toast Notifications ──────────────────────────────────────────────────────

function showToast(message, type = 'info', duration = 4000) {
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'slideIn 0.3s ease reverse';
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// ─── Utils ────────────────────────────────────────────────────────────────────

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ─── Model Status ─────────────────────────────────────────────────────────────

async function checkModelStatus() {
  const badge = document.getElementById('model-badge');
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    const ollama = data.ollama || {};
    const model = data.model || 'unknown';
    const shortModel = model.split(':')[0]; // e.g. "llama3.2" from "llama3.2:3b"

    if (ollama.ollama_running && ollama.model_ready) {
      badge.textContent = `✅ ${model}`;
      badge.style.background = 'rgba(16,185,129,0.1)';
      badge.style.borderColor = 'rgba(16,185,129,0.3)';
      badge.style.color = '#10b981';
    } else if (ollama.ollama_running && !ollama.model_ready) {
      badge.textContent = `⬇️ Pulling ${shortModel}...`;
      badge.style.color = 'var(--accent-yellow)';
      showToast(`⬇️ Model ${model} not found locally. Run: ollama pull ${model}`, 'info', 8000);
    } else {
      badge.textContent = '🔴 Ollama offline';
      badge.style.color = 'var(--accent-red)';
      showToast('🔴 Ollama is not running. Start with: ollama serve', 'error', 8000);
    }
  } catch {
    badge.textContent = '⚠️ Backend offline';
    badge.style.color = 'var(--accent-yellow)';
  }
}

// ─── Init ─────────────────────────────────────────────────────────────────────

loadSidebarHistory();
checkModelStatus();
