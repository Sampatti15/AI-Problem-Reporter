# AI Problem Reporter

A small web app that turns **informal problem descriptions** into **formal letters** or **official reports** using AI. 

## Features

- **Name field** — Your name is included in the generated letter/report
- **Date & time** — Current date and time are added by the AI in the document
- **Output type** — Choose “Formal letter” or “Official report”
- **Copy** — Copy the final text to clipboard
- **Download PDF** — Save the result as a PDF file
- **Dark theme** — Full dark color variant

## Project structure

- `index.html` — Main page (form + result area)
- `css/styles.css` — Dark theme and layout
- `js/app.js` — Form submit, copy, PDF download
- `app.py` — Flask backend and AI integration
- `requirements.txt` — Python dependencies

## Screenshot

<img width="1856" height="894" alt="Screenshot 2026-02-26 184844" src="https://github.com/user-attachments/assets/68f4e6df-4159-43d6-be88-c81ece5cee60" />

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:
   ```bash
   python app.py
   ```
   Open **http://localhost:5000**

## Usage

1. Enter your **full name** (used in the letter/report).
2. Type your problem **informally** in the text area.
3. Choose **Formal letter** or **Official report**.
4. Click **Generate formal text**.
5. Use **Copy text** or **Download PDF** as needed.

## Tech

- **Frontend:** HTML, CSS, JavaScript (vanilla), [jsPDF](https://github.com/parallax/jsPDF) for PDF
- **Backend:** Python, Flask
- **AI:** You can paste your **Gemini API key** directly in the page (optional). If left empty, the app uses a built-in formal template (name + IST date/time + your text).


