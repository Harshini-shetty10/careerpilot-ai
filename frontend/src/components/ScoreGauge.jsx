/**
 * ScoreGauge — the product's signature visual element.
 * Styled like an aircraft attitude/instrument gauge rather than a
 * generic circular progress ring: tick marks around the arc, a
 * needle-like indicator, and a mono-spaced digital readout in the
 * center, echoing the "CareerPilot" cockpit metaphor.
 */
export default function ScoreGauge({ score = 0, label = "ATS Score", size = 200 }) {
  const clamped = Math.max(0, Math.min(100, score));
  const radius = size / 2 - 14;
  const center = size / 2;
  const startAngle = -220; // degrees, gauge sweep
  const sweep = 260;
  const angle = startAngle + (clamped / 100) * sweep;

  const toRad = (deg) => (deg * Math.PI) / 180;
  const needleX = center + radius * 0.78 * Math.cos(toRad(angle));
  const needleY = center + radius * 0.78 * Math.sin(toRad(angle));

  const ticks = Array.from({ length: 27 }, (_, i) => {
    const tickAngle = startAngle + (i / 26) * sweep;
    const isMajor = i % 5 === 0;
    const r1 = radius - (isMajor ? 10 : 5);
    const r2 = radius;
    return {
      x1: center + r1 * Math.cos(toRad(tickAngle)),
      y1: center + r1 * Math.sin(toRad(tickAngle)),
      x2: center + r2 * Math.cos(toRad(tickAngle)),
      y2: center + r2 * Math.sin(toRad(tickAngle)),
      isMajor,
    };
  });

  const color = clamped >= 75 ? "#4ADE80" : clamped >= 50 ? "#FFB020" : "#F87171";

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        {/* Outer bezel */}
        <circle cx={center} cy={center} r={radius + 10} fill="#12161F" stroke="#262C3A" strokeWidth="1" />

        {/* Tick marks */}
        {ticks.map((t, i) => (
          <line
            key={i}
            x1={t.x1} y1={t.y1} x2={t.x2} y2={t.y2}
            stroke={t.isMajor ? "#8B94A8" : "#3A4152"}
            strokeWidth={t.isMajor ? 2 : 1}
          />
        ))}

        {/* Arc progress */}
        <circle
          cx={center} cy={center} r={radius - 20}
          fill="none"
          stroke="#1A1F2C"
          strokeWidth="8"
        />
        <circle
          cx={center} cy={center} r={radius - 20}
          fill="none"
          stroke={color}
          strokeWidth="8"
          strokeDasharray={`${(clamped / 100) * 2 * Math.PI * (radius - 20) * (260/360)} 999`}
          strokeDashoffset={0}
          transform={`rotate(${startAngle} ${center} ${center})`}
          strokeLinecap="round"
          style={{ transition: "stroke-dasharray 0.8s ease-out" }}
        />

        {/* Needle */}
        <line
          x1={center} y1={center} x2={needleX} y2={needleY}
          stroke={color} strokeWidth="2"
          style={{ transition: "all 0.8s ease-out" }}
        />
        <circle cx={center} cy={center} r="4" fill={color} />

        {/* Digital readout */}
        <text
          x={center} y={center + 8}
          textAnchor="middle"
          className="mono-num"
          fontSize={size * 0.16}
          fontWeight="700"
          fill="#EAECF3"
        >
          {Math.round(clamped)}
        </text>
      </svg>
      <span className="mt-1 text-xs uppercase tracking-widest text-mist font-mono">{label}</span>
    </div>
  );
}
