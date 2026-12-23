import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Invalid email or password.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-hull flex items-center justify-center px-6">
      <div className="w-full max-w-sm">
        <Link to="/" className="flex items-center gap-2 justify-center mb-8">
          <span className="w-2 h-2 rounded-full bg-amber shadow-[0_0_8px_2px_rgba(255,176,32,0.6)]" />
          <span className="font-display font-semibold text-fog">CareerPilot AI</span>
        </Link>
        <div className="bg-panel border border-line rounded-xl p-8">
          <h1 className="font-display text-xl font-semibold mb-1">Welcome back</h1>
          <p className="text-mist text-sm mb-6">Sign in to continue your placement prep.</p>

          {error && (
            <div className="mb-4 text-sm text-danger bg-danger/10 border border-danger/30 rounded-md px-3 py-2">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-mono text-mist mb-1.5">EMAIL</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none transition-colors"
                placeholder="you@college.edu"
              />
            </div>
            <div>
              <label className="block text-xs font-mono text-mist mb-1.5">PASSWORD</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none transition-colors"
                placeholder="••••••••"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-amber text-hull font-medium py-2.5 rounded-md hover:bg-amber/90 transition-colors disabled:opacity-50"
            >
              {loading ? "Signing in…" : "Sign in"}
            </button>
          </form>

          <p className="text-center text-sm text-mist mt-6">
            No account?{" "}
            <Link to="/register" className="text-amber hover:underline">
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
