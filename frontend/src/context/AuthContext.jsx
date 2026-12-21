import { createContext, useContext, useState, useEffect } from "react";
import { authAPI } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    // On mount, check if we have a stored token and validate it
    useEffect(() => {
        const token = localStorage.getItem("access_token");
        if (token) {
            authAPI
                .me()
                .then((res) => {
                    setUser(res.data.user);
                })
                .catch(() => {
                    // Token is invalid or expired
                    localStorage.removeItem("access_token");
                    localStorage.removeItem("user");
                    setUser(null);
                })
                .finally(() => setLoading(false));
        } else {
            setLoading(false);
        }
    }, []);

    const login = async (email, password) => {
        const res = await authAPI.login({ email, password });
        const { access_token, user: userData } = res.data;
        localStorage.setItem("access_token", access_token);
        localStorage.setItem("user", JSON.stringify(userData));
        setUser(userData);
        return userData;
    };

    const register = async (username, email, password) => {
        const res = await authAPI.register({ username, email, password });
        const { access_token, user: userData } = res.data;
        if (access_token && userData) {
            localStorage.setItem("access_token", access_token);
            localStorage.setItem("user", JSON.stringify(userData));
            setUser(userData);
        }
        return res.data;
    };

    const logout = async () => {
        try {
            await authAPI.logout();
        } catch {
            // Even if the API call fails, clear local state
        }
        localStorage.removeItem("access_token");
        localStorage.removeItem("user");
        setUser(null);
    };

    return (
        <AuthContext.Provider value={{ user, loading, login, register, logout }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
}
