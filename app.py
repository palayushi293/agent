import os
from flask import Flask, request, render_template, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
import pyttsx3

from questions import questions
from oral import oral_questions
from ext import extract_text_from_pdf, extract_text_from_docx, analyze_resume_with_groq

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
AUDIO_FOLDER = "audio_uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['AUDIO_FOLDER'] = AUDIO_FOLDER

# ---------------- 1. Resume Upload Page ----------------
@app.route("/", methods=["GET", "POST"])
def upload_resume():
    if request.method == "POST":
        file = request.files.get("resume")
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            return redirect(url_for("technical_questions", filename=filename))
    return render_template("index.html")  # <-- separate upload page

# ---------------- 2. Technical Questions Page ----------------
@app.route("/technical/<filename>", methods=["GET", "POST"])
def technical_questions(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    # Extract resume text
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(filepath)
    elif filename.endswith(".docx"):
        text = extract_text_from_docx(filepath)
    else:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()

    # Analyze resume
    result = analyze_resume_with_groq(text)
    skills = result.get("skills", [])
    work_exp = result.get("work_experience", [])

    if request.method == "POST":
        # Collect technical answers
        user_answers = {}
        for i in range(1, len(questions)+1):
            user_answers[f"Question {i}"] = request.form.get(f"q_{i}", "Not answered")
        return render_template("behavioral.html",
                               oral_questions=oral_questions,
                               technical_answers=user_answers)

    return render_template("assessment.html",
                           questions=questions,
                           skills=skills,
                           work_exp=work_exp)


if __name__ == "__main__":
    app.run(debug=True)
