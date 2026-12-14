from pathlib import Path
import os
import uuid

import pandas as pd
from flask import Flask, render_template, request, session, redirect, url_for
from werkzeug.utils import secure_filename

from database.db import (
    create_tables,
    save_candidate,
    save_recommendation,
    get_recommendation_history,
    clear_recommendation_history,
)

from models.recommender import recommend_jobs
from utils.resume_parser import extract_resume_text
from utils.skill_extractor import extract_skills

# --------------------------------
# Flask configuration
# --------------------------------

app = Flask(__name__)

# Set a secure secret key in your environment for deployment.
app.secret_key = os.environ.get(
    "SKILLMATCH_SECRET_KEY", "change-this-secret-key-for-local-testing"
)

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "data" / "jobs.csv"
UPLOAD_FOLDER = BASE_DIR / "uploads"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


ALLOWED_EXTENSIONS = {".pdf", ".docx"}

# --------------------------------
# Database initialization
# --------------------------------

create_tables()


# --------------------------------
# Shared dataset loader
# --------------------------------


def load_job_dataset():
    """Load and validate the local job dataset."""

    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Job dataset not found: {DATASET_PATH}")

    jobs = pd.read_csv(DATASET_PATH)

    required_columns = [
        "job_id",
        "job_title",
        "company",
        "required_skills",
        "min_experience",
        "description",
    ]

    missing_columns = [col for col in required_columns if col not in jobs.columns]

    if missing_columns:
        raise ValueError(f"Dataset is missing columns: {missing_columns}")

    jobs["job_id"] = jobs["job_id"].astype(str)

    jobs["min_experience"] = pd.to_numeric(jobs["min_experience"], errors="coerce")

    jobs["required_skills"] = jobs["required_skills"].fillna("").astype(str)

    return jobs


# --------------------------------
# Home page
# --------------------------------


@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------
# Information pages
# --------------------------------


@app.route("/how-it-works")
def how_it_works():
    return render_template("how_it_works.html")


@app.route("/features")
def features():
    return render_template("features.html")


@app.route("/about")
def about():
    return render_template("about.html")


# --------------------------------
# Candidate profile and recommendations
# --------------------------------


@app.route("/profile", methods=["POST"])
def profile():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    experience = request.form.get("experience", "0").strip()

    manual_skills = request.form.get("skills", "")
    resume = request.files.get("resume")

    candidate_skills = []

    # 1. Process manually entered skills

    if manual_skills:
        candidate_skills.extend(
            skill.strip().lower() for skill in manual_skills.split(",") if skill.strip()
        )

    # 2. Process uploaded resume

    if resume and resume.filename:

        original_name = secure_filename(resume.filename)
        extension = Path(original_name).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return ("Unsupported resume format. Upload a PDF or DOCX file.", 400)

        if not original_name:
            return "Invalid filename.", 400

        # Use a unique filename to prevent collisions.
        unique_name = f"{uuid.uuid4().hex}{extension}"
        file_path = UPLOAD_FOLDER / unique_name

        try:
            resume.save(str(file_path))

            resume_text = extract_resume_text(str(file_path))

            if resume_text:
                resume_skills = extract_skills(resume_text)
                candidate_skills.extend(resume_skills)

        except Exception as exc:
            app.logger.exception("Resume processing failed")
            return (
                "Could not process the uploaded resume. "
                "Please try another PDF or DOCX file.",
                400,
            )

        finally:
            # Remove temporary uploaded file after parsing.
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                app.logger.warning("Could not remove temporary resume: %s", file_path)

    # 3. Normalize and deduplicate skills

    candidate_skills = sorted(
        {str(skill).strip().lower() for skill in candidate_skills if str(skill).strip()}
    )

    if not candidate_skills:
        return (
            "No skills were detected. Enter skills manually "
            "or upload a readable resume.",
            400,
        )

    skills_string = ", ".join(candidate_skills)

    # 4. Save candidate profile

    candidate_id = save_candidate(name, email, experience, skills_string)

    # 5. Generate recommendations using existing recommender

    results = recommend_jobs(candidate_skills, experience)

    if results is None or results.empty:
        top_jobs = []
    else:
        top_jobs = results.head(5).to_dict("records")

    # 6. Save report data in session

    session["report_data"] = {
        "name": name,
        "experience": experience,
        "skills": candidate_skills,
        "jobs": top_jobs,
    }

    # 7. Save recommendation history

    for job in top_jobs:
        save_recommendation(
            candidate_id,
            job["job_id"],
            job["match_score"],
            job["matched_skills"],
            job["missing_skills"],
        )

    # 8. Show dashboard

    return render_template(
        "dashboard.html",
        name=name,
        experience=experience,
        skills=candidate_skills,
        jobs=top_jobs,
    )


# --------------------------------
# Recommendation history
# --------------------------------


@app.route("/history")
def history():

    history_data = get_recommendation_history()

    # Use the same dataset as the recommender.
    jobs = load_job_dataset()

    job_details = jobs.set_index("job_id").to_dict("index")

    return render_template(
        "history.html", history=history_data, job_details=job_details
    )


# --------------------------------
# Clear recommendation history
# --------------------------------


@app.route("/history/clear", methods=["POST"])
def clear_history():

    # Only clear recommendation history.
    # Do not delete candidate profiles or the job dataset.
    clear_recommendation_history()

    return redirect(url_for("history"))


# --------------------------------
# Recommendation report
# --------------------------------


@app.route("/report")
def report():

    report_data = session.get("report_data")

    if not report_data:
        return ("No report data available. Please create a profile first.", 400)

    return render_template(
        "report.html",
        name=report_data["name"],
        experience=report_data["experience"],
        skills=report_data["skills"],
        jobs=report_data["jobs"],
    )


# --------------------------------
# Handle oversized uploads
# --------------------------------


@app.errorhandler(413)
def file_too_large(error):
    return "Resume exceeds the 10 MB upload limit.", 413


# --------------------------------
# Run Flask application
# --------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
