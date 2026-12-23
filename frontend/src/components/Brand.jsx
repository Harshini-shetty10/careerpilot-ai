import { Link } from "react-router-dom";
export default function Brand({ to="/" }) {
  return <Link to={to} className="cp-brand" aria-label="CareerPilot AI home"><span className="cp-mark" aria-hidden="true"><i/><i/><i/></span><span>CareerPilot<span className="cp-brand-ai">.ai</span></span></Link>
}
