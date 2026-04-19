# ============================================================
#  LinkedIn Auto-Apply — Configuration
#  Fill in your details before running
# ============================================================

# ---------- LinkedIn Credentials ----------
LINKEDIN_EMAIL = "your_email@gmail.com"
LINKEDIN_PASSWORD = "your_password"

# ---------- Your Profile ----------
CANDIDATE_NAME = "Abhishek Kumar"
CANDIDATE_EMAIL = "abhiabhisingh8050@gmail.com"
CANDIDATE_PHONE = "7338463746"
CANDIDATE_LOCATION = "Bangalore, India"

CANDIDATE_PROFILE = """
Final year Information Science & Engineering student at AMC Engineering College (GPA 7.9/10, graduating 2026).
Full Stack Developer proficient in MERN stack and Kotlin/Ktor backend architecture.
Experienced building secure, scalable applications using Ktor and MongoDB.
Projects include: DevConnect (Full Stack Freelancing Platform), Neural Threads (Fashion E-Commerce), Library Management System.
Skills: Java, Kotlin, JavaScript (ES6+), Python, C, SQL, React.js, HTML5, CSS3, Tailwind CSS,
Node.js, Express.js, Ktor, REST APIs, JWT Authentication, MongoDB, MySQL, Git, GitHub, Postman, AWS (Basics), Power BI.
Certifications: 100 Days of Code (Python), Kotlin Development, DevOps Fundamentals, Power BI Data Analysis.
"""

# ---------- Job Search Preferences ----------
JOB_TITLES = [
    "Full Stack Developer",
    "Backend Developer",
    "Frontend Developer",
    "Software Engineer"
]

LOCATIONS = ["Bangalore", "Remote"]

# Keywords that MUST appear in job description to apply
REQUIRED_KEYWORDS = []

# Keywords that disqualify a job (e.g. senior roles)
EXCLUDE_KEYWORDS = ["10+ years", "8+ years", "7+ years", "senior lead", "staff engineer", "principal"]

# Minimum match score (0-100) to apply for a job
MIN_MATCH_SCORE = 60

# Max applications per run (safety limit)
MAX_APPLICATIONS = 20

# ---------- AI Settings ----------
# Get your free key from https://aistudio.google.com
GEMINI_API_KEY = "paste_your_new_gemini_key_here"
AI_MODEL = "gemini-1.5-flash"

# ---------- Paths ----------
BASE_CV_PDF = "base_cv/Abhishek_Kumar.pdf"
OUTPUT_DIR = "output"
LOG_DB = "logs/applications.db"
LOG_CSV = "logs/applications.csv"
