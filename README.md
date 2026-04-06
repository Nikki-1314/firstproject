# Student Registration System

A full-stack student registration application built with:

- Frontend: HTML, CSS, JavaScript
- Backend: Python + Flask
- Database: MySQL

## Features

- Register a student (name, email, phone, course)
- View all registered students
- Delete a student
- Basic validation and duplicate email protection

## Project Structure

```text
firstproject/
├── app.py
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Setup Instructions

1. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create MySQL database credentials:

- Copy `.env.example` values into your environment variables or edit directly in your system settings.
- Make sure MySQL server is running.

4. Run the Flask app:

```bash
python app.py
```

5. Open in browser:

```text
http://127.0.0.1:5000
```

## API Endpoints

- `GET /api/health` - health check
- `GET /api/students` - list students
- `POST /api/students` - register a student
- `DELETE /api/students/<id>` - delete student
