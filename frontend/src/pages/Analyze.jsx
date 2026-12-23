import { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import Navbar from "../components/Navbar";
import ScoreGauge from "../components/ScoreGauge";
import api from "../services/api";
import CareerAdvice, { ResumeProfile } from "../components/CareerAdvice";

const STAGES = ["upload", "jd", "results"];

export default function Analyze() {
  const [searchParams, setSearchParams] = useSearchParams();
  const previousId=searchParams.get("analysis");
  const [stage, setStage] = useState(previousId ? "results" : "upload");
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeId, setResumeId] = useState(null);
  const [profile, setProfile] = useState(null);
  const [profileError, setProfileError] = useState("");
  const [jdText, setJdText] = useState("");
  const [jdFile, setJdFile] = useState(null);
  const [jdTitle, setJdTitle] = useState("");
  const [jdId, setJdId] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(()=>{
    if(!previousId)return;
    let active=true; setLoading(true); setError("");
    api.get(`/analysis/${previousId}`).then(r=>{if(active){setResult(r.data);setStage("results")}}).catch(()=>{if(active){setError("Could not open this analysis.");setStage("upload")}}).finally(()=>{if(active)setLoading(false)});
    return ()=>{active=false};
  },[previousId]);

  const handleResumeUpload = async () => {
    if (!resumeFile) return;
    setLoading(true);
    setError("");
    try {
      const formData = new FormData();
      formData.append("file", resumeFile);
      const { data } = await api.post("/resumes/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResumeId(data.id);
      setStage("jd");
      setProfileError("");
      try { const p = await api.get(`/resumes/${data.id}/profile`); setProfile(p.data); } catch { setProfileError("Could not load career profile. You can still run a job-specific analysis."); }
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Could not parse resume.");
    } finally {
      setLoading(false);
    }
  };

  const handleJdSubmit = async () => {
    if (!jdText.trim() && !jdFile) return;
    setLoading(true);
    setError("");
    try {
      const formData = new FormData();
      if (jdTitle.trim()) formData.append("title", jdTitle.trim());
      if (jdFile) formData.append("file", jdFile); else formData.append("raw_text", jdText);
      const { data } = await api.post(jdFile ? "/job-descriptions/upload" : "/job-descriptions/text", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setJdId(data.id);
      await runAnalysis(resumeId, data.id);
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Could not submit job description.");
      setLoading(false);
    }
  };

  const runAnalysis = async (rId, jId) => {
    try {
      const { data } = await api.post("/analysis/run", {
        resume_id: rId,
        job_description_id: jId,
      });
      setResult(data);
      setStage("results");
    } catch (err) {
      setError((typeof err.response?.data?.detail === "string" ? err.response.data.detail : Array.isArray(err.response?.data?.detail) ? err.response.data.detail.map(i => i.msg).join("; ") : "") || "Analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-hull">
      <Navbar />
      <main className={`${stage==="results"?"max-w-5xl":"max-w-3xl"} mx-auto px-5 sm:px-6 py-10`}>
        <h1 className="font-display text-2xl font-semibold mb-1">{stage==="results" ? "Your match report" : "Resume analysis"}</h1>
        <p className="text-mist text-sm mb-8">
          {stage==="results" ? (result?.job_title || "Resume-to-job analysis") : `Step ${STAGES.indexOf(stage)+1} of ${STAGES.length}`}
        </p>

        {error && (
          <div className="mb-6 text-sm text-danger bg-danger/10 border border-danger/30 rounded-md px-3 py-2">
            {error}
          </div>
        )}

        {stage === "upload" && (
          <div className="bg-panel border border-line rounded-xl p-8">
            <h2 className="font-display font-semibold mb-4">Upload your resume</h2>
            <p className="text-xs text-mist mb-4">Your extracted resume text is saved to your account. Use a sample resume for demos and remove sensitive information.</p>
            <label className="block border-2 border-dashed border-line rounded-lg p-10 text-center cursor-pointer hover:border-amber/50 transition-colors">
              <input
                type="file"
                accept=".pdf,.docx"
                className="hidden"
                onChange={(e) => setResumeFile(e.target.files[0])}
              />
              <div className="text-mist text-sm">
                {resumeFile ? (
                  <span className="text-fog font-mono">{resumeFile.name}</span>
                ) : (
                  <>Click to select a PDF or DOCX file<br /><span className="text-xs">Max 5MB</span></>
                )}
              </div>
            </label>
            <button
              onClick={handleResumeUpload}
              disabled={!resumeFile || loading}
              className="mt-6 w-full bg-amber text-hull font-medium py-2.5 rounded-md hover:bg-amber/90 transition-colors disabled:opacity-50"
            >
              {loading ? "Parsing resume…" : "Continue"}
            </button>
          </div>
        )}

        {stage === "jd" && (<>
          <div className="bg-panel border border-line rounded-xl p-8">
            <h2 className="font-display font-semibold mb-4">Add the job description</h2>
            <label className="block text-xs text-mist mb-2">Job title (optional)</label><input value={jdTitle} onChange={e => setJdTitle(e.target.value)} maxLength={100} placeholder="e.g. Software Engineer" className="w-full bg-hull border border-line rounded-md px-3 py-2 mb-4" />
            <label className="block text-xs text-mist mb-2">Paste the job description or choose a PDF/DOCX file</label>
            <input type="file" accept=".pdf,.docx" onChange={e => setJdFile(e.target.files[0] || null)} className="block text-sm text-mist mb-4 w-full"/>
            <textarea
              disabled={!!jdFile}
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
              rows={10}
              className="w-full bg-hull border border-line rounded-md px-3 py-2 text-fog text-sm focus:border-amber outline-none transition-colors resize-none"
              placeholder="Paste the full job description here…"
            />
            <button
              onClick={handleJdSubmit}
              disabled={(!jdText.trim() && !jdFile) || loading}
              className="mt-6 w-full bg-amber text-hull font-medium py-2.5 rounded-md hover:bg-amber/90 transition-colors disabled:opacity-50"
            >
              {loading ? "Running analysis…" : "Run ATS analysis & tailor resume"}
            </button>
          </div>
          <div className="mt-6">{profileError && <p className="text-sm text-danger mb-4">{profileError}</p>}<ResumeProfile profile={profile}/></div>
        </>)}

        {stage === "results" && !result && loading && <p className="text-mist">Opening saved analysis…</p>}
        {stage === "results" && result && <><nav aria-label="Report sections" className="cp-report-jump mb-6"><a href="#ats-report">ATS score</a><a href="#keyword-review">JD keywords</a><a href="#resume-studio">Resume studio</a><a href="#career-roles">Career fit</a></nav><ResultsView result={result} /><div className="mt-6"><CareerAdvice analysisId={result.id}/></div><div className="flex flex-wrap gap-3 mt-6"><Link to="/interview" className="bg-amber text-hull rounded-md px-4 py-2">Practice interview questions</Link><button onClick={() => {setSearchParams({}); setStage("upload"); setResumeFile(null); setProfile(null); setProfileError(""); setJdFile(null); setJdText(""); setResult(null); setError("");}} className="border border-line rounded-md px-4 py-2">New analysis</button></div></>}
      </main>
    </div>
  );
}

function ResultsView({ result }) {
  return (
    <div id="ats-report" className="space-y-6 scroll-mt-28">
      <div className="bg-panel border border-line rounded-xl p-8 flex flex-col md:flex-row gap-8 items-center">
        <ScoreGauge score={result.overall_score} label="Overall ATS Score" size={180} />
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 flex-1 w-full font-mono text-sm">
          <ScoreRow label="Skill match" value={result.skill_match_score} />
          <ScoreRow label="Keyword match" value={result.keyword_match_score} />
          <ScoreRow label="Semantic fit" value={result.semantic_similarity_score} />
          <ScoreRow label="Education match" value={result.education_match_score} />
        </div>
      </div>

      <p className="text-sm text-mist">This is an indicative, explainable resume-to-job score, not a prediction of hiring outcomes. Unavailable components are excluded and remaining weights normalized.</p>
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-panel border border-line rounded-xl p-6">
          <h3 className="font-mono text-xs text-good uppercase tracking-widest mb-3">Matched skills</h3>
          <div className="flex flex-wrap gap-2">
            {result.matched_skills.length ? result.matched_skills.map((s) => (
              <span key={s} className="text-xs bg-good/10 text-good border border-good/30 rounded-full px-2.5 py-1">{s}</span>
            )) : <span className="text-mist text-sm">No overlapping skills found.</span>}
          </div>
        </div>
        <div className="bg-panel border border-line rounded-xl p-6">
          <h3 className="font-mono text-xs text-danger uppercase tracking-widest mb-3">Skills not detected</h3>
          <div className="flex flex-wrap gap-2">
            {result.missing_skills.length ? result.missing_skills.map((s) => (
              <span key={s} className="text-xs bg-danger/10 text-danger border border-danger/30 rounded-full px-2.5 py-1">{s}</span>
            )) : <span className="text-mist text-sm">No gaps detected in the identified skills.</span>}
          </div>
        </div>
      </div>

      <div className="bg-panel border border-line rounded-xl p-6">
        <h3 className="font-mono text-xs text-amber uppercase tracking-widest mb-3">Suggestions</h3>
        <ul className="space-y-2">
          {result.suggestions.map((s, i) => (
            <li key={i} className="text-sm text-fog flex gap-2">
              <span className="text-amber">→</span>{s}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function ScoreRow({ label, value }) {
  if (value == null) return <div className="flex items-center justify-between border-b border-line pb-2"><span className="text-mist">{label}</span><span className="text-mist">N/A</span></div>;
  const color = value >= 75 ? "text-good" : value >= 50 ? "text-amber" : "text-danger";
  return (
    <div className="flex items-center justify-between border-b border-line pb-2">
      <span className="text-mist">{label}</span>
      <span className={color}>{value}%</span>
    </div>
  );
}
