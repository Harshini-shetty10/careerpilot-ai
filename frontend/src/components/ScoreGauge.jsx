/** Ring-based score readout with a visible number and accessible label. */
export default function ScoreGauge({ score = 0, label = "ATS Score", size = 200 }) {
  const exists = score !== null && score !== undefined;
  const value = exists ? Math.max(0, Math.min(100,Number(score))) : 0;
  return <div className="cp-gauge-wrap" aria-label={exists ? `${label}: ${value}%` : `${label}: not available`}>
    <div className="cp-gauge" style={{width:size,height:size,"--gauge-progress":value+"%","--gauge-accent":value>=75?"#c8fa84":value>=50?"#a89afa":"#ff9ba4"}}>
      <div className="cp-gauge-inner">
        <span className="cp-gauge-value">{exists?Math.round(value):"—"}{exists&&<span>%</span>}</span>
        <small>{label}</small>
      </div>
    </div>
  </div>
}
