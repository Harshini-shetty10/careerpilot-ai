"""Explainable resume profiling, JD-specific guidance and evidence-based tailoring."""
from collections import Counter
from io import BytesIO
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from app.services.skills_taxonomy import extract_skills_from_text

# Each group represents interchangeable skills in a curated entry-level role profile.
ROLE_PROFILES = {
    "Frontend Developer": [("react","angular","vue"), ("javascript","typescript"), ("html",), ("css","tailwind css"), ("rest api",), ("git",)],
    "Backend Developer": [("python","java","javascript"), ("fastapi","django","flask","express.js","spring boot","node.js"), ("rest api","graphql"), ("mongodb","sql","mysql","postgresql"), ("git",), ("docker",)],
    "Full-stack Developer": [("react","angular","vue"), ("javascript","typescript"), ("node.js","express.js","fastapi","django","spring boot"), ("mongodb","mysql","postgresql","sql"), ("rest api",), ("git",)],
    "AI / ML Intern": [("python",), ("machine learning",), ("pandas","numpy"), ("scikit-learn","tensorflow","pytorch"), ("statistics","feature engineering"), ("nlp","computer vision","deep learning")],
    "Data Analyst": [("sql","mysql","postgresql"), ("excel","power bi","tableau"), ("python","r"), ("pandas","numpy"), ("data analysis","statistics"), ("data visualization",)],
    "Generative AI Intern": [("python",), ("generative ai","llm"), ("nlp","transformers"), ("hugging face","pytorch","tensorflow"), ("rest api","fastapi"), ("git",)],
    "Software Engineer": [("python","java","c++","javascript","c"), ("data structures","algorithms"), ("oop",), ("sql","mongodb","mysql"), ("git",), ("problem solving",)],
    "Cloud / DevOps Intern": [("aws","azure","gcp"), ("linux",), ("docker",), ("kubernetes",), ("ci/cd","jenkins"), ("git",)],
    "QA / Test Engineer": [("software testing","manual testing"), ("selenium","playwright","cypress"), ("python","java","javascript"), ("rest api","postman"), ("sql",), ("git",)],
}
HEADINGS = {
    "summary":"SUMMARY","professional summary":"SUMMARY","profile":"SUMMARY","career objective":"SUMMARY","objective":"SUMMARY",
    "skills":"SKILLS","technical skills":"SKILLS","core skills":"SKILLS","technical competencies":"SKILLS",
    "experience":"EXPERIENCE","work experience":"EXPERIENCE","professional experience":"EXPERIENCE","employment":"EXPERIENCE","internships":"INTERNSHIPS","internship":"INTERNSHIPS",
    "projects":"PROJECTS","academic projects":"PROJECTS","personal projects":"PROJECTS","project experience":"PROJECTS",
    "education":"EDUCATION","academic background":"EDUCATION","qualifications":"EDUCATION",
    "certifications":"CERTIFICATIONS","certificates":"CERTIFICATIONS","achievements":"ACHIEVEMENTS","awards":"ACHIEVEMENTS",
    "languages":"LANGUAGES","interests":"INTERESTS","activities":"ACTIVITIES","extracurricular activities":"ACTIVITIES","leadership / extracurricular":"ACTIVITIES",
    "publications":"PUBLICATIONS","volunteering":"VOLUNTEERING",
}
STANDARD_HEADINGS = set(HEADINGS.values())
STOP = set(ENGLISH_STOP_WORDS) | {"job","role","candidate","company","looking","required","preferred","requirements","responsibilities","skills","experience","years","year","work","working","team","strong","ability","knowledge","good","excellent","including","join","apply","applicant","opportunity","based","using","develop","development"}

def split_sections(raw):
    groups = [("HEADER", [])]
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        heading = HEADINGS.get(line.lower().rstrip(":").strip())
        if heading:
            groups.append((heading, []))
        else:
            groups[-1][1].append(line)
    return groups

def resume_profile(raw):
    skills = extract_skills_from_text(raw)
    skillset = set(skills)
    roles = []
    for role, groups in ROLE_PROFILES.items():
        covered = [g for g in groups if skillset.intersection(g)]
        matches = sorted(set().union(*(skillset.intersection(g) for g in covered))) if covered else []
        if not matches:
            continue
        roles.append({"role":role,"coverage":round(len(covered)/len(groups)*100),
                      "matched_skills":matches,"skills_to_develop":[" / ".join(g) for g in groups if g not in covered]})
    roles.sort(key=lambda x:(-x["coverage"],-len(x["matched_skills"]),x["role"]))
    sections = sorted({heading.title() for heading, lines in split_sections(raw) if heading != "HEADER" and lines})
    top = roles[:4]
    summary = (f"Detected {len(skills)} skill mentions. The strongest match among the supported role profiles is {top[0]['role']} ({top[0]['coverage']}% skill-group coverage)." if top else
               "No strong match to the supported technology role profiles was found. Review the extracted text and add genuine skills or project evidence.")
    return {"summary":summary,"skills":skills,"sections":sections,"roles":top,"word_count":len(raw.split())}

