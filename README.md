# RoutineCraft AI

RoutineCraft AI is a smart course routine generation system developed for the **CSE 3812 Artificial Intelligence Laboratory** at **United International University (UIU)**.

The application validates a student’s academic information and uses a **Constraint Satisfaction Problem (CSP)** solver to generate up to three valid, conflict-free course routines.

## Features

- Google OAuth login
- UIU email-domain authorization
- Student CGPA validation
- CGPA-based credit limit checking
- Completed-credit eligibility checking
- Course prerequisite validation
- Class-time conflict detection
- Examination conflict detection
- CSP backtracking routine generation
- Minimum Remaining Values (MRV) heuristic
- Forward checking
- Realistic course, section and prerequisite data
- Modern Streamlit landing page and dashboard
- Light and dark theme support
- Automated unit testing

## Academic Rules

| CGPA Range | Maximum Credits |
|---|---:|
| Below 3.00 | 9 |
| 3.00–3.49 | 14 |
| 3.50–4.00 | 16 |

A selected course may also require:

- Specific prerequisite courses
- A minimum number of completed credits
- Available sections without class or examination conflicts

## How It Works

1. The student signs in using an approved UIU Google account.
2. The student enters their CGPA and completed credits.
3. The student selects the requested number of credits.
4. The student selects courses and completed prerequisites.
5. RoutineCraft validates all academic requirements.
6. The CSP solver assigns one section to every selected course.
7. Conflicting class and examination combinations are rejected.
8. The application displays up to three valid routine options.

## CSP Model

### Variables

Each selected course represents a CSP variable.

### Domains

The available sections of a course represent its domain.

### Constraints

A routine must satisfy the following constraints:

- One section must be selected for every course.
- Selected sections must not have overlapping class times.
- Selected sections must not have overlapping examinations.
- Required prerequisites must be completed.
- Minimum completed-credit requirements must be satisfied.
- Requested credits must remain within the CGPA credit limit.

### Search Strategy

The solver uses:

- Backtracking search
- Minimum Remaining Values (MRV)
- Forward checking
- Early conflict rejection
- A configurable solution limit

## Technology Stack

- Python
- Streamlit
- Pandas
- Authlib
- HTTPX
- Pytest
- HTML, CSS and JavaScript
- Git and GitHub

## Project Structure

```text
routinecraft-ai/
├── .streamlit/
│   ├── config.toml
│   └── secrets.example.toml
├── data/
│   ├── courses.csv
│   ├── eligibility_rules.csv
│   ├── prerequisites.csv
│   └── sections.csv
├── src/
│   ├── __init__.py
│   ├── auth.py
│   ├── constraints.py
│   ├── scoring.py
│   ├── service.py
│   ├── solver.py
│   └── validators.py
├── tests/
│   ├── test_auth.py
│   ├── test_constraints.py
│   ├── test_scoring.py
│   ├── test_service.py
│   ├── test_solver.py
│   └── test_validators.py
├── views/
│   ├── __init__.py
│   ├── app.css
│   ├── landing.html
│   └── landing.py
├── app.py
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Adit2288/routinecraft-ai.git
cd routinecraft-ai
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
```

### 3. Activate the environment

For Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Google Authentication Setup

Copy the example secrets file:

```powershell
Copy-Item .streamlit\secrets.example.toml .streamlit\secrets.toml
```

Configure `.streamlit/secrets.toml`:

```toml
[auth]
redirect_uri = "http://localhost:8501/oauth2callback"
cookie_secret = "YOUR_RANDOM_COOKIE_SECRET"

[auth.google]
client_id = "YOUR_GOOGLE_CLIENT_ID"
client_secret = "YOUR_GOOGLE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"

[app]
allowed_domains = ["bscse.uiu.ac.bd"]
```

Add this authorized redirect URI to the Google OAuth configuration:

```text
http://localhost:8501/oauth2callback
```

> Never commit `.streamlit/secrets.toml`. It contains sensitive authentication credentials and is ignored by Git.

## Run the Tests

```powershell
python -m pytest -q
```

Current verified result:

```text
48 passed
```

## Run the Application

```powershell
python -m streamlit run app.py
```

Open the following address:

```text
http://localhost:8501
```

## Team Members and Contributions

### Adit Ishmam

- CSP solver development
- Backtracking search
- MRV and forward checking
- Class conflict detection
- Examination conflict detection
- Core routine-generation logic
- Solver and constraint testing

### Jubair Ahmed Efty

- Course dataset development
- Section and prerequisite data
- Completed-credit eligibility rules
- Academic validation logic
- Data validation testing

### Shahriar Jaman Siyam

- Streamlit user interface
- Landing page and dashboard
- Google OAuth integration
- UIU email-domain authorization
- Application styling and navigation
- Authentication testing

## Security

- OAuth credentials are stored locally.
- `secrets.toml` is excluded from Git.
- Only approved UIU email domains can access protected pages.
- User-provided values are validated before routine generation.
- RoutineCraft does not request or store UCAM passwords.

## Important Note

RoutineCraft AI is an academic decision-support project.

It:

- Generates conflict-free routine recommendations
- Does not register courses automatically
- Does not modify UCAM information
- Does not guarantee course availability
- Does not replace official academic advising

## Project Status

**Completed and demo-ready**

- Authentication verified
- Academic validation verified
- CSP generation verified
- User interface integrated
- 48 automated tests passing
