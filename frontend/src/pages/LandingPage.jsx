import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import {
    BrainIcon,
    UploadIcon,
    ScanIcon,
    FileTextIcon,
    ChainIcon,
    ArrowRightIcon,
    CheckCircleIcon,
} from "../components/Icons";

export default function LandingPage() {
    const { user } = useAuth();

    return (
        <div className="landing">
            {/* Hero Section */}
            <section className="hero">
                <div className="hero-content">
                    <div className="hero-badge">AI-Powered Diagnostics</div>
                    <h1 className="hero-title">
                        Early Detection of
                        <span className="hero-title-accent"> Alzheimer's Disease</span>
                    </h1>
                    <p className="hero-subtitle">
                        Upload a brain MRI scan and receive instant AI-powered analysis with
                        severity classification and expert explanations.
                    </p>

                    {/* Trust indicators */}
                    <div className="hero-stats">
                        <div className="hero-stat">
                            <CheckCircleIcon size={14} />
                            <span>EfficientNetB0 Model</span>
                        </div>
                        <div className="hero-stat">
                            <CheckCircleIcon size={14} />
                            <span>2-Level Severity</span>
                        </div>
                        <div className="hero-stat">
                            <CheckCircleIcon size={14} />
                            <span>GPT-4o Insights</span>
                        </div>
                    </div>

                    <div className="hero-actions">
                        {user ? (
                            <Link to="/dashboard" className="btn btn-primary btn-lg">
                                Go to Dashboard
                                <span className="btn-arrow">
                                    <ArrowRightIcon size={16} />
                                </span>
                            </Link>
                        ) : (
                            <>
                                <Link to="/register" className="btn btn-primary btn-lg">
                                    Get Started Free
                                    <span className="btn-arrow">
                                        <ArrowRightIcon size={16} />
                                    </span>
                                </Link>
                                <Link to="/login" className="btn btn-outline btn-lg">
                                    Sign In
                                </Link>
                            </>
                        )}
                    </div>
                </div>
                <div className="hero-visual">
                    <div className="brain-graphic">
                        <div className="brain-ring ring-1"></div>
                        <div className="brain-ring ring-2"></div>
                        <div className="brain-ring ring-3"></div>
                        <div className="brain-center-icon">
                            <BrainIcon size={40} />
                        </div>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="features">
                <h2 className="section-title">How It Works</h2>
                <p className="section-subtitle">
                    Four steps from upload to diagnosis
                </p>
                <div className="features-grid">
                    <div className="feature-card">
                        <div className="feature-icon">
                            <UploadIcon size={22} />
                        </div>
                        <h3>Upload MRI</h3>
                        <p>
                            Upload a brain MRI scan image. Our system accepts common medical
                            imaging formats including JPG and PNG.
                        </p>
                    </div>
                    <div className="feature-card">
                        <div className="feature-icon">
                            <ScanIcon size={22} />
                        </div>
                        <h3>AI Analysis</h3>
                        <p>
                            Deep learning models trained via transfer learning detect
                            Alzheimer's and classify severity — Mild or Severe.
                        </p>
                    </div>
                    <div className="feature-card">
                        <div className="feature-icon">
                            <FileTextIcon size={22} />
                        </div>
                        <h3>AI Explanation</h3>
                        <p>
                            GPT-4o-mini generates a detailed, patient-friendly natural language
                            explanation of your diagnosis with next steps.
                        </p>
                    </div>
                    <div className="feature-card">
                        <div className="feature-icon">
                            <ChainIcon size={22} />
                        </div>
                        <h3>Blockchain Proof</h3>
                        <p>
                            Each diagnosis is stored on a local Ganache blockchain. You receive
                            a transaction hash for an immutable, tamper-proof audit trail.
                        </p>
                    </div>
                </div>
            </section>
        </div>
    );
}
