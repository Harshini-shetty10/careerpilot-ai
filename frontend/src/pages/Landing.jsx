import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import ScoreGauge from "../components/ScoreGauge";

const FEATURES = [
  {
    title: "ATS Matching Engine",
    desc: "Keyword overlap, skill matching, and optional semantic similarity combined into one explainable score — not a black box percentage.",
  },
  {
    title: "Skill Gap Radar",
    desc: "See exactly which skills the job description wants that your resume doesn't show — ranked by priority.",
  },
  {
    title: "Tailored Resume Studio",
    desc: "See job-specific keyword suggestions, edit a tailored resume draft, recheck its score, and download it as a Word file.",
  },
  {
    title: "Career Role Recommendations",
    desc: "Discover which entry-level roles align with the skills already mentioned in your resume.",
  },
  {
    title: "Interview Question Generator",
    desc: "Technical, HR, and company-specific questions generated from your actual skill gaps, with model answers.",
  },
  {
    title: "Placement Dashboard",
    desc: "Track every analysis over time and watch your readiness score climb before the interviews start.",
  },
];

const STEPS = [
  { step: "01", title: "Upload your resume", desc: "PDF or DOCX — parsed in seconds." },
  { step: "02", title: "Paste the job description", desc: "Compare it against a target job." },
  { step: "03", title: "Get your instrument readout", desc: "Full score breakdown, gaps, and fixes." },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-hull">
      {/* Nav */}
      <header className="border-b border-line">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-amber shadow-[0_0_8px_2px_rgba(255,176,32,0.6)]" />
            <span className="font-display font-semibold tracking-tight">CareerPilot AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="text-sm text-mist hover:text-fog transition-colors px-3 py-2">
              Sign in
            </Link>
            <Link
              to="/register"
              className="text-sm bg-amber text-hull font-medium px-4 py-2 rounded-md hover:bg-amber/90 transition-colors"
            >
              Get started
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 pt-20 pb-16 grid md:grid-cols-2 gap-12 items-center">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="inline-flex items-center gap-2 text-xs font-mono text-cyan border border-cyan/30 bg-cyan/5 rounded-full px-3 py-1 mb-6">
            <span className="w-1.5 h-1.5 rounded-full bg-cyan" />
            BUILT FOR PLACEMENT SEASON
          </div>
          <h1 className="font-display text-4xl md:text-5xl font-semibold leading-tight text-fog">
            Understand your resume's fit
            <span className="text-amber"> for your next role.</span>
          </h1>
          <p className="mt-5 text-mist text-lg leading-relaxed max-w-md">
            CareerPilot AI compares your resume with a job description and suggests
            what to fix, what's missing, and what to expect in the interview.
          </p>
          <div className="mt-8 flex items-center gap-4">
            <Link
              to="/register"
              className="bg-amber text-hull font-medium px-6 py-3 rounded-md hover:bg-amber/90 transition-colors"
            >
              Analyze my resume →
            </Link>
            <span className="text-xs text-mist font-mono">No credit card. 2 minute setup.</span>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.7, delay: 0.15 }}
          className="flex justify-center"
        >
          <div className="bg-panel border border-line rounded-2xl p-5 sm:p-8 shadow-2xl">
            <p className="text-xs text-mist mb-4">Illustrative sample report</p><div className="flex flex-col sm:flex-row gap-8">
              <ScoreGauge score={82} label="ATS Score" size={180} />
              <div className="flex flex-col justify-center gap-4 font-mono text-sm">
                <div>
                  <div className="text-mist text-xs">SKILL MATCH</div>
                  <div className="text-good text-lg">88%</div>
                </div>
                <div>
                  <div className="text-mist text-xs">SEMANTIC FIT</div>
                  <div className="text-amber text-lg">76%</div>
                </div>
                <div>
                  <div className="text-mist text-xs">MISSING SKILLS</div>
                  <div className="text-danger text-lg">3</div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </section>

      {/* Steps */}
      <section className="max-w-6xl mx-auto px-6 py-16 border-t border-line">
        <h2 className="font-display text-2xl font-semibold text-center mb-12">How it works</h2>
        <div className="grid md:grid-cols-3 gap-8">
          {STEPS.map((s) => (
            <div key={s.step} className="relative">
              <span className="font-mono text-4xl text-line font-bold">{s.step}</span>
              <h3 className="font-display font-semibold text-fog mt-2">{s.title}</h3>
              <p className="text-mist text-sm mt-1">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 py-16 border-t border-line">
        <h2 className="font-display text-2xl font-semibold text-center mb-12">
          Tools for your placement preparation
        </h2>
        <div className="grid md:grid-cols-2 gap-6">
          {FEATURES.map((f) => (
            <div key={f.title} className="bg-panel border border-line rounded-xl p-6 hover:border-amber/30 transition-colors">
              <h3 className="font-display font-semibold text-fog mb-2">{f.title}</h3>
              <p className="text-mist text-sm leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-6xl mx-auto px-6 py-20 border-t border-line text-center">
        <h2 className="font-display text-3xl font-semibold mb-4">Ready for placement season?</h2>
        <p className="text-mist mb-8">Upload your resume and get your first score in under 2 minutes.</p>
        <Link
          to="/register"
          className="bg-amber text-hull font-medium px-8 py-3 rounded-md hover:bg-amber/90 transition-colors inline-block"
        >
          Get started free
        </Link>
      </section>

      <footer className="border-t border-line py-8 text-center text-xs text-mist font-mono">
        CareerPilot AI — built for students.
      </footer>
    </div>
  );
}
