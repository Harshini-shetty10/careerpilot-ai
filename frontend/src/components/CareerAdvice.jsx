import { useEffect, useState } from "react";
import api from "../services/api";

const panel = "bg-panel border border-line rounded-xl p-6";
const button = "bg-amber text-hull font-medium px-4 py-2.5 rounded-md hover:bg-amber/90 disabled:opacity-50";
const secondary = "border border-line px-4 py-2.5 rounded-md hover:border-amber/60 disabled:opacity-50";
function Chips({ items, tone = "neutral" }) {
  return <div className="flex flex-wrap gap-2">{items.map(s => <span key={s} className={`text-xs rounded-full px-2.5 py-1 border ${tone === "good" ? "text-good bg-good/10 border-good/30" : tone === "warn" ? "text-warn bg-warn/10 border-warn/30" : "text-mist bg-hull border-line"}`}>{s}</span>)}</div>;
}

export function ResumeProfile({ profile }) {
  if (!profile) return null;
  return <div className="space-y-5">
    <section className={panel}>
      <h2 className="font-display text-lg font-semibold">Your resume profile</h2>
      <p className="text-sm text-mist mt-2 mb-4">{profile.summary}</p>
      <div className="flex gap-4 flex-wrap mb-4 text-sm"><span><b className="text-amber">{profile.skills.length}</b> skills detected</span><span><b className="text-amber">{profile.word_count}</b> words</span><span><b className="text-amber">{profile.sections.length}</b> recognized sections</span></div>
      <Chips items={profile.skills}/>
      {profile.sections.length > 0 && <p className="mt-4 text-xs text-mist">Recognized sections: {profile.sections.join(", ")}</p>}
    </section>
    <section id="career-roles" className={panel+" scroll-mt-32"}>
      <h2 className="font-display text-lg font-semibold">Recommended job roles</h2>
      <p className="text-sm text-mist mt-2 mb-4">Ranked by skills mentioned in your resume against curated entry-level role profiles. These are career suggestions, not current job vacancies or hiring predictions.</p>
      <div className="grid sm:grid-cols-2 gap-3">
        {profile.roles.map(role => <article key={role.role} className="bg-hull border border-line rounded-lg p-4 space-y-3">
          <div className="flex justify-between gap-3 items-start"><h3 className="font-semibold">{role.role}</h3><span className="font-mono text-amber font-semibold">{role.coverage}%</span></div>
          <div className="h-1.5 bg-line rounded-full overflow-hidden"><div className="bg-amber h-full rounded-full" style={{width:role.coverage+"%"}}/></div>
          <p className="text-xs text-mist">Skill-group coverage</p>
          <div><p className="text-xs text-good mb-2">Detected skills</p><Chips items={role.matched_skills} tone="good"/></div>
          <div><p className="text-xs text-mist mb-2">Skills to develop or verify</p>{role.skills_to_develop.length ? <Chips items={role.skills_to_develop} tone="warn"/> : <p className="text-xs text-good">All profile skill groups matched.</p>}</div>
        </article>)}
        {!profile.roles.length && <p className="sm:col-span-2 text-sm text-mist">No supported role match yet. Check that your resume contains readable, specific skills.</p>}
      </div>
    </section>
  </div>;
}

