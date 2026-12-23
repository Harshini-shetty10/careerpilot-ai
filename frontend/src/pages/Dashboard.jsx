import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import Navbar from "../components/Navbar";
import ScoreGauge from "../components/ScoreGauge";
import api from "../services/api";

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/dashboard/summary")
      .then((res) => setSummary(res.data))
      .catch(() => setError("Could not load dashboard data."));
  }, []);

  const trendData = summary?.score_trend?.map((t, i) => ({
    name: `#${i + 1}`,
    score: t.overall_score,
  })) || [];

  return (
    <div className="min-h-screen bg-hull">
      <Navbar />
      <main className="max-w-6xl mx-auto px-6 py-10">
        <h1 className="font-display text-2xl font-semibold mb-1">Mission control</h1>
        <p className="text-mist text-sm mb-8">Your placement readiness at a glance.</p>

        {error && <div className="text-danger text-sm mb-4">{error}</div>}

        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <div className="bg-panel border border-line rounded-xl p-6 flex flex-col items-center justify-center">
            <ScoreGauge score={summary?.latest_score ?? 0} label="Latest ATS Score" size={160} />
          </div>

          <div className="bg-panel border border-line rounded-xl p-6 md:col-span-2">
            <h3 className="font-mono text-xs text-mist uppercase tracking-widest mb-4">Score trend</h3>
            {trendData.length > 0 ? (
              <ResponsiveContainer width="100%" height={160}>
                <LineChart data={trendData}>
                  <CartesianGrid stroke="#262C3A" strokeDasharray="3 3" />
                  <XAxis dataKey="name" stroke="#8B94A8" fontSize={12} />
                  <YAxis stroke="#8B94A8" fontSize={12} domain={[0, 100]} />
                  <Tooltip contentStyle={{ background: "#12161F", border: "1px solid #262C3A", borderRadius: 8 }} />
                  <Line type="monotone" dataKey="score" stroke="#FFB020" strokeWidth={2} dot={{ fill: "#FFB020" }} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-40 flex items-center justify-center text-mist text-sm">
                No analyses yet — run your first one to see your trend.
              </div>
            )}
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <StatCard label="Resumes uploaded" value={summary?.resume_count ?? "—"} />
          <StatCard label="Analyses run" value={summary?.analysis_count ?? "—"} />
          <StatCard label="Interview sessions" value={summary?.interview_session_count ?? "—"} />
        </div>

        <div className="flex gap-4">
          <Link
            to="/analyze"
            className="bg-amber text-hull font-medium px-5 py-2.5 rounded-md hover:bg-amber/90 transition-colors"
          >
            Run new analysis →
          </Link>
          <Link
            to="/interview"
            className="border border-line text-fog px-5 py-2.5 rounded-md hover:border-mist transition-colors"
          >
            Practice interview questions
          </Link>
        </div>
      </main>
    </div>
  );
}

function StatCard({ label, value }) {
  return (
    <div className="bg-panel border border-line rounded-xl p-6">
      <div className="text-3xl font-mono font-bold text-fog">{value}</div>
      <div className="text-xs text-mist uppercase tracking-widest mt-1">{label}</div>
    </div>
  );
}
