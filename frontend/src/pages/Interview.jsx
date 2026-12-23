import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import api from "../services/api";

export default function Interview() {
  const [analyses, setAnalyses] = useState([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState("");
  const [targetCompany, setTargetCompany] = useState("");
  const [questions, setQuestions] = useState([]);
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [openIndex, setOpenIndex] = useState(null);

  useEffect(() => {
    api.get("/analysis/history").then((res) => setAnalyses(res.data)).catch(() => setError("Could not load analysis history. Please try again."));
  }, []);

  const handleGenerate = async () => {
    if (!selectedAnalysis) return;
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post("/interview/generate", {
        analysis_id: selectedAnalysis,
        target_company: targetCompany || null,
      });
      setQuestions(data.questions);
      setSource(data.source);
      setOpenIndex(null);
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Could not generate questions.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-hull">
      <Navbar />
      <main className="max-w-3xl mx-auto px-6 py-10">
        <h1 className="font-display text-2xl font-semibold mb-1">Interview preparation</h1>
        <p className="text-mist text-sm mb-8">Questions generated from your actual skill gaps.</p>

        <div className="bg-panel border border-line rounded-xl p-6 mb-8">
          {analyses.length === 0 ? (
            <p className="text-mist text-sm">
              Run an ATS analysis first — questions are tailored to your matched and missing skills.
            </p>
          ) : (
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-mono text-mist mb-1.5">SELECT ANALYSIS</label>
                <select
                  value={selectedAnalysis}
                  onChange={(e) => setSelectedAnalysis(e.target.value)}
                  className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none"
                >
                  <option value="">Choose an analysis…</option>
                  {analyses.map((a) => (
                    <option key={a.id} value={a.id}>
                      Score {a.overall_score}% — {new Date(a.created_at).toLocaleDateString()}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-mono text-mist mb-1.5">TARGET COMPANY (OPTIONAL)</label>
                <input
                  type="text"
                  value={targetCompany}
                  onChange={(e) => setTargetCompany(e.target.value)}
                  placeholder="e.g. TCS, Infosys, Accenture"
                  className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog focus:border-amber outline-none"
                />
              </div>
              <button
                onClick={handleGenerate}
                disabled={!selectedAnalysis || loading}
                className="w-full bg-amber text-hull font-medium py-2.5 rounded-md hover:bg-amber/90 transition-colors disabled:opacity-50"
              >
                {loading ? "Generating questions…" : "Generate interview questions"}
              </button>
            </div>
          )}
          {error && <div className="mt-4 text-sm text-danger">{error}</div>}
        </div>

        {questions.length > 0 && (
          <div className="space-y-3">
            <p className="text-xs text-mist">{source === "groq" ? "AI-generated practice questions" : "Skill-based practice templates (AI provider not configured or unavailable)"}</p>
            {questions.map((q, i) => (
              <div key={i} className="bg-panel border border-line rounded-xl overflow-hidden">
                <button
                  onClick={() => setOpenIndex(openIndex === i ? null : i)}
                  className="w-full text-left px-6 py-4 flex items-center justify-between hover:bg-panelLight transition-colors"
                >
                  <div>
                    <span className="text-xs font-mono text-cyan uppercase mr-3">{q.category}</span>
                    <span className="text-xs font-mono text-mist">{q.difficulty}</span>
                    <p className="text-fog mt-1">{q.question}</p>
                  </div>
                  <span className="text-mist ml-4">{openIndex === i ? "−" : "+"}</span>
                </button>
                {openIndex === i && (
                  <div className="px-6 pb-4 border-t border-line pt-3">
                    <p className="text-sm text-mist mb-2"><span className="text-fog font-medium">Model answer: </span>{q.model_answer}</p>
                    {q.follow_up?.length > 0 && (
                      <p className="text-sm text-mist">
                        <span className="text-fog font-medium">Follow-up: </span>{q.follow_up.join(" · ")}
                      </p>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
