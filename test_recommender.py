from pathlib import Path

from models.recommender import recommend_jobs
from utils.resume_parser import extract_resume_text
from utils.skill_extractor import extract_skills

# ==========================================
# SKILLMATCH AI - Resume Testing Script
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

# Enter the resume filename or relative path here.
# Example: "resume.pdf"
# Example: "test_resumes/04_teacher_faculty_12_years.pdf"
resume_input = input("Enter resume file path: ").strip().strip('"').strip("'")

file_path = Path(resume_input)

if not file_path.is_absolute():
    file_path = BASE_DIR / file_path

if not file_path.is_file():
    raise FileNotFoundError(
        f"Resume file not found: {file_path}\n" "Check the filename and path."
    )

print("\n==========================================")
print("       SKILLMATCH AI - RESUME TEST")
print("==========================================")

# Step 1: Extract resume text
text = extract_resume_text(str(file_path))

if not text or not text.strip():
    raise ValueError(
        "No text extracted. Check whether the PDF/DOCX " "contains readable text."
    )

print("\n[1] Extracted Resume Text:\n")
print(text[:3000])

if len(text) > 3000:
    print("\n... (text shortened for display)")

# Step 2: Extract skills
candidate_skills = extract_skills(text)

# Normalize skills for display
if isinstance(candidate_skills, str):
    candidate_skills = [
        skill.strip() for skill in candidate_skills.split(",") if skill.strip()
    ]

candidate_skills = list(dict.fromkeys(candidate_skills or []))

print("\n[2] Detected Skills:\n")
print(", ".join(candidate_skills) if candidate_skills else "No skills detected.")

# Step 3: Enter candidate experience
print("\n[3] Select candidate experience:")
print("1. Student")
print("2. Fresher")
print("3. 0-1 Years")
print("4. 1-3 Years")
print("5. 3+ Years")
print("6. 5+ Years")
print("7. 8+ Years")
print("8. 12+ Years")

experience_options = {
    "1": "Student",
    "2": "Fresher",
    "3": "0-1 Years",
    "4": "1-3 Years",
    "5": "3+ Years",
    "6": "5+ Years",
    "7": "8+ Years",
    "8": "12+ Years",
}

choice = input("Enter option (1-8): ").strip()

if choice not in experience_options:
    raise ValueError("Invalid choice. Please run the script again.")

candidate_experience = experience_options[choice]

print("\nSelected experience:", candidate_experience)

# Step 4: Recommend jobs
if not candidate_skills:
    print("\nWarning: No skills were detected. " "Recommendations may be inaccurate.")

results = recommend_jobs(candidate_skills, candidate_experience)

# Step 5: Display top 5 recommendations
print("\n==========================================")
print("       TOP 5 JOB RECOMMENDATIONS")
print("==========================================")

if results is None or results.empty:
    print(
        "No jobs found. Check your job dataset, " "skill extraction, and recommender."
    )
else:
    display_columns = [
        "job_title",
        "company",
        "match_score",
        "matched_skills",
        "missing_skills",
    ]

    available_columns = [col for col in display_columns if col in results.columns]

    print(results[available_columns].head(5).to_string(index=False))

print("\nResume testing completed.")
