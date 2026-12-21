import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { BrainIcon } from "./Icons";

export default function Navbar() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const handleLogout = async () => {
        await logout();
        navigate("/login");
    };

    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <Link to="/" className="navbar-logo">
                    <span className="logo-icon">
                        <BrainIcon size={22} />
                    </span>
                    <span className="logo-text">AlzDetect</span>
                </Link>
            </div>

            <div className="navbar-links">
                {user ? (
                    <>
                        <Link to="/dashboard" className="nav-link">
                            Dashboard
                        </Link>
                        <Link to="/history" className="nav-link">
                            History
                        </Link>
                        <div className="nav-user">
                            <span className="nav-username">{user.username}</span>
                            <button onClick={handleLogout} className="btn btn-outline btn-sm">
                                Logout
                            </button>
                        </div>
                    </>
                ) : (
                    <>
                        <Link to="/login" className="nav-link">
                            Login
                        </Link>
                        <Link to="/register" className="btn btn-primary btn-sm">
                            Get Started
                        </Link>
                    </>
                )}
            </div>
        </nav>
    );
}