export default function CareerAdvice({ analysisId }) {
  const [data,setData]=useState(null), [draft,setDraft]=useState(""), [error,setError]=useState(""), [busy,setBusy]=useState(""), [checked,setChecked]=useState(null), [retry,setRetry]=useState(0);
  useEffect(()=>{
    let active=true; setData(null); setChecked(null); setBusy("loading"); setError("");
    api.get(`/analysis/${analysisId}/customize`).then(r=>{if(active){setData(r.data);setDraft(r.data.draft)}}).catch(()=>{if(active)setError("Could not load tailored resume guidance.")}).finally(()=>{if(active)setBusy("")});
    return ()=>{active=false};
  },[analysisId,retry]);
  async function recheck(){
    setBusy("recheck");setError("");
    try{const r=await api.post(`/analysis/${analysisId}/recheck`,{text:draft});setChecked(r.data)}catch{setError("Could not recheck the draft. Try again.")}finally{setBusy("")}
  }
  async function download(){
    setBusy("export");setError("");
    try{const r=await api.post(`/analysis/${analysisId}/export`,{text:draft},{responseType:"blob"});
      const url=URL.createObjectURL(r.data);const a=document.createElement("a");a.href=url;a.download="CareerPilot-Tailored-Resume.docx";document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    }catch{setError("Could not download your Word resume. Try again.")}finally{setBusy("")}
  }
  if(!data)return <section className={panel}>{busy==="loading" ? <p className="text-mist text-sm">Preparing your personalized resume suggestions…</p> : <><p className="text-danger text-sm">{error}</p><button className={secondary} onClick={()=>setRetry(x=>x+1)}>Retry</button></>}</section>;
  const found=data.keywords.filter(k=>k.found), absent=data.keywords.filter(k=>!k.found);
  return <div className="space-y-6">
    <section id="keyword-review" className={panel+" scroll-mt-32"}>
      <h2 className="font-display text-lg font-semibold">JD keyword review</h2>
      <p className="mt-2 text-sm text-mist">Target: {data.target_title}. These skill names and selected job-description terms are a review checklist, not a list of mandatory requirements.</p>
      <div className="grid sm:grid-cols-2 gap-5 mt-5">
        <div><h3 className="text-sm text-good mb-3">Present in resume · {found.length}</h3><Chips items={found.map(k=>k.term)} tone="good"/>{!found.length&&<p className="text-sm text-mist">No terms found.</p>}</div>
        <div><h3 className="text-sm text-warn mb-3">Not detected · {absent.length}</h3><Chips items={absent.map(k=>k.term)} tone="warn"/>{!absent.length&&<p className="text-sm text-mist">No gaps in the selected terms.</p>}</div>
      </div>
    </section>
    <section className={panel}>
      <h2 className="font-display text-lg font-semibold">What to change for this job</h2>
      <p className="text-sm text-mist mt-2 mb-5">Use these specific recommendations to highlight genuine experience. Missing keywords are not automatically added.</p>
      <div className="grid md:grid-cols-2 gap-3">
        {data.actions.map((action,i)=><article key={i} className="border border-line rounded-lg bg-hull p-4">
          <div className="flex flex-wrap justify-between gap-2"><h3 className="font-semibold">{action.term}</h3><span className={`text-xs ${action.evidence?"text-good":"text-warn"}`}>{action.kind}</span></div>
          <p className="text-sm text-mist mt-2">{action.advice}</p>
          {action.evidence&&<p className="text-xs mt-3 border-l-2 border-good/50 pl-3 text-fog break-words">Resume evidence: “{action.evidence}”</p>}
        </article>)}
        {!data.actions.length&&<p className="text-sm text-mist">No specific changes were identified. Review the job requirements manually.</p>}
      </div>
    </section>
    <section id="resume-studio" className={panel+" scroll-mt-32"}>
      <h2 className="font-display text-lg font-semibold">Your tailored resume draft</h2>
      <p className="mt-2 text-sm text-mist">CareerPilot reorganized your source content and highlighted matching skills without inventing qualifications. Review and edit the draft before downloading; the original uploaded file is unchanged.</p>
      <div className="flex flex-wrap gap-2 mt-4">
        <button className={secondary} onClick={()=>{setDraft(data.draft);setChecked(null)}}>Reset draft</button>
        <button disabled={!draft.trim()||!!busy} className={secondary} onClick={recheck}>{busy==="recheck"?"Rechecking…":"Recheck ATS score"}</button>
        <button disabled={!draft.trim()||!!busy} className={button} onClick={download}>{busy==="export"?"Preparing file…":"Download Word resume"}</button>
      </div>
      <textarea aria-label="Edit tailored resume" value={draft} onChange={e=>{setDraft(e.target.value);setChecked(null)}} rows={20} maxLength={110000} className="mt-4 p-4 w-full bg-white text-slate-900 rounded-md text-sm leading-relaxed resize-y font-mono"/>
      {checked&&<div className="bg-hull border border-line p-4 rounded-lg mt-4">
        <div className="flex flex-wrap items-center gap-3 font-mono"><span>Original <b>{checked.original_score}%</b></span><span className="text-mist">→</span><span className="text-amber">Edited draft <b>{checked.draft_score}%</b></span></div>
        <p className="text-xs text-mist mt-2">Same scoring algorithm and JD. A higher score does not guarantee an interview; never add unsupported skills to increase it.</p>
      </div>}
      {error&&<p role="alert" className="text-danger text-sm mt-3">{error}</p>}
    </section>
    <ResumeProfile profile={data.profile}/>
  </div>;
}
