* AI Resume Builder Backend

An intelligent resume builder API built with **FastAPI**, **JWT authentication**, **AI-powered suggestions**, and **ATS scoring**. This backend allows users to register/login, upload resumes, receive AI improvements, and get a simulated ATS (Applicant Tracking System) score.

---

**  Features

***  Authentication
- User registration, login & JWT-based session management
- Secure password hashing
- `fastapi-users` integration

***  Resume Handling
- Upload resume in PDF or DOCX
- Extract and parse content
- Resume save & retrieval by authenticated user

***  AI Integration
- Generate AI-powered suggestions for resume improvements
- Generate professional cover letters
- Powered by [Together.ai](https://together.ai/) or mock logic

***  ATS Scoring
- Resume score out of 100
- Keyword-based scoring logic
- Simple improvement tips

---

**  Project Structure

backend/
│
├── auth/ # User auth logic
│ ├── database.py
│ ├── models.py
│ ├── schemas.py
│ └── users.py
│
├── api/ # API routes
│ ├── resume.py # Resume upload/save/retrieve
│ ├── ai.py # AI suggestions and cover letter
│ └── ats.py # ATS scoring route
│
|── models/ # Resumes model routes
| └── resume.py # Display resume content in tables
|
├── services/
│ └── resume_parser.py # Extract text from resumes
│
├── main.py # FastAPI entrypoint
|── send_email.py # For email verification
|── .env
|── structure.txt
└── readme.md