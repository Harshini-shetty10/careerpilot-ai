import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(name, email, password);
      navigate("/dashboard");
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Could not create account.");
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
          <h1 className="font-display text-xl font-semibold mb-1">Create your account</h1>
          <p className="text-mist text-sm mb-6">Start scoring your resume in minutes.</p>

          {error && (
            <div className="mb-4 text-sm text-danger bg-danger/10 border border-danger/30 rounded-md px-3 py-2">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-mono text-mist mb-1.5">FULL NAME</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none transition-colors"
                placeholder="Jane Doe"
              />
            </div>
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
                minLength={8} maxLength={72}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none transition-colors"
                placeholder="At least 8 characters"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full bg-amber text-hull font-medium py-2.5 rounded-md hover:bg-amber/90 transition-colors disabled:opacity-50"
            >
              {loading ? "Creating account…" : "Create account"}
            </button>
          </form>

          <p className="text-center text-sm text-mist mt-6">
            Already have an account?{" "}
            <Link to="/login" className="text-amber hover:underline">
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
