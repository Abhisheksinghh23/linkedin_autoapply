"""
cv_tailor.py — ATS-Friendly CV Tailoring Engine
"""

import json
import re
import os
import google.generativeai as genai
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from config import GEMINI_API_KEY, CANDIDATE_PROFILE, AI_MODEL, OUTPUT_DIR, CANDIDATE_NAME, CANDIDATE_EMAIL, CANDIDATE_PHONE, CANDIDATE_LOCATION

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(AI_MODEL)

BASE_SKILLS = {
    "Languages": ["Java", "Kotlin", "JavaScript (ES6+)", "Python", "C", "SQL"],
    "Frontend": ["React.js", "HTML5", "CSS3", "Tailwind CSS"],
    "Backend": ["Node.js", "Express.js", "Ktor (Kotlin Framework)", "REST APIs", "JWT Authentication"],
    "Databases": ["MongoDB", "MySQL"],
    "Tools & Cloud": ["Git", "GitHub", "Postman", "AWS (Basics)", "Power BI"]
}

BASE_PROJECTS = [
    {
        "name": "DEVCONNECT",
        "subtitle": "Full Stack Freelancing Website",
        "date": "2025-Present",
        "points": [
            "Engineered a high-performance backend using Kotlin (Ktor), ensuring low-latency response times for client-developer interactions.",
            "Implemented secure authentication and authorization protocols using JWT (JSON Web Tokens) to protect user data.",
            "Designed scalable RESTful APIs to handle complex queries and transaction requests.",
            "Integrated MongoDB for flexible schema design, handling dynamic user profiles and project listings efficiently."
        ]
    },
    {
        "name": "NEURAL THREADS",
        "subtitle": "Fashion E-Commerce Website",
        "date": "2025",
        "points": [
            "Developed a fully responsive frontend interface using React.js, ensuring cross-browser compatibility and mobile responsiveness.",
            "Integrated external REST APIs to fetch and display dynamic product catalogs and pricing in real-time.",
            "Deployed the application on Netlify, implementing CI/CD practices for continuous updates."
        ]
    },
    {
        "name": "LIBRARY MANAGEMENT SYSTEM",
        "subtitle": "Java MySQL",
        "date": "2024-2025",
        "points": [
            "Architected a desktop application to streamline library operations, reducing manual record-keeping time.",
            "Implemented comprehensive CRUD operations for managing book inventories and student records.",
            "Designed a role-based authentication system to distinguish between Admin and Student access privileges."
        ]
    }
]

BASE_CERTIFICATIONS = [
    "VC Commendation: Recognized by Christ University for exemplary conduct/performance (2024).",
    "NCC C Certificate: Obtained from SG NCC, demonstrating discipline and leadership (2021).",
    "Thal Sainik Camp: Represented Directorate at the national level (DG NCC).",
    "Certifications: 100 Days of Code (Python), Kotlin Development, DevOps Fundamentals, Power BI Data Analysis."
]


def tailor_with_ai(job: dict) -> dict:
    keywords = job.get('keywords', [])
    job_desc = job['description'][:2500]
    
    prompt = f"""
You are an expert ATS resume writer. Tailor a resume for the job below.

CANDIDATE:
{CANDIDATE_PROFILE}

JOB:
Title: {job['title']}
Company: {job['company']}
Description: {job_desc}
Top Keywords: {', '.join(keywords[:10])}

TASKS:
1. Write a 3-sentence ATS-optimized PROFILE SUMMARY highlighting the role, company context, and 5 most relevant keywords naturally.

2. Return REORDERED SKILLS list prioritizing what's most relevant. Include keywords from the job.
   Categories: Languages, Frontend, Backend, Databases, Tools & Cloud

3. Identify which of these projects best match the job:
   - DEVCONNECT (Full Stack, Kotlin backend, REST APIs, JWT, MongoDB)
   - NEURAL THREADS (React frontend, REST APIs, Netlify CI/CD)
   - LIBRARY MANAGEMENT (Java, MySQL, role-based auth)

4. Suggest PROJECT POINT REWORDING - rewrite 2-3 key project achievement points to match job keywords.
   Keep original achievements but use job-specific terminology.

Respond ONLY in this JSON format with no extra text:
{{
  "summary": "<3-sentence profile summary with 5 keywords>",
  "skills": {{"Languages": [...], "Frontend": [...], "Backend": [...], "Databases": [...], "Tools & Cloud": [...]}},
  "matching_projects": ["PROJECT_NAME1", "PROJECT_NAME2"],
  "project_points": {{"PROJECT_NAME": ["reworded point 1", "reworded point 2"]}}
}}
"""
    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        raw = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(raw)
        return result
    except Exception as e:
        print(f"  [WARN] AI tailoring failed: {e}")
        keywords_str = ", ".join(keywords[:5]) if keywords else "developer skills"
        return {
            "summary": f"Motivated Full Stack Developer with expertise in {keywords_str}. Experienced in building scalable applications. Passionate about delivering clean, efficient code.",
            "skills": BASE_SKILLS,
            "matching_projects": [],
            "project_points": {}
        }


