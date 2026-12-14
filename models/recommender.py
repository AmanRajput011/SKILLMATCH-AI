from pathlib import Path
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==========================================================
# SKILLMATCH AI - Job Recommendation Engine
# Supports students, experienced professionals, teachers,
# researchers, and multiple engineering branches.
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "data" / "jobs.csv"


# Normalize common alternative names for better matching.
SKILL_ALIASES = {
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "open cv": "opencv",
    "js": "javascript",
    "postgres": "postgresql",
    "restful api": "rest api",
    "powerbi": "power bi",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "iot": "internet of things",
    "aws cloud": "aws",
    "gcp": "google cloud",
    "oop": "object-oriented programming",
    "cad": "computer-aided design",
    "cam": "computer-aided manufacturing",
    "boq": "bill of quantities",
    "fea": "finite element analysis",
}


def normalize_skill(skill):
    """Normalize a skill or skill alias."""
    skill = str(skill).strip().lower()
    return SKILL_ALIASES.get(skill, skill)


def parse_skills(skills):
    """Convert a list or comma-separated skills into a clean list."""
    if skills is None:
        return []

    if isinstance(skills, str):
        skills = skills.split(",")

    result = []
    seen = set()

    for skill in skills:
        skill = normalize_skill(skill)

        if skill and skill not in seen:
            result.append(skill)
            seen.add(skill)

    return result


def parse_experience(experience):
    """
    Convert experience labels or numeric values into years.

    Examples:
    Student       -> 0
    Fresher       -> 0
    1-3 Years     -> 2
    3+ Years      -> 3
    5+ Years      -> 5
    8+ Years      -> 8
    12+ Years     -> 12
    """

    if experience is None:
        return 0.0

    if isinstance(experience, (int, float)):
        return max(0.0, float(experience))

    value = str(experience).strip().lower()

    labels = {
        "student": 0,
        "fresher": 0,
        "entry level": 0,
        "0-1 years": 1,
        "0-1 year": 1,
        "1-3 years": 2,
        "1-3 year": 2,
        "3+ years": 3,
        "3+ year": 3,
        "5+ years": 5,
        "5+ year": 5,
        "8+ years": 8,
        "8+ year": 8,
        "12+ years": 12,
        "12+ year": 12,
    }

    if value in labels:
        return float(labels[value])

    # Also accept values such as "12 years" or "12".
    match = re.search(r"\d+(?:\.\d+)?", value)

    if match:
        return max(0.0, float(match.group()))

    return 0.0


def get_experience_score(candidate_experience, required_experience):
    """
    Score experience suitability from 0 to 100.

    Candidates below the minimum receive a lower score.
    Candidates far above the required level receive a modest
    overqualification penalty, helping rank senior roles better.
    """

    candidate_years = parse_experience(candidate_experience)
    required_years = parse_experience(required_experience)

    difference = candidate_years - required_years

    if difference >= 0:
        if difference <= 2:
            return 100
        elif difference <= 5:
            return 90
        elif difference <= 8:
            return 75
        else:
            return 60

    gap = abs(difference)

    if gap <= 1:
        return 70
    elif gap <= 3:
        return 50
    else:
        return 25


def get_skill_gap(candidate_skills, required_skills):
    """Return matched and missing skills for a job."""

    candidate_set = set(parse_skills(candidate_skills))
    required_set = set(parse_skills(required_skills))

    matched = sorted(candidate_set.intersection(required_set))
    missing = sorted(required_set - candidate_set)

    return matched, missing


def get_skill_match_percentage(candidate_skills, required_skills):
    """Calculate the percentage of required skills matched."""

    required_set = set(parse_skills(required_skills))
    candidate_set = set(parse_skills(candidate_skills))

    if not required_set:
        return 0.0

    matched = candidate_set.intersection(required_set)

    return round(len(matched) / len(required_set) * 100, 2)


def get_learning_suggestions(missing_skills):
    """Suggest learning topics for missing skills."""

    learning_map = {
        "python": "Learn Python programming and problem solving.",
        "java": "Learn Java and object-oriented programming.",
        "sql": "Learn SQL queries and database fundamentals.",
        "mysql": "Learn MySQL database management.",
        "postgresql": "Learn PostgreSQL and relational databases.",
        "pandas": "Learn Pandas for data analysis.",
        "numpy": "Learn NumPy for numerical computing.",
        "scikit-learn": "Learn Scikit-learn and machine learning algorithms.",
        "machine learning": "Study supervised and unsupervised machine learning.",
        "deep learning": "Learn neural networks and deep learning.",
        "flask": "Learn Flask and REST API development.",
        "rest api": "Learn REST API design and development.",
        "docker": "Learn Docker and containerization.",
        "git": "Learn Git version control and GitHub workflows.",
        "linux": "Learn Linux commands and system administration.",
        "aws": "Learn AWS cloud fundamentals.",
        "html": "Learn HTML5 and webpage structure.",
        "css": "Learn CSS and responsive web design.",
        "javascript": "Learn JavaScript fundamentals and DOM manipulation.",
        "opencv": "Learn OpenCV and computer vision.",
        "nlp": "Learn Natural Language Processing fundamentals.",
        "natural language processing": "Study NLP techniques and text processing.",
        "ci/cd": "Learn CI/CD pipelines and DevOps automation.",
        "teaching": "Develop teaching methods and classroom delivery skills.",
        "curriculum design": "Learn curriculum planning and course design.",
        "student mentoring": "Develop student mentoring and academic advising skills.",
        "research methodology": "Study research methods and experimental design.",
        "technical writing": "Practice technical reports and scientific writing.",
        "autocad": "Practice technical drafting with AutoCAD.",
        "solidworks": "Learn 3D modelling and assemblies in SolidWorks.",
        "revit": "Learn BIM workflows using Revit.",
        "embedded systems": "Study microcontrollers, firmware, and embedded design.",
        "plc": "Learn PLC programming and industrial automation.",
        "power systems": "Study electrical power generation and distribution.",
        "project management": "Learn project planning, risk, and delivery.",
    }

    suggestions = []

    for skill in parse_skills(missing_skills):
        suggestion = learning_map.get(
            skill, f"Learn {skill} and practice it in a relevant project."
        )
        suggestions.append(suggestion)

    return suggestions


