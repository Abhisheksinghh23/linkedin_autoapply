"""
cover_letter.py — AI Cover Letter Generator
"""

import re
import os
import google.generativeai as genai
from docx import Document
from docx.shared import Pt, Cm
from config import GEMINI_API_KEY, CANDIDATE_PROFILE, AI_MODEL, OUTPUT_DIR, CANDIDATE_NAME, CANDIDATE_EMAIL, CANDIDATE_PHONE, CANDIDATE_LOCATION

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(AI_MODEL)


def generate_cover_letter_text(job: dict) -> str:
    prompt = f"""
Write a professional, concise cover letter for the following job application.

CANDIDATE PROFILE:
{CANDIDATE_PROFILE}

JOB:
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}
Description: {job['description'][:2000]}
Keywords to include naturally: {', '.join(job.get('keywords', [])[:8])}

REQUIREMENTS:
- 3 short paragraphs, max 200 words total
- Opening: Excitement about THIS role at THIS company
- Middle: 2-3 most relevant skills/projects matching the job
- Closing: Call to action
- Use real name: {CANDIDATE_NAME}
- Do NOT include date or address blocks
- Write ONLY the letter body, no extra commentary
"""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"  [WARN] Cover letter generation failed: {e}")
        return f"""Dear Hiring Manager,

I am excited to apply for the {job['title']} position at {job['company']}. As a final-year Information Science & Engineering student with hands-on experience in full stack development using the MERN stack and Kotlin/Ktor, I am confident in my ability to contribute meaningfully to your team.

Throughout my academic journey, I have built projects including DevConnect, a full-stack freelancing platform, and Neural Threads, a fashion e-commerce site — both demonstrating my ability to design scalable RESTful APIs, implement JWT authentication, and deploy responsive frontends using React.js.

I would welcome the opportunity to discuss how my skills align with your team's needs. Thank you for your time and consideration.

Warm regards,
{CANDIDATE_NAME}
"""


def save_cover_letter_docx(letter_text: str, job: dict, output_path: str):
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    header = doc.add_paragraph()
    name_run = header.add_run(CANDIDATE_NAME.upper())
    name_run.font.name = "Calibri"
    name_run.font.size = Pt(14)
    name_run.font.bold = True

    contact = doc.add_paragraph()
    contact_run = contact.add_run(f"{CANDIDATE_EMAIL}  |  {CANDIDATE_PHONE}  |  {CANDIDATE_LOCATION}")
    contact_run.font.name = "Calibri"
    contact_run.font.size = Pt(9)

    doc.add_paragraph()

    subject = doc.add_paragraph()
    sub_run = subject.add_run(f"Re: Application for {job['title']} - {job['company']}")
    sub_run.font.name = "Calibri"
    sub_run.font.size = Pt(10)
    sub_run.font.bold = True

    doc.add_paragraph()

    for para_text in letter_text.split("\n\n"):
        para_text = para_text.strip()
        if not para_text:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run(para_text)
        run.font.name = "Calibri"
        run.font.size = Pt(10)

    doc.save(output_path)
    print(f"  [OK] Cover letter saved: {output_path}")


def create_cover_letter(job: dict) -> str:
    print(f"\n[CL] Generating cover letter for: {job['title']} @ {job['company']}")
    letter_text = generate_cover_letter_text(job)
    safe_company = re.sub(r"[^\w]", "_", job["company"])[:30]
    safe_title = re.sub(r"[^\w]", "_", job["title"])[:20]
    filename = f"CL_{CANDIDATE_NAME.replace(' ', '_')}_{safe_title}_{safe_company}.docx"
    output_path = os.path.join(OUTPUT_DIR, filename)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    save_cover_letter_docx(letter_text, job, output_path)
    return output_path
