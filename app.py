from flask import Flask, render_template, request, send_from_directory
import os
from docx import Document
import PyPDF2
import re   

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -------------------------------
# Resume Text Extract
# -------------------------------
def extract_text_from_docx(file_path):
    doc = Document(file_path)
    text = ""

    for para in doc.paragraphs:
        text += para.text + " "

    return text


def extract_text_from_pdf(file_path):
    text = ""

    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)

        for page in reader.pages:
            text += page.extract_text()

    return text


# -------------------------------
# 🔥 FIELD-WISE SCORING FUNCTION
# -------------------------------
def match_score(jd, resume):

    jd = jd.lower()
    resume = resume.lower()

    total_score = 0

    # ---------------- SKILL ----------------
    if "python" in resume and "oop" in resume:
        skill_score = 2
    else:
        skill_score = 1
    total_score += skill_score

    # ---------------- CITY ----------------
    if "ahmedabad" in resume:
        city_score = 2
    else:
        city_score = 1
    total_score += city_score

    # ---------------- EXPERIENCE ----------------
    exp_match = re.search(r'(\d+)\s*(year|years)', resume)
    if exp_match:
        exp = int(exp_match.group(1))
        exp_score = 2 if exp >= 3 else 1
    else:
        exp_score = 1
    total_score += exp_score

    # ---------------- EDUCATION ----------------
    if "bachelor" in resume and ("computer science" in resume or "it" in resume):
        edu_score = 2
    else:
        edu_score = 1
    total_score += edu_score

    return {
        "total": total_score,
        "skill": skill_score,
        "city": city_score,
        "experience": exp_score,
        "education": edu_score
    }


# -------------------------------
# ROUTES
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():

    job_description = request.form["job_description"]
    files = request.files.getlist("resumes[]")

    results = []

    for file in files:

        if file.filename == "":
            continue

        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        if file.filename.endswith(".docx"):
            resume_text = extract_text_from_docx(file_path)

        elif file.filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(file_path)

        else:
            continue

        # 🔥 NEW scoring
        field_score = match_score(job_description, resume_text)

        percentage = (field_score["total"] / 8) * 100

        results.append({
            "name": file.filename,
            "score": field_score["total"],
            "percentage": round(percentage, 2),

            # 🔥 FIELD-WISE DATA
            "skill": field_score["skill"],
            "city": field_score["city"],
            "experience": field_score["experience"],
            "education": field_score["education"]
        })

    # SORT
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return render_template("result.html", results=results)


@app.route('/resume/<path:filename>')
def view_resume(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


if __name__ == "__main__":
    app.run(debug=True)