def add_horizontal_line(paragraph):
    p = paragraph._p
    pPr = p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)


def set_font(run, size=10, bold=False, color=None):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_font(run, size=11, bold=True)
    add_horizontal_line(p)
    return p


def build_cv_docx(job: dict, tailored: dict, output_path: str):
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    name_para = doc.add_paragraph()
    name_run = name_para.add_run(CANDIDATE_NAME.upper())
    set_font(name_run, size=20, bold=True)

    role_para = doc.add_paragraph()
    role_run = role_para.add_run(job["title"].upper())
    set_font(role_run, size=11, color=(80, 80, 80))

    contact_para = doc.add_paragraph()
    contact_run = contact_para.add_run(f"{CANDIDATE_PHONE}  |  {CANDIDATE_EMAIL}  |  {CANDIDATE_LOCATION}")
    set_font(contact_run, size=9, color=(50, 50, 50))

    add_section_heading(doc, "PROFILE")
    summary_para = doc.add_paragraph()
    summary_run = summary_para.add_run(tailored["summary"])
    set_font(summary_run, size=10)

    add_section_heading(doc, "SKILLS")
    skills = tailored.get("skills", BASE_SKILLS)
    for category, items in skills.items():
        skill_para = doc.add_paragraph()
        skill_para.paragraph_format.space_after = Pt(1)
        label_run = skill_para.add_run(f"{category}: ")
        set_font(label_run, size=10, bold=True)
        value_run = skill_para.add_run(", ".join(items))
        set_font(value_run, size=10)

    add_section_heading(doc, "ACADEMIC PROJECTS")
    matching_projects = tailored.get("matching_projects", [])
    project_points = tailored.get("project_points", {})
    
    # Reorder projects with matching ones first
    ordered_projects = []
    for name in matching_projects:
        for proj in BASE_PROJECTS:
            if proj["name"] == name:
                ordered_projects.append(proj)
    # Add remaining projects
    for proj in BASE_PROJECTS:
        if proj["name"] not in matching_projects:
            ordered_projects.append(proj)
    
    for project in ordered_projects:
        proj_para = doc.add_paragraph()
        proj_para.paragraph_format.space_before = Pt(4)
        title_run = proj_para.add_run(project["name"])
        set_font(title_run, size=10, bold=True)
        proj_para.add_run("  |  " + project["date"])

        subtitle_para = doc.add_paragraph()
        sub_run = subtitle_para.add_run(project["subtitle"])
        set_font(sub_run, size=10, color=(80, 80, 80))
        sub_run.font.italic = True

        # Use tailored points if available, otherwise use original
        points_to_use = project_points.get(project["name"], project["points"])
        for point in points_to_use:
            bullet_para = doc.add_paragraph(style="List Bullet")
            bullet_para.paragraph_format.space_after = Pt(1)
            b_run = bullet_para.add_run(point)
            set_font(b_run, size=10)

    add_section_heading(doc, "EDUCATION")
    edu_data = [
        ("2022-2026", "AMC Engineering College", "BE - Information Science & Engineering", "GPA: 7.9/10"),
        ("2020-2022", "Christ Junior College", "PUC - PCMC", "Percentage: 83.33%"),
    ]
    for dates, institution, degree, score in edu_data:
        edu_para = doc.add_paragraph()
        edu_para.paragraph_format.space_before = Pt(3)
        inst_run = edu_para.add_run(institution)
        set_font(inst_run, size=10, bold=True)
        d_run = edu_para.add_run(f"  |  {degree}  |  {dates}  |  {score}")
        set_font(d_run, size=10)

    add_section_heading(doc, "CERTIFICATIONS & ACHIEVEMENTS")
    for cert in BASE_CERTIFICATIONS:
        cert_para = doc.add_paragraph(style="List Bullet")
        c_run = cert_para.add_run(cert)
        set_font(c_run, size=10)

    add_section_heading(doc, "LANGUAGES")
    lang_para = doc.add_paragraph()
    lang_run = lang_para.add_run("English (Fluent)  |  Hindi (Fluent)  |  Kannada (Fluent)  |  Spanish (Beginner)")
    set_font(lang_run, size=10)

    doc.save(output_path)
    print(f"  [OK] CV saved: {output_path}")


def create_tailored_cv(job: dict) -> str:
    print(f"\n[CV] Tailoring CV for: {job['title']} @ {job['company']}")
    tailored = tailor_with_ai(job)
    safe_company = re.sub(r"[^\w]", "_", job["company"])[:30]
    safe_title = re.sub(r"[^\w]", "_", job["title"])[:20]
    filename = f"CV_{CANDIDATE_NAME.replace(' ', '_')}_{safe_title}_{safe_company}.docx"
    output_path = os.path.join(OUTPUT_DIR, filename)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    build_cv_docx(job, tailored, output_path)
    return output_path