def load_jobs():
    """Load and validate the local CSV job dataset."""

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Job dataset not found: {DATASET_PATH}\n"
            "Place your dataset at data/jobs.csv."
        )

    jobs = pd.read_csv(DATASET_PATH)

    required_columns = {
        "job_id",
        "job_title",
        "company",
        "required_skills",
        "min_experience",
        "description",
    }

    missing_columns = required_columns - set(jobs.columns)

    if missing_columns:
        raise ValueError(
            "Dataset is missing required columns: " + ", ".join(sorted(missing_columns))
        )

    jobs = jobs.dropna(subset=["job_title", "required_skills"]).copy()

    jobs["required_skills"] = jobs["required_skills"].fillna("").astype(str)
    jobs["description"] = jobs["description"].fillna("").astype(str)
    jobs["company"] = jobs["company"].fillna("Not specified").astype(str)

    jobs["min_experience"] = pd.to_numeric(
        jobs["min_experience"], errors="coerce"
    ).fillna(0)

    return jobs.reset_index(drop=True)


def recommend_jobs(candidate_skills, candidate_experience):
    """
    Recommend relevant jobs using:
    1. TF-IDF text similarity
    2. Required-skill overlap
    3. Experience suitability

    Keeps the output columns used by the existing dashboard.
    """

    jobs = load_jobs()
    candidate_skills = parse_skills(candidate_skills)
    candidate_years = parse_experience(candidate_experience)

    if jobs.empty:
        return jobs

    candidate_text = " ".join(candidate_skills)

    # Include title and description as context so roles are not
    # ranked only from their required-skill list.
    job_text = (
        jobs["job_title"].fillna("").astype(str)
        + " "
        + jobs["required_skills"].fillna("").astype(str)
        + " "
        + jobs["description"].fillna("").astype(str)
    )

    if candidate_text.strip():
        vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            token_pattern=r"(?u)\b\w[\w+#.-]*\b",
        )

        try:
            matrix = vectorizer.fit_transform([candidate_text] + job_text.tolist())

            similarity = cosine_similarity(matrix[0:1], matrix[1:])[0]

            jobs["tfidf_score"] = similarity * 100

        except ValueError:
            jobs["tfidf_score"] = 0.0
    else:
        jobs["tfidf_score"] = 0.0

    # Skill matching
    gaps = jobs["required_skills"].apply(
        lambda required: get_skill_gap(candidate_skills, required)
    )

    jobs["matched_skills"] = gaps.apply(lambda pair: ", ".join(pair[0]))

    jobs["missing_skills"] = gaps.apply(lambda pair: ", ".join(pair[1]))

    jobs["skill_match_score"] = jobs["required_skills"].apply(
        lambda required: get_skill_match_percentage(candidate_skills, required)
    )

    # Experience scoring uses actual years, not ordinal levels.
    jobs["experience_score"] = jobs["min_experience"].apply(
        lambda required: get_experience_score(candidate_years, required)
    )

    # Weighted score: skills 55%, text relevance 15%, experience 30%.
    jobs["match_score"] = (
        jobs["skill_match_score"] * 0.55
        + jobs["tfidf_score"] * 0.15
        + jobs["experience_score"] * 0.30
    ).round(2)

    jobs["learning_suggestions"] = gaps.apply(
        lambda pair: get_learning_suggestions(pair[1])
    )

    def generate_job_reason(row):
        matched = row["matched_skills"]
        required = float(row["min_experience"])
        difference = candidate_years - required

        if matched:
            reason = "Relevant matching skills: " + matched + ". "
        else:
            reason = "Few required skills were detected in the resume. "

        if difference < 0:
            reason += (
                f"This role asks for {required:g} years of experience; "
                f"the candidate profile indicates about "
                f"{candidate_years:g} years."
            )
        elif difference > 5:
            reason += (
                "The candidate has substantially more experience "
                "than the listed minimum; consider senior-level roles too."
            )
        else:
            reason += (
                "The candidate's experience is reasonably aligned "
                "with the listed requirement."
            )

        return reason

    jobs["job_reason"] = jobs.apply(generate_job_reason, axis=1)

    # Higher score first; prefer roles with more matching skills
    # when scores are tied.
    jobs = jobs.sort_values(
        by=["match_score", "skill_match_score"], ascending=[False, False]
    ).reset_index(drop=True)

    return jobs
