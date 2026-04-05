"""
AI Job Analyzer — Configuration
================================
Central configuration for the application.
"""

import os
from pathlib import Path

# ── App Metadata ──────────────────────────────────────────────
APP_NAME = "AI Job Analyzer"
APP_VERSION = "1.0.0"
APP_ICON = "🎯"
APP_DESCRIPTION = "AI-powered career assistant — analyze jobs, build resumes, close skill gaps."

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
DB_PATH = DATA_DIR / "ai_job_analyzer.db"
SKILLS_DB_PATH = DATA_DIR / "skills_db.json"
JOBS_CSV_PATH = DATA_DIR / "jobs_dataset.csv"
CSS_PATH = ASSETS_DIR / "style.css"

# ── API Keys (from environment variables) ─────────────────────
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# ── Auth Settings ─────────────────────────────────────────────
MIN_PASSWORD_LENGTH = 6
SESSION_EXPIRY_HOURS = 24

# ── File Upload Settings ──────────────────────────────────────
ALLOWED_RESUME_TYPES = ["pdf", "docx"]
MAX_UPLOAD_SIZE_MB = 10

# ── Skill Categories ─────────────────────────────────────────
SKILL_CATEGORIES = {
    "Programming Languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "C",
        "Go", "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R",
        "MATLAB", "Perl", "Dart", "Lua", "Shell", "Bash", "PowerShell",
        "SQL", "HTML", "CSS", "Sass", "LESS",
    ],
    "Web Frameworks": [
        "React", "Angular", "Vue.js", "Next.js", "Nuxt.js", "Svelte",
        "Django", "Flask", "FastAPI", "Express.js", "Spring Boot",
        "Ruby on Rails", "Laravel", "ASP.NET", "Streamlit", "Dash",
        "Node.js", "Nest.js", "Gatsby", "Remix",
    ],
    "Data Science & ML": [
        "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch",
        "Keras", "XGBoost", "LightGBM", "Matplotlib", "Seaborn",
        "Plotly", "OpenCV", "NLTK", "spaCy", "Hugging Face",
        "Jupyter", "SciPy", "StatsModels", "MLflow", "Weights & Biases",
        "Deep Learning", "Machine Learning", "NLP", "Computer Vision",
        "Data Mining", "Data Analysis", "Statistical Modeling",
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "GCP", "Google Cloud", "Docker", "Kubernetes",
        "Terraform", "Ansible", "Jenkins", "GitHub Actions", "GitLab CI",
        "CI/CD", "Linux", "Nginx", "Apache", "Heroku", "Vercel",
        "Netlify", "DigitalOcean", "CloudFormation", "Serverless",
    ],
    "Databases": [
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite",
        "Elasticsearch", "Cassandra", "DynamoDB", "Firebase",
        "Neo4j", "Oracle", "SQL Server", "MariaDB", "CouchDB",
        "Supabase", "Prisma", "Sequelize",
    ],
    "Tools & Platforms": [
        "Git", "GitHub", "GitLab", "Bitbucket", "JIRA", "Confluence",
        "Slack", "Trello", "Figma", "Adobe XD", "Sketch",
        "Postman", "Swagger", "VS Code", "IntelliJ", "Eclipse",
        "Tableau", "Power BI", "Excel", "Google Analytics",
        "Webpack", "Vite", "npm", "yarn", "pip", "Maven", "Gradle",
    ],
    "Soft Skills": [
        "Communication", "Leadership", "Teamwork", "Problem Solving",
        "Critical Thinking", "Time Management", "Adaptability",
        "Project Management", "Agile", "Scrum", "Kanban",
        "Mentoring", "Presentation", "Negotiation", "Decision Making",
        "Creativity", "Collaboration", "Strategic Thinking",
    ],
    "Cybersecurity": [
        "Penetration Testing", "Ethical Hacking", "SIEM",
        "Firewall", "IDS/IPS", "SOC", "Vulnerability Assessment",
        "OWASP", "Cryptography", "Network Security", "Endpoint Security",
        "Incident Response", "Compliance", "ISO 27001", "NIST",
    ],
}

# Flatten all skills for quick lookup
ALL_SKILLS = set()
for category_skills in SKILL_CATEGORIES.values():
    for skill in category_skills:
        ALL_SKILLS.add(skill.lower())
