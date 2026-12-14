import sqlite3
from pathlib import Path

# Store the database beside the project, not relative to
# whichever directory happens to launch the app.
BASE_DIR = Path(__file__).resolve().parent

# If this file is inside a database/ folder, use the parent:
# BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE = BASE_DIR / "skillmatch.db"


def get_connection():
    """Create a connection to the SKILLMATCH AI database."""
    connection = sqlite3.connect(str(DATABASE), timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    """Create the required tables and useful indexes."""
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL DEFAULT '',
                email TEXT NOT NULL DEFAULT '',
                experience TEXT NOT NULL DEFAULT 'Student',
                skills TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                job_id TEXT NOT NULL,
                match_score REAL DEFAULT 0,
                matched_skills TEXT DEFAULT '',
                missing_skills TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (candidate_id)
                    REFERENCES candidates(id)
                    ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_recommendations_candidate
            ON recommendations(candidate_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_recommendations_job
            ON recommendations(job_id)
        """)


def _skills_to_text(skills):
    """Convert a list of skills or text into database-safe text."""
    if skills is None:
        return ""

    if isinstance(skills, (list, tuple, set)):
        return ", ".join(str(skill) for skill in skills)

    return str(skills)


def save_candidate(name, email, experience, skills):
    """Save a candidate and return their database ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO candidates
                (name, email, experience, skills)
            VALUES (?, ?, ?, ?)
        """,
            (
                str(name or "").strip(),
                str(email or "").strip(),
                str(experience or "Student").strip(),
                _skills_to_text(skills),
            ),
        )

        return cursor.lastrowid


def save_recommendation(
    candidate_id, job_id, match_score, matched_skills, missing_skills
):
    """Save one recommended job for a candidate."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO recommendations (
                candidate_id,
                job_id,
                match_score,
                matched_skills,
                missing_skills
            )
            VALUES (?, ?, ?, ?, ?)
        """,
            (
                int(candidate_id),
                str(job_id),
                float(match_score or 0),
                _skills_to_text(matched_skills),
                _skills_to_text(missing_skills),
            ),
        )


def get_recommendation_history():
    """Return history in the same tuple format as the old code."""
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                candidates.name,
                recommendations.job_id,
                recommendations.match_score,
                recommendations.matched_skills,
                recommendations.missing_skills
            FROM recommendations
            JOIN candidates
                ON recommendations.candidate_id = candidates.id
            ORDER BY recommendations.id DESC
        """).fetchall()

        return [
            (
                row["name"],
                row["job_id"],
                row["match_score"],
                row["matched_skills"],
                row["missing_skills"],
            )
            for row in rows
        ]


def clear_recommendation_history():
    """
    Delete recommendation history only.
    Candidate records are preserved.
    """
    with get_connection() as connection:
        connection.execute("DELETE FROM recommendations")


def get_candidate_count():
    """Return the number of stored candidate profiles."""
    with get_connection() as connection:
        row = connection.execute("SELECT COUNT(*) AS total FROM candidates").fetchone()

        return row["total"]


def get_recommendation_count():
    """Return the number of stored recommendations."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS total FROM recommendations"
        ).fetchone()

        return row["total"]


if __name__ == "__main__":
    create_tables()
    print("SKILLMATCH AI database initialized successfully!")
    print("Database:", DATABASE)
    print("Candidates:", get_candidate_count())
    print("Recommendations:", get_recommendation_count())