def keywords(raw, jd, jd_skills):
    # Keep JD phrases exact and transparent; these are review terms, not verified mandatory requirements.
    text = jd.lower()
    words = re.findall(r"[a-z][a-z0-9-]{2,}", text)
    counts = Counter(w for w in words if w not in STOP)
    terms = list(jd_skills)
    for word, _ in counts.most_common(30):
        if not any(word == part for term in terms for part in re.findall(r"[a-z][a-z0-9-]{2,}",term)):
            terms.append(word)
        if len(terms) >= max(15,len(jd_skills)):
            break
    canonical = set(extract_skills_from_text(raw))
    rows=[]
    for term in terms:
        found = term in canonical or bool(re.search(r"(?<![\w+#])"+re.escape(term)+r"(?![\w+#])",raw.lower()))
        rows.append({"term":term,"found":found,"is_skill":term in jd_skills})
    return rows

def source_evidence(raw, skill):
    for line in raw.splitlines():
        if skill in extract_skills_from_text(line):
            return line.strip()[:240]
    return ""

def tailored_draft(raw, matched):
    # Reorganize complete source sections rather than inventing achievements, dates, or qualifications.
    groups = split_sections(raw)
    header = groups[0][1]
    body = groups[1:]
    out = list(header)
    if matched:
        out.extend(["", "SUMMARY", "Relevant skills: " + ", ".join(matched) + "."])
        summaries = [lines for h,lines in body if h == "SUMMARY"]
        for lines in summaries:
            out.extend(lines)
        body = [(h,lines) for h,lines in body if h != "SUMMARY"]
    # Highlight relevant sections while preserving the sequence of all original lines within each section.
    def section_order(item):
        index, (heading, lines) = item
        relevant = len(set(matched) & set(extract_skills_from_text(" ".join(lines))))
        if heading == "SKILLS":
            return (0, 0, index)
        if heading in {"EXPERIENCE", "INTERNSHIPS", "PROJECTS", "EDUCATION"}:
            return (1, -relevant, index)
        return (2, 0, index)
    body = sorted(enumerate(body), key=section_order)
    for _,(heading,lines) in body:
        out.extend(["",heading,*lines])
    return "\n".join(out).strip()

def customize_resume(raw, jd, title, result):
    profile = resume_profile(raw)
    jd_skills = extract_skills_from_text(jd)
    review_terms = keywords(raw, jd, jd_skills)
    matched = result["matched_skills"]
    missing = result["priority_skills"]
    actions = [{"kind":"Highlight existing skill", "term":s,
                "advice":f"Bring your existing {s} evidence into the skills, project or experience section most relevant to this job.",
                "evidence":source_evidence(raw,s)} for s in matched[:10]]
    actions += [{"kind":"Verify or learn", "term":s,
                 "advice":f"{s} appears in the JD but was not detected in your resume. Add it only if you actually have this skill; otherwise practise it through a real project.",
                 "evidence":""} for s in missing[:10]]
    for row in review_terms:
        if not row["found"] and not row["is_skill"] and len(actions)<24:
            actions.append({"kind":"Review JD wording","term":row["term"],"advice":"Check whether this JD term describes work you have genuinely done. If so, use the employer's wording naturally.","evidence":""})
    draft = tailored_draft(raw, matched)
    return {"target_title":title or "Target job", "profile":profile,"keywords":review_terms,"actions":actions,"draft":draft}

def export_resume_docx(text):
    document=Document()
    section=document.sections[0]
    section.top_margin=Inches(.65); section.bottom_margin=Inches(.65)
    section.left_margin=Inches(.75); section.right_margin=Inches(.75)
    style=document.styles["Normal"]
    style.font.name="Calibri"; style.font.size=Pt(11)
    style.paragraph_format.space_after=Pt(3)
    first=True
    for line in text.splitlines():
        line=line.strip()
        if not line:
            continue
        if line in STANDARD_HEADINGS:
            p=document.add_paragraph()
            run=p.add_run(line); run.bold=True; run.font.size=Pt(12); run.font.color.rgb=RGBColor(25,42,64)
            p.paragraph_format.space_before=Pt(9)
            first=False
        elif first:
            p=document.add_paragraph()
            run=p.add_run(line); run.bold=True; run.font.size=Pt(18)
            first=False
        else:
            document.add_paragraph(line)
    buffer=BytesIO(); document.save(buffer); buffer.seek(0)
    return buffer
