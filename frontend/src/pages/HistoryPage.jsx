import { useState, useEffect, useCallback } from "react";
import { useLocation } from "react-router-dom";
import { predictAPI, explainAPI } from "../services/api";
import {
    ClockIcon,
    CheckCircleIcon,
    AlertTriangleIcon,
    RefreshIcon,
    ScanIcon,
    ChainIcon,
} from "../components/Icons";

const SEVERITY_COLORS = {
    Mild: { accent: "#eab308", text: "#facc15", bg: "rgba(234, 179, 8, 0.08)", border: "rgba(234, 179, 8, 0.2)" },
    Moderate: { accent: "#f97316", text: "#fb923c", bg: "rgba(249, 115, 22, 0.08)", border: "rgba(249, 115, 22, 0.2)" },
    Severe: { accent: "#ef4444", text: "#f87171", bg: "rgba(239, 68, 68, 0.08)", border: "rgba(239, 68, 68, 0.2)" },
};

export default function HistoryPage() {
    const location = useLocation();
    const [predictions, setPredictions] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selected, setSelected] = useState(null);
    const [explanation, setExplanation] = useState(null);
    const [explanationLoading, setExplanationLoading] = useState(false);

    const loadData = async () => {
        setLoading(true);
        try {
            const res = await predictAPI.getHistory();
            const preds = res.data.predictions;
            setPredictions(preds);

            // Auto-open detail if navigated from dashboard sidebar
            const targetId = location.state?.openPredictionId;
            if (targetId) {
                const target = preds.find((p) => p.id === targetId);
                if (target) {
                    setSelected(target);
                    setExplanation(target.explanation ?? null);
                }
                // Clear the state so refreshing won't re-trigger
                window.history.replaceState({}, "");
            }
        } catch {
            // silent fail
        }
        setLoading(false);
    };

    useEffect(() => {
        loadData();
    }, []);

    const openDetail = (pred) => {
        setSelected(pred);
        // Use stored explanation so we don't call the API again
        setExplanation(pred.explanation ?? null);
    };

    const closeDetail = () => {
        setSelected(null);
        setExplanation(null);
    };

    const fetchExplanation = useCallback(async () => {
        if (!selected) return;
        setExplanationLoading(true);
        try {
            const res = await explainAPI.explain({
                detected: selected.detected,
                confidence: selected.confidence,
                severity: selected.severity,
                severity_confidence: selected.severity_confidence,
                prediction_id: selected.id,
            });
            setExplanation(res.data.explanation);
            // Update the prediction in list so next open has it
            setPredictions((prev) =>
                prev.map((p) =>
                    p.id === selected.id
                        ? { ...p, explanation: res.data.explanation }
                        : p
                )
            );
        } catch {
            setExplanation(
                selected.detected
                    ? `Signs of Alzheimer's disease were detected with ${selected.confidence}% confidence. Severity: ${selected.severity ?? "—"}. Please consult a neurologist for a comprehensive clinical assessment.`
                    : "No significant signs of Alzheimer's disease were detected. Regular check-ups are still recommended."
            );
        }
        setExplanationLoading(false);
    }, [selected]);

    return (
        <div className="history-page">
            <div className="history-page-header">
                <div>
                    <h1>
                        <ClockIcon size={24} /> Scan History
                    </h1>
                    <p className="history-page-subtitle">
                        Your past MRI analysis results — click any row to view details
                    </p>
                </div>
                <button
                    className="btn btn-outline btn-sm"
                    onClick={loadData}
                    disabled={loading}
                >
                    <RefreshIcon size={14} /> Refresh
                </button>
            </div>

            {loading ? (
                <div className="history-page-loading">
                    <span className="spinner" />
                    <p>Loading history...</p>
                </div>
            ) : predictions.length === 0 ? (
                <div className="history-page-empty">
                    <ClockIcon size={48} />
                    <h2>No scans yet</h2>
                    <p>
                        Your prediction history will appear here after you upload
                        your first MRI scan.
                    </p>
                </div>
            ) : (
                <div className="history-table-wrap">
                    <table className="history-table" id="history-table">
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Result</th>
                                <th>Confidence</th>
                                <th>Severity</th>
                                <th>Date</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {predictions.map((pred, i) => (
                                <tr
                                    key={pred.id}
                                    className="history-row-clickable"
                                    onClick={() => openDetail(pred)}
                                >
                                    <td className="history-cell-num">
                                        {predictions.length - i}
                                    </td>
                                    <td>
                                        <span
                                            className={`history-badge ${pred.detected ? "badge-detected" : "badge-clear"}`}
                                        >
                                            {pred.detected ? (
                                                <>
                                                    <AlertTriangleIcon size={12} />
                                                    Detected
                                                </>
                                            ) : (
                                                <>
                                                    <CheckCircleIcon size={12} />
                                                    Clear
                                                </>
                                            )}
                                        </span>
                                    </td>
                                    <td>
                                        <span className="history-confidence">
                                            {pred.confidence}%
                                        </span>
                                    </td>
                                    <td>
                                        {pred.severity ? (
                                            <span
                                                className="severity-pill"
                                                style={{
                                                    background:
                                                        SEVERITY_COLORS[pred.severity]?.accent || "#ccc",
                                                }}
                                            >
                                                {pred.severity}
                                            </span>
                                        ) : (
                                            <span className="history-na">—</span>
                                        )}
                                    </td>
                                    <td className="history-cell-date">
                                        {new Date(pred.created_at).toLocaleDateString("en-IN", {
                                            day: "numeric",
                                            month: "short",
                                            year: "numeric",
                                            hour: "2-digit",
                                            minute: "2-digit",
                                        })}
                                    </td>
                                    <td className="history-cell-arrow">
                                        <span className="row-arrow">→</span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {/* ── Detail Modal ──────────────────────────────────────── */}
            {selected && (
                <div className="modal-overlay" onClick={closeDetail}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>Scan Details</h2>
                            <button className="modal-close" onClick={closeDetail}>
                                ✕
                            </button>
                        </div>

                        <div className="modal-body">
                            {/* Detection Result */}
                            <div
                                className={`detail-result-card ${selected.detected ? "result-detected" : "result-clear"}`}
                            >
                                <div className="detail-result-icon">
                                    {selected.detected ? (
                                        <AlertTriangleIcon size={32} />
                                    ) : (
                                        <CheckCircleIcon size={32} />
                                    )}
                                </div>
                                <div className="detail-result-info">
                                    <h3>
                                        {selected.detected
                                            ? "Alzheimer's Detected"
                                            : "No Detection"}
                                    </h3>
                                    <p>
                                        Confidence: <strong>{selected.confidence}%</strong>
                                    </p>
                                </div>
                            </div>

                            {/* Severity */}
                            {selected.detected && selected.severity && (
                                <div
                                    className="detail-severity-card"
                                    style={{
                                        background: SEVERITY_COLORS[selected.severity]?.bg || "rgba(255,255,255,0.04)",
                                        borderColor: SEVERITY_COLORS[selected.severity]?.border || "rgba(255,255,255,0.08)",
                                    }}
                                >
                                    <div className="detail-severity-row">
                                        <span className="detail-severity-label">Severity</span>
                                        <span
                                            className="severity-pill"
                                            style={{
                                                background: SEVERITY_COLORS[selected.severity]?.accent,
                                            }}
                                        >
                                            {selected.severity}
                                        </span>
                                    </div>
                                    {selected.severity_confidence && (
                                        <div className="detail-severity-row">
                                            <span className="detail-severity-label">
                                                Severity Confidence
                                            </span>
                                            <span
                                                style={{
                                                    color: SEVERITY_COLORS[selected.severity]?.text,
                                                    fontWeight: 600,
                                                }}
                                            >
                                                {selected.severity_confidence}%
                                            </span>
                                        </div>
                                    )}
                                </div>
                            )}

                            {/* Metadata */}
                            <div className="detail-meta-grid">
                                <div className="detail-meta-item">
                                    <span className="detail-meta-label">Scan ID</span>
                                    <span className="detail-meta-value">#{selected.id}</span>
                                </div>
                                <div className="detail-meta-item">
                                    <span className="detail-meta-label">Date</span>
                                    <span className="detail-meta-value">
                                        {new Date(selected.created_at).toLocaleDateString("en-IN", {
                                            day: "numeric",
                                            month: "long",
                                            year: "numeric",
                                            hour: "2-digit",
                                            minute: "2-digit",
                                        })}
                                    </span>
                                </div>
                                <div className="detail-meta-item">
                                    <span className="detail-meta-label">Image File</span>
                                    <span className="detail-meta-value detail-meta-mono">
                                        {selected.image_filename}
                                    </span>
                                </div>
                            </div>

                            {/* Blockchain record */}
                            {selected.tx_hash && (
                                <div className="detail-blockchain">
                                    <h4>
                                        <ChainIcon size={14} /> Blockchain Record
                                    </h4>
                                    <div className="blockchain-details">
                                        <div className="blockchain-row">
                                            <span className="blockchain-label">Transaction hash</span>
                                            <code className="blockchain-value" title={selected.tx_hash}>
                                                {selected.tx_hash.slice(0, 10)}…{selected.tx_hash.slice(-8)}
                                            </code>
                                        </div>
                                        {selected.block_number != null && (
                                            <div className="blockchain-row">
                                                <span className="blockchain-label">Block</span>
                                                <span className="blockchain-value">{selected.block_number}</span>
                                            </div>
                                        )}
                                        {selected.contract_address && (
                                            <div className="blockchain-row">
                                                <span className="blockchain-label">Contract</span>
                                                <code className="blockchain-value" title={selected.contract_address}>
                                                    {selected.contract_address.slice(0, 10)}…{selected.contract_address.slice(-6)}
                                                </code>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            )}

                            {/* AI Explanation */}
                            <div className="detail-explanation">
                                <div className="detail-explanation-header">
                                    <h4>
                                        <ScanIcon size={14} /> AI Explanation
                                    </h4>
                                    {/* Only show Generate when there is no explanation yet (e.g. retry after failed auto-fetch) */}
                                    {!explanation && !explanationLoading && (
                                        <button
                                            className="btn btn-primary btn-sm"
                                            onClick={fetchExplanation}
                                            type="button"
                                        >
                                            Generate
                                        </button>
                                    )}
                                </div>
                                {explanationLoading ? (
                                    <div className="detail-explanation-loading">
                                        <span className="spinner-small" />
                                        <p>Generating explanation...</p>
                                    </div>
                                ) : explanation ? (
                                    <p className="detail-explanation-text">{explanation}</p>
                                ) : (
                                    <p className="detail-explanation-placeholder">
                                        Click "Generate" to get an AI-powered explanation of this
                                        scan result.
                                    </p>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
