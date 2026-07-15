import React from 'react';
import { FileText, CheckCircle, AlertTriangle, AlertCircle } from 'lucide-react';

export default function ReportDashboard({ reports, onOpen, onUpload }) {
  if (!reports || reports.length === 0) {
    return (
      <div className="dashboard-empty">
        <FileText size={48} opacity={0.5} />
        <h3>No reports yet</h3>
        <button onClick={onUpload} className="btn-primary mt-4">Upload First Report</button>
      </div>
    );
  }

  const getRiskIcon = (risk) => {
    if (risk === 'urgent') return <AlertCircle color="var(--red)" size={16} />;
    if (risk === 'monitor') return <AlertTriangle color="var(--yellow)" size={16} />;
    if (risk === 'normal') return <CheckCircle color="var(--green)" size={16} />;
    return null;
  };

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>📊 Report Dashboard</h2>
        <button onClick={onUpload} className="btn-primary">Upload New</button>
      </div>
      <div className="reports-grid">
        {reports.map(r => (
          <div key={r.id} className="report-card glass" onClick={() => onOpen(r.id)}>
            <div className="card-header">
              <div className="card-icon"><FileText size={20} /></div>
              <div className="card-title">
                <h4>{r.filename}</h4>
                <span className="date">{new Date(r.created_at).toLocaleDateString()}</span>
              </div>
            </div>
            <div className="card-footer">
              <span className={`status ${r.status}`}>{r.status}</span>
              {r.risk_level && (
                <span className="risk-level">
                  {getRiskIcon(r.risk_level)} {r.risk_level}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
