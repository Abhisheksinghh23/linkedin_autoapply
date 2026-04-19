# 🤖 LinkedIn Auto-Apply System
### Built for Abhishek Kumar — Full Stack Developer

Automatically scrapes LinkedIn, scores jobs with AI, tailors your CV & cover letter per application, and submits via Easy Apply.

---

## 📁 Project Structure

```
linkedin-autoapply/
├── main.py             → Run this to start everything
├── scraper.py          → LinkedIn job scraper (Playwright)
├── filter.py           → AI job scorer (Claude API)
├── cv_tailor.py        → CV keyword injector + ATS formatter
├── cover_letter.py     → AI cover letter generator
├── apply.py            → Easy Apply automation
├── tracker.py          → SQLite + CSV application logger
├── config.py           → ⚙️ YOUR SETTINGS GO HERE
├── requirements.txt    → Python dependencies
├── base_cv/            → Put your PDF here
├── output/             → Tailored CVs + cover letters saved here
└── logs/               → applications.db + applications.csv
```

---

## ⚙️ Setup (One-Time)

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure your settings
Open `config.py` and fill in:
```python
LINKEDIN_EMAIL    = "your_email@gmail.com"
LINKEDIN_PASSWORD = "your_password"
ANTHROPIC_API_KEY = "sk-ant-..."  # from console.anthropic.com
```

### 3. Get your Anthropic API key
- Go to https://console.anthropic.com
- Create an account → API Keys → New Key
- Paste it in `config.py`

---

## 🚀 Running the System

```bash
cd linkedin-autoapply
python main.py
```

The system will:
1. Open a browser and log into LinkedIn
2. Search for jobs matching your titles + locations
3. Score each job with AI (skip low matches)
4. Tailor your CV with job-specific keywords
5. Write a custom cover letter
6. Submit via Easy Apply
7. Log everything to `logs/applications.csv`

---

## ⚙️ Customization

| Setting | File | What it does |
|---|---|---|
| `MIN_MATCH_SCORE` | config.py | Lower = apply to more jobs (default: 60) |
| `MAX_APPLICATIONS` | config.py | Max apps per run (default: 20) |
| `EXCLUDE_KEYWORDS` | config.py | Skip jobs with these words |
| `JOB_TITLES` | config.py | Add/remove job titles to search |
| `LOCATIONS` | config.py | Add/remove locations |

---

## 📊 Tracking Applications

After each run, check:
- `logs/applications.csv` — full spreadsheet of all applications
- `output/` — all tailored CVs and cover letters saved by company

---

## ⚠️ Important Notes

1. **LinkedIn TOS**: Automation may violate LinkedIn's Terms of Service. Use responsibly and at your own risk. Consider adding delays between applications.
2. **Easy Apply only**: This system only applies to jobs with the LinkedIn Easy Apply button.
3. **Review before mass applying**: Run once with `MAX_APPLICATIONS = 3` to verify output quality before scaling up.
4. **2FA**: If your LinkedIn has 2-factor authentication, disable it temporarily or handle it manually when the browser opens.

---

## 🛠️ Troubleshooting

| Issue | Fix |
|---|---|
| Login fails | Check credentials in config.py, disable 2FA temporarily |
| No jobs found | LinkedIn may have changed their HTML — check scraper.py selectors |
| CV not uploading | Ensure output/ folder has .docx files and file path is correct |
| API errors | Check your Anthropic API key and account credits |

---

Built with: Python · Playwright · Claude API · python-docx · SQLite
