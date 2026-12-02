# AI Resume Analyzer

A Django web app that reviews your resume with AI. Upload a PDF, get a keyword score and a detailed AI review, then chat with an AI assistant about your resume.

## Features

- Resume PDF upload and text extraction
- Keyword-based score
- AI review powered by Groq (openai/gpt-oss-120b)
- Chat page with conversation memory
- Attach PDF, TXT or photo files in chat
- Replies in Hindi, Gujarati or English based on the script you type

## Tech Stack

Python, Django, Groq API, HTML/CSS/JavaScript

## Run Locally

1. Clone the repo and create a virtual environment
2. pip install -r requirements.txt
3. Create a .env file with this line: GROQ_API_KEY=your_key_here (get a free key at console.groq.com/keys)
4. python manage.py runserver
5. Open http://127.0.0.1:8000

## Author

Dhruv Prajapati, BCA graduate, learning Python and Django
