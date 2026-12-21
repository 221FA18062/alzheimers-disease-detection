import { useState, useRef, useCallback, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { predictAPI, explainAPI } from "../services/api";
import {
    UploadIcon,
    CheckCircleIcon,
    AlertTriangleIcon,
    ClockIcon,
    RefreshIcon,
    ScanIcon,
    ChainIcon,
} from "../components/Icons";

const SEVERITY_COLORS = {
    Mild: { bg: "rgba(234, 179, 8, 0.08)", border: "rgba(234, 179, 8, 0.2)", text: "#facc15", accent: "#eab308" },
    Moderate: { bg: "rgba(249, 115, 22, 0.08)", border: "rgba(249, 115, 22, 0.2)", text: "#fb923c", accent: "#f97316" },
    Severe: { bg: "rgba(239, 68, 68, 0.08)", border: "rgba(239, 68, 68, 0.2)", text: "#f87171", accent: "#ef4444" },
};

export default function DashboardPage() {
    const { user } = useAuth();
    const navigate = useNavigate();

    // Upload state
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [dragActive, setDragActive] = useState(false);
    const fileInputRef = useRef(null);

    // Prediction state
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    // Explanation state
    const [explanation, setExplanation] = useState(null);
    const [explanationLoading, setExplanationLoading] = useState(false);

    // History state
    const [history, setHistory] = useState([]);
    const [historyLoading, setHistoryLoading] = useState(false);

    // Load history on mount
    useEffect(() => {
        loadHistory();
    }, []);

    const loadHistory = async () => {
        setHistoryLoading(true);
        try {
            const res = await predictAPI.getHistory();
            setHistory(res.data.predictions);
        } catch {
            // Silently fail — history is optional
        }
        setHistoryLoading(false);
    };

    // ── File handling ────────────────────────────────────────────────────
    const handleFile = useCallback((selectedFile) => {
        setError(null);
        setResult(null);
        setExplanation(null);

        if (!selectedFile) return;

        const allowedTypes = ["image/jpeg", "image/jpg", "image/png"];
        if (!allowedTypes.includes(selectedFile.type)) {
            setError("Invalid file type. Please upload a JPG or PNG image.");
            return;
        }

        if (selectedFile.size > 10 * 1024 * 1024) {
            setError("File too large. Maximum size is 10 MB.");
            return;
        }

        setFile(selectedFile);

        // Generate preview
        const reader = new FileReader();
        reader.onload = (e) => setPreview(e.target.result);
        reader.readAsDataURL(selectedFile);
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        setDragActive(false);
        if (e.dataTransfer.files?.[0]) {
            handleFile(e.dataTransfer.files[0]);
        }
    }, [handleFile]);

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setDragActive(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setDragActive(false);
    }, []);

    // ── Predict ──────────────────────────────────────────────────────────
    const handlePredict = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);
        setResult(null);
        setExplanation(null);

        try {
            const res = await predictAPI.predict(file);
            setResult(res.data);
            loadHistory(); // Refresh history

            // Auto-fetch explanation
            fetchExplanation(res.data);
        } catch (err) {
            setError(
                err.response?.data?.error || "Prediction failed. Please try again."
            );
        }
        setLoading(false);
    };

    // ── Explanation (generated once per prediction, stored in DB) ───────────
    const fetchExplanation = async (predictionData) => {
        setExplanationLoading(true);
        try {
            const res = await explainAPI.explain({
                detected: predictionData.detected,
                confidence: predictionData.confidence,
                severity: predictionData.severity,
                severity_confidence: predictionData.severity_confidence,
                prediction_id: predictionData.prediction_id,
            });
            setExplanation(res.data.explanation);
        } catch {
            setExplanation(null); // Will show fallback
        }
        setExplanationLoading(false);
    };

    // ── Reset ────────────────────────────────────────────────────────────
    const handleReset = () => {
        setFile(null);
        setPreview(null);
        setResult(null);
        setError(null);
        setExplanation(null);
        if (fileInputRef.current) fileInputRef.current.value = "";
    };

    // ── Severity helper ──────────────────────────────────────────────────
    const getSeverityStyle = (severity) => SEVERITY_COLORS[severity] || {};

    return (
        <div className="dashboard">
            <div className="dashboard-header">
                <h1>Welcome, {user?.username}</h1>
                <p className="dashboard-subtitle">
                    Upload a brain MRI scan to begin analysis
                </p>
            </div>

            <div className="dashboard-grid">
                {/* ── LEFT: Upload + Preview ───────────────────────── */}
                <div className="dashboard-main">
                    <div className="upload-card">
                        {!result ? (
                            <>
                                {/* Upload Zone */}
                                <div
                                    className={`upload-zone ${dragActive ? "drag-active" : ""} ${preview ? "has-preview" : ""}`}
                                    onDrop={handleDrop}
                                    onDragOver={handleDragOver}
                                    onDragLeave={handleDragLeave}
                                    onClick={() => !preview && fileInputRef.current?.click()}
                                >
                                    <input
                                        ref={fileInputRef}
                                        type="file"
                                        accept=".jpg,.jpeg,.png"
                                        onChange={(e) => handleFile(e.target.files[0])}
                                        style={{ display: "none" }}
                                        id="mri-upload-input"
                                    />

                                    {preview ? (
                                        <div className="preview-container">
                                            <img
                                                src={preview}
                                                alt="MRI Preview"
                                                className="preview-image"
                                            />
                                            <div className="preview-info">
                                                <p className="preview-filename">{file?.name}</p>
                                                <p className="preview-size">
                                                    {(file?.size / 1024).toFixed(1)} KB
                                                </p>
                                            </div>
                                        </div>
                                    ) : (
                                        <>
                                            <div className="upload-icon">
                                                <UploadIcon size={24} />
                                            </div>
                                            <h3>Upload MRI Scan</h3>
                                            <p>
                                                Drag and drop your brain MRI image here, or click to
                                                browse
                                            </p>
                                            <p className="upload-hint">
                                                Supported formats: JPG, PNG · Max 10 MB
                                            </p>
                                        </>
                                    )}
                                </div>

                                {/* Actions */}
                                {error && (
                                    <div className="alert alert-error" style={{ margin: "0 20px" }}>
                                        {error}
                                    </div>
                                )}

                                <div className="upload-actions">
                                    {preview && (
                                        <>
                                            <button
                                                className="btn btn-ghost"
                                                onClick={handleReset}
                                                disabled={loading}
                                            >
                                                Clear
                                            </button>
                                            <button
                                                className="btn btn-primary btn-lg"
                                                onClick={handlePredict}
                                                disabled={loading}
                                                id="analyze-button"
                                            >
                                                {loading ? (
                                                    <>
                                                        <span className="spinner-small" />
                                                        Analyzing...
                                                    </>
                                                ) : (
                                                    <>
                                                        <ScanIcon size={18} />
                                                        Analyze Scan
                                                    </>
                                                )}
                                            </button>
                                        </>
                                    )}
                                </div>
                            </>
                        ) : (
                            /* ── Results View ───────────────────────── */
                            <div className="results-container">
                                <div className="results-header">
                                    <div className="results-header-left">
                                        {preview && (
                                            <img
                                                src={preview}
                                                alt="Scanned MRI"
                                                className="results-thumb"
                                            />
                                        )}
                                        <div>
                                            <h2 className="results-title">Analysis Complete</h2>
                                            <p className="results-filename">{file?.name}</p>
                                        </div>
                                    </div>
                                    <button
                                        className="btn btn-outline btn-sm"
                                        onClick={handleReset}
                                        id="new-scan-button"
                                    >
                                        <RefreshIcon size={14} />
                                        New Scan
                                    </button>
                                </div>

                                {/* Binary Result */}
                                <div
                                    className={`result-card ${result.detected ? "result-detected" : "result-clear"}`}
                                >
                                    <div className="result-status-icon">
                                        {result.detected ? (
                                            <AlertTriangleIcon size={28} />
                                        ) : (
                                            <CheckCircleIcon size={28} />
                                        )}
                                    </div>
                                    <div className="result-status-text">
                                        <h3>
                                            {result.detected
                                                ? "Alzheimer's Detected"
                                                : "No Detection"}
                                        </h3>
                                        <p>
                                            Confidence: <strong>{result.confidence}%</strong>
                                        </p>
                                    </div>
                                    <div className="confidence-bar-wrap">
                                        <div
                                            className="confidence-bar"
                                            style={{ width: `${result.confidence}%` }}
                                        />
                                    </div>
                                </div>

                                {/* Severity Result */}
                                {result.detected && result.severity && (
                                    <div
                                        className="severity-card"
                                        style={{
                                            background: getSeverityStyle(result.severity).bg,
                                            borderColor: getSeverityStyle(result.severity).border,
                                        }}
                                    >
                                        <div className="severity-header">
                                            <span
                                                className="severity-badge"
                                                style={{
                                                    background: getSeverityStyle(result.severity).accent,
                                                }}
                                            >
                                                {result.severity}
                                            </span>
                                            <span
                                                className="severity-confidence"
                                                style={{
                                                    color: getSeverityStyle(result.severity).text,
                                                }}
                                            >
                                                {result.severity_confidence}% confidence
                                            </span>
                                        </div>

                                        {result.severity_scores && (
                                            <div className="severity-breakdown">
                                                {Object.entries(result.severity_scores).map(
                                                    ([label, score]) => (
                                                        <div key={label} className="severity-score-row">
                                                            <span className="severity-label">{label}</span>
                                                            <div className="severity-bar-wrap">
                                                                <div
                                                                    className="severity-bar"
                                                                    style={{
                                                                        width: `${score}%`,
                                                                        background:
                                                                            getSeverityStyle(label).accent ||
                                                                            "#ccc",
                                                                    }}
                                                                />
                                                            </div>
                                                            <span className="severity-pct">{score}%</span>
                                                        </div>
                                                    )
                                                )}
                                            </div>
                                        )}
                                    </div>
                                )}

                                {/* Backend message (inconclusive / rejection) */}
                                {result.message && (
                                    <div className="alert alert-info" style={{ marginTop: "0.5rem" }}>
                                        {result.message}
                                    </div>
                                )}

                                {/* AI Explanation */}
                                <div className="explanation-card">
                                    <h3>
                                        <ScanIcon size={16} /> AI Explanation
                                    </h3>
                                    {explanationLoading ? (
                                        <div className="explanation-loading">
                                            <span className="spinner-small" />
                                            <p>Generating explanation...</p>
                                        </div>
                                    ) : explanation ? (
                                        <div className="explanation-text">{explanation}</div>
                                    ) : (
                                        <p className="explanation-fallback">
                                            {result.detected
                                                ? `The scan indicates signs of Alzheimer's disease with ${result.severity ?? "—"} severity. The model detected patterns consistent with neurodegeneration. Please consult a neurologist for a comprehensive clinical assessment.`
                                                : "The scan appears normal. No significant signs of Alzheimer's disease were detected. Regular check-ups are still recommended for ongoing brain health."}
                                        </p>
                                    )}
                                </div>

                                {/* Blockchain record (when Ganache is connected) */}
                                {result.blockchain && (
                                    <div className="blockchain-card">
                                        <h3>
                                            <ChainIcon size={16} /> Blockchain Record
                                        </h3>
                                        <div className="blockchain-details">
                                            <div className="blockchain-row">
                                                <span className="blockchain-label">Transaction hash</span>
                                                <code className="blockchain-value" title={result.blockchain.tx_hash}>
                                                    {result.blockchain.tx_hash.slice(0, 10)}…{result.blockchain.tx_hash.slice(-8)}
                                                </code>
                                            </div>
                                            {result.blockchain.block_number != null && (
                                                <div className="blockchain-row">
                                                    <span className="blockchain-label">Block</span>
                                                    <span className="blockchain-value">{result.blockchain.block_number}</span>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                </div>

                {/* ── RIGHT: History ───────────────────────────────── */}
                <div className="dashboard-sidebar">
                    <div className="history-card">
                        <div className="history-header">
                            <h3>
                                <ClockIcon size={16} /> Recent Scans
                            </h3>
                            <button
                                className="btn btn-ghost btn-sm"
                                onClick={loadHistory}
                                disabled={historyLoading}
                            >
                                <RefreshIcon size={14} />
                            </button>
                        </div>

                        {historyLoading && history.length === 0 ? (
                            <div className="history-loading">
                                <span className="spinner-small" />
                            </div>
                        ) : history.length === 0 ? (
                            <div className="history-empty">
                                <p>No scans yet</p>
                                <p className="history-empty-hint">
                                    Upload an MRI image to get started
                                </p>
                            </div>
                        ) : (
                            <div className="history-list">
                                {history.map((pred) => (
                                    <div
                                        key={pred.id}
                                        className="history-item history-item-clickable"
                                        onClick={() => navigate("/history", { state: { openPredictionId: pred.id } })}
                                    >
                                        <div
                                            className={`history-dot ${pred.detected ? "dot-detected" : "dot-clear"}`}
                                        />
                                        <div className="history-item-info">
                                            <span className="history-item-result">
                                                {pred.detected
                                                    ? `Detected · ${pred.severity}`
                                                    : "Not Detected"}
                                            </span>
                                            <span className="history-item-meta">
                                                {pred.confidence}% ·{" "}
                                                {new Date(pred.created_at).toLocaleDateString(
                                                    "en-IN",
                                                    {
                                                        day: "numeric",
                                                        month: "short",
                                                        hour: "2-digit",
                                                        minute: "2-digit",
                                                    }
                                                )}
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
