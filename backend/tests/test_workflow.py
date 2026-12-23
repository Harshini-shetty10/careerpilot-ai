"""Integration smoke test using an isolated in-memory MongoDB-compatible test double."""
from io import BytesIO
from unittest import TestCase, main
from unittest.mock import patch
from docx import Document
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient

mock = AsyncMongoMockClient()
with patch("motor.motor_asyncio.AsyncIOMotorClient", return_value=mock):
    from app.main import app

class Workflow(TestCase):
    def test_full_flow(self):
        with TestClient(app) as c:
            user = {"name":"Test Student","email":"student@example.com","password":"ExamplePassword123"}
            r=c.post("/api/v1/auth/register",json=user); self.assertEqual(r.status_code,201,r.text)
            self.assertEqual(c.post("/api/v1/auth/register",json=user).status_code,409)
            r=c.post("/api/v1/auth/login",json=user); self.assertEqual(r.status_code,200,r.text)
            headers={"Authorization":"Bearer "+r.json()["access_token"]}
            self.assertEqual(c.get("/api/v1/auth/me",headers=headers).status_code,200)
            self.assertEqual(c.get("/api/v1/dashboard/summary").status_code,401)
            d=Document(); d.add_paragraph("Test Student\nEducation\nB.Tech AI ML\nProjects\nBuilt Python and React REST API applications using MongoDB and Git.")
            buf=BytesIO(); d.save(buf)
            r=c.post("/api/v1/resumes/upload",headers=headers,files={"file":("resume.docx",buf.getvalue(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")}); self.assertEqual(r.status_code,201,r.text)
            resume=r.json()["id"]; self.assertIn("python",r.json()["parsed_data"]["skills"])
            r=c.post("/api/v1/job-descriptions/text",headers=headers,data={"title":"Developer","raw_text":"B.Tech developer with Python, React, MongoDB, Docker and AWS skills."}); self.assertEqual(r.status_code,201,r.text)
            jd=r.json()["id"]
            r=c.post("/api/v1/analysis/run",headers=headers,json={"resume_id":resume,"job_description_id":jd}); self.assertEqual(r.status_code,201,r.text)
            a=r.json(); self.assertIn("docker",a["missing_skills"]); self.assertIn("python",a["matched_skills"]); self.assertTrue(0<=a["overall_score"]<=100)
            self.assertEqual(c.get("/api/v1/analysis/history",headers=headers).status_code,200)
            r=c.post("/api/v1/interview/generate",headers=headers,json={"analysis_id":a["id"],"target_company":"Example"}); self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(len(r.json()["questions"]),8); self.assertEqual(r.json()["source"],"practice_templates")
            r=c.get("/api/v1/dashboard/summary",headers=headers); self.assertEqual(r.json()["analysis_count"],1); self.assertEqual(r.json()["interview_session_count"],1)
            self.assertEqual(c.get("/api/v1/analysis/bad",headers=headers).status_code,400)
            r=c.post("/api/v1/auth/register",json={**user,"email":"other@example.com"}); other={"Authorization":"Bearer "+r.json()["access_token"]}
            self.assertEqual(c.get("/api/v1/analysis/"+a["id"],headers=other).status_code,404)
            self.assertEqual(c.post("/api/v1/resumes/upload",headers=headers,files={"file":("broken.pdf",b"not a pdf","application/pdf")}).status_code,400)
            print("Passed: signup, login, JWT, DOCX upload, JD, ATS, interview, dashboard, validation and account isolation.")

if __name__=="__main__": main()
