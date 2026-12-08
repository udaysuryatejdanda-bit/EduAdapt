# EduAdapt

EduAdapt is a Flask-based adaptive testing platform for teachers and students. Teachers can create tests, optionally generate multiple-choice questions from PDF study materials, share an 8-character test code, and monitor students through a live dashboard. Students join with the code, answer questions, and receive immediate scoring feedback.

**Repository:** https://github.com/udaysuryatejdanda-bit/EduAdapt

## Features

- Create titled tests with a configurable question count and time limit
- Generate multiple-choice questions from uploaded PDF documents
- Create and share unique 8-character test codes
- Join tests with a student name
- Answer generated or built-in question-bank questions
- Track scores, streaks, progress, and completion state
- View live teacher dashboards with test and student results
- Use the app through a simple browser interface

## How It Works

1. A teacher opens `/make` and creates a test.
2. The teacher may upload a PDF; EduAdapt extracts the text and generates questions using `AIQuestionGenerator`.
3. The server creates a unique test code and stores the test in memory.
4. A student enters the code and name at `/join`.
5. The student is redirected to `/test`, where questions are delivered through the API.
6. Answers are scored immediately, and results are available to the teacher dashboard.

## Technology Stack

- Python 3
- Flask
- PyPDF2
- HTML, CSS, and JavaScript
- In-memory Python dictionaries for application data
- Optional template dependencies from `requirements.txt`

## Project Structure

```text
EduAdapt/
├── app.py                 # Flask application, routes, and in-memory test state
├── ai_generator.py        # PDF text extraction and question generation
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html         # Home page
│   ├── make.html          # Teacher test creation
│   ├── join.html          # Student test joining
│   ├── test.html          # Student test interface
│   ├── dashboard.html     # Teacher/live results dashboard
│   └── discover.html      # Discovery/about page
└── README.md
```

## Requirements

- Python 3.10 or newer
- `pip`

The core application requires only Flask and PyPDF2. The repository also contains a broader `requirements.txt` for optional/experimental components.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/udaysuryatejdanda-bit/EduAdapt.git
cd EduAdapt
```

### 2. Create and activate a virtual environment

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

For the core Flask app:

```bash
pip install Flask==2.3.3 PyPDF2==3.0.1
```

To attempt installing all dependencies listed by the project:

```bash
pip install -r requirements.txt
```

> Some packages in `requirements.txt` are optional or intended for additional features and may require platform-specific system libraries. Use the core dependencies above for the standard teacher/student test flow.

## Run the Application

From the project directory:

```bash
python app.py
```

If Python is configured to use an alternate executable, use `py app.py` on Windows.

Open:

- Home: http://localhost:5000
- Create a test: http://localhost:5000/make
- Join a test: http://localhost:5000/join
- Dashboard: http://localhost:5000/dashboard
- Test interface: http://localhost:5000/test

When launched directly, Flask runs in debug mode with the server exposed on `0.0.0.0:5000`.

## Usage

### Teacher

1. Open `/make`.
2. Enter a test title.
3. Choose the number of questions and time limit.
4. Upload a PDF and generate questions, or create a test using the fallback question bank.
5. Share the generated test code.
6. Open the dashboard to monitor joined students and results.

### Student

1. Open `/join`.
2. Enter the 8-character test code and full name.
3. Start answering when redirected to `/test`.
4. View the score and completion result after the final question.

## PDF Question Generation

`ai_generator.py`:

- Reads PDF text with PyPDF2
- Extracts key terms from the document
- Builds multiple-choice questions from templates
- Returns question text, options, correct answer, difficulty, subject, and type

PDF processing is available through `POST /api/process_pdf`.

## Main API Routes

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/` | Home page |
| `GET` | `/make` | Teacher test creation |
| `GET` | `/join` | Student join page |
| `GET` | `/test` | Student test interface |
| `GET` | `/dashboard` | Teacher dashboard |
| `POST` | `/api/process_pdf` | Extract PDF text and generate questions |
| `POST` | `/api/create_test` | Create a test |
| `POST` | `/api/join_test` | Join a test |
| `GET` | `/api/get_question/<student_id>` | Get the student's next question |
| `POST` | `/api/submit_answer` | Submit and score an answer |
| `GET` | `/api/get_results/<student_id>` | Get a student's result |
| `GET` | `/api/test_status/<test_id>` | Get test status |
| `GET` | `/api/test_results/<test_id>` | Get detailed test results |
| `GET` | `/api/teacher/tests` | Get all tests and student summaries |

## Data Persistence

EduAdapt currently stores tests, students, questions, scores, and PDF-generated question data in server memory. This keeps setup simple, but data is lost when the Flask process restarts. Use a database or persistent session store before deploying for real-world or long-running use.

## Known Limitations

- No authentication or separate persistent teacher/student accounts
- No database-backed storage
- No server-side test timer enforcement
- PDF question quality depends on extracted text and the local template-based generator
- Debug mode is enabled in `app.py` and should not be used directly in production
- The in-memory state is not shared across multiple Flask processes

## Development Notes

Debug reset and status endpoints are included for local development:

- `GET /api/debug/status`
- `GET /api/debug/reset`

The reset endpoint clears the current in-memory tests, students, and questions.

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Make and test your changes locally.
4. Open a pull request describing the update.
