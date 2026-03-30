# Flask import (web framework)
from flask import Flask, render_template, request, send_from_directory
# OS for file handling
import os
# DOCX file read karva mate
from docx import Document
# PDF read karva mate
import PyPDF2
# Regular expression (experience find karva mate)
import re   

# Flask app create
app = Flask(__name__)

# Upload folder define
UPLOAD_FOLDER = "uploads"

# Folder exist na hoy to create karo
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Resume Text Extract (DOCX)
def extract_text_from_docx(file_path):

    # DOCX file open karo
    doc = Document(file_path)

    text = ""

    # Badha paragraphs read karo
    for para in doc.paragraphs:
        text += para.text + " "

    return text

# Resume Text Extract (PDF)
def extract_text_from_pdf(file_path):

    text = ""

    # PDF open in binary mode
    with open(file_path, "rb") as file:

        # PDF reader object
        reader = PyPDF2.PdfReader(file)

        # Badha pages read karo
        for page in reader.pages:
            text += page.extract_text()

    return text

# FIELD-WISE SCORING FUNCTION
def match_score(jd, resume):

    # Lowercase for easy matching
    jd = jd.lower()
    resume = resume.lower()

    total_score = 0  # Total score initialize

    # ---------------- SKILL ----------------
    # Python + OOP check
    if "python" in resume and "oop" in resume:
        skill_score = 2
    else:
        skill_score = 1

    total_score += skill_score

    # ---------------- CITY ----------------
    # Ahmedabad match check
    if "ahmedabad" in resume:
        city_score = 2
    else:
        city_score = 1

    total_score += city_score

    # ---------------- EXPERIENCE ----------------
    # Regex thi "3 years", "2 year" find karo
    exp_match = re.search(r'(\d+)\s*(year|years)', resume)

    if exp_match:
        # Number extract karo
        exp = int(exp_match.group(1))

        # 3+ years hoy to high score
        exp_score = 2 if exp >= 3 else 1
    else:
        exp_score = 1

    total_score += exp_score

    # ---------------- EDUCATION ----------------
    # Bachelor + CS/IT check
    if "bachelor" in resume and ("computer science" in resume or "it" in resume):
        edu_score = 2
    else:
        edu_score = 1

    total_score += edu_score

    # Return all scores
    return {
        "total": total_score,
        "skill": skill_score,
        "city": city_score,
        "experience": exp_score,
        "education": edu_score
    }

#  HOME PAGE ROUTE
@app.route("/")
def home():

    # index.html show karo
    return render_template("index.html")

# FILE UPLOAD ROUTE
@app.route("/upload", methods=["POST"])
def upload():

    # Job description form mathi lo
    job_description = request.form["job_description"]

    # Multiple files lo
    files = request.files.getlist("resumes[]")

    results = []  # Final result list

    # Loop through files
    for file in files:

        # Empty file ignore karo
        if file.filename == "":
            continue

        # File path create
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)

        # File save karo
        file.save(file_path)

        # File type check
        if file.filename.endswith(".docx"):
            resume_text = extract_text_from_docx(file_path)

        elif file.filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(file_path)

        else:
            continue  # Unsupported file skip

        # Score calculate
        field_score = match_score(job_description, resume_text)

        # Percentage calculate (out of 8)
        percentage = (field_score["total"] / 8) * 100

        # Result add karo
        results.append({
            "name": file.filename,
            "score": field_score["total"],
            "percentage": round(percentage, 2),

            # Field-wise scores
            "skill": field_score["skill"],
            "city": field_score["city"],
            "experience": field_score["experience"],
            "education": field_score["education"]
        })

    # ---------------- SORT RESULTS ----------------
    # Highest score first
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    # Result page show karo
    return render_template("result.html", results=results)

# VIEW / DOWNLOAD RESUME
@app.route('/resume/<path:filename>')
def view_resume(filename):

    # Upload folder mathi file serve karo
    return send_from_directory(UPLOAD_FOLDER, filename)

# RUN APP
if __name__ == "__main__":

    # Debug mode ON (development mate)
    app.run(debug=True)