import { Link } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import { useRef } from "react";
import Brand from "../components/Brand";
import ScoreGauge from "../components/ScoreGauge";

const features = [
  {mark:"↗",title:"Find your fit",desc:"See the jobs your skills align with, even before you have a job description.",theme:"violet"},
  {mark:"◎",title:"Understand your ATS score",desc:"Compare your resume with the role using an explainable skill and keyword breakdown.",theme:"lime"},
  {mark:"✦",title:"Tailor your resume",desc:"Highlight existing experience, review missing keywords, and export your edited resume as a Word document.",theme:"violet"},
  {mark:"◈",title:"Practice the interview",desc:"Get role-focused practice questions, answers and follow-ups based on your skill gaps.",theme:"lime"},
];

function HeroScene(){
  const scene=useRef(null);
  const reduced=useReducedMotion();
  function tilt(e){
    if(reduced||!scene.current||e.pointerType==="touch")return;
    const rect=e.currentTarget.getBoundingClientRect(),x=(e.clientX-rect.left)/rect.width-.5,y=(e.clientY-rect.top)/rect.height-.5;
    scene.current.style.setProperty("--rx",`${-y*10}deg`);scene.current.style.setProperty("--ry",`${x*12}deg`);
  }
  function reset(){scene.current?.style.setProperty("--rx","0deg");scene.current?.style.setProperty("--ry","0deg")}
  return <div className="cp-scene" onPointerMove={tilt} onPointerLeave={reset}>
    <div className="cp-scene-content" ref={scene}>
      <div className="cp-orbit cp-orbit-one"/><div className="cp-orbit cp-orbit-two"/><div className="cp-orbit cp-orbit-three"/>
      <div className="cp-sphere" aria-hidden="true"><div className="cp-sphere-shine"/></div>
      <div className="cp-scene-satellite cp-satellite-one" aria-hidden="true">✦</div>
      <div className="cp-scene-satellite cp-satellite-two" aria-hidden="true"><span className="cp-arrow-icon"/></div>
      <div className="cp-scene-report">
        <div className="cp-report-head"><div><small>Sample analysis</small><h3>Software Engineer</h3></div><span className="cp-preview-dot"/></div>
        <div className="cp-report-body">
          <ScoreGauge score={82} label="Match score" size={152}/>
          <div className="cp-report-metrics"><small>SKILL MATCH</small><b>88%</b><div><i style={{width:"88%"}}/></div><small>KEYWORD MATCH</small><b>74%</b><div><i style={{width:"74%"}}/></div></div>
        </div>
        <div className="cp-report-footer"><span>Python</span><span>React</span><span>REST APIs</span></div>
      </div>
      <div className="cp-floating-card cp-fc-left"><div className="cp-fc-icon"><span className="cp-arrow-icon" aria-hidden="true"/></div><div><small>Example role fit</small><strong>Full-stack developer</strong></div></div>
      <div className="cp-floating-card cp-fc-right"><div className="cp-fc-icon cp-fc-violet">✦</div><div><small>Resume studio</small><strong>Tailored draft</strong></div></div>
    </div>
  </div>
}

export default function Landing(){
  const reduced=useReducedMotion();
  return <div className="cp-landing">
    <header className="cp-landing-nav">
      <div className="cp-container cp-nav-inner"><Brand/><nav className="cp-nav-links"><a href="#how-it-works">How it works</a><a href="#features">Features</a></nav><div className="cp-nav-actions"><Link to="/login" className="cp-signin">Sign in</Link><Link className="cp-primary cp-nav-cta" to="/register">Get started <span className="cp-arrow-icon" aria-hidden="true"/></Link></div></div>
    </header>
    <main>
      <section className="cp-container cp-hero">
        <motion.div initial={reduced?false:{opacity:0,y:18}} animate={{opacity:1,y:0}} transition={{duration:.55}} className="cp-hero-copy">
          <h1>Your skills.<br/>Your story.<br/><span>Next-level career.</span></h1>
          <p>Turn your resume into a clear plan for your next job. Find your best-fit roles, tailor your resume to any job description, and show up ready.</p>
          <div className="cp-hero-actions"><Link to="/register" className="cp-primary">Analyze my resume <span className="cp-arrow-icon" aria-hidden="true"/></Link><a className="cp-secondary" href="#how-it-works">See how it works</a></div>
          <div className="cp-hero-format">PDF &amp; DOCX supported <span>·</span> Free to explore</div>
        </motion.div>
        <HeroScene/>
      </section>
      <section className="cp-container cp-workflow" id="how-it-works">
        <div className="cp-section-heading"><h2>From resume to ready.</h2><p>Three simple steps to a more focused application.</p></div>
        <div className="cp-steps">
          {[["Upload your resume","Get a profile of your skills and potential career paths.","↑"],["Add a target job","Paste the job description or upload the document.","↗"],["Customize & apply","Review the match, refine your resume, and prepare for interviews.","✦"]].map(([title,desc,icon])=><article key={title} className="cp-step"><span className="cp-step-icon" aria-hidden="true">{icon==="↗"?<span className="cp-arrow-icon"/>:icon}</span><div><h3>{title}</h3><p>{desc}</p></div></article>)}
        </div>
      </section>
      <section className="cp-container cp-feature-section" id="features">
        <div className="cp-section-heading"><h2>Everything in your corner.</h2><p>Built for students and early-career professionals.</p></div>
        <div className="cp-feature-grid">{features.map(f=><article className={`cp-feature cp-feature-${f.theme}`} key={f.title}><span className="cp-feature-icon" aria-hidden="true">{f.mark==="↗"?<span className="cp-arrow-icon"/>:f.mark}</span><h3>{f.title}</h3><p>{f.desc}</p></article>)}</div>
      </section>
      <section className="cp-container cp-bottom"><div><h2>Make your next move.</h2><p>Start with the resume you already have.</p></div><Link to="/register" className="cp-primary">Start my analysis <span className="cp-arrow-icon" aria-hidden="true"/></Link></section>
    </main>
    <footer className="cp-container cp-footer"><Brand/><span>Resume intelligence &amp; interview preparation</span></footer>
  </div>
}
