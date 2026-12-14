import re
import unicodedata

# ==================================================
# SKILLMATCH AI - Expanded Skill Extraction
# ==================================================

KNOWN_SKILLS = [
    # Programming languages
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "r",
    "javascript",
    "typescript",
    "php",
    "ruby",
    "go",
    "rust",
    "kotlin",
    "swift",
    "matlab",
    "embedded c",
    "vhdl",
    "verilog",
    # Web development
    "html",
    "css",
    "react",
    "angular",
    "vue.js",
    "node.js",
    "express.js",
    "flask",
    "django",
    "fastapi",
    "spring",
    "spring boot",
    "rest api",
    "graphql",
    "bootstrap",
    # Data and databases
    "sql",
    "mysql",
    "postgresql",
    "sqlite",
    "mongodb",
    "oracle database",
    "redis",
    "database management",
    "data analysis",
    "data visualization",
    "data cleaning",
    "pandas",
    "numpy",
    "scipy",
    "excel",
    "power bi",
    "tableau",
    "statistics",
    "probability",
    "data engineering",
    "etl",
    "big data",
    "apache spark",
    "hadoop",
    # AI and machine learning
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "keras",
    "natural language processing",
    "nlp",
    "computer vision",
    "opencv",
    "generative ai",
    "large language models",
    "llm",
    "prompt engineering",
    "feature engineering",
    "model evaluation",
    "neural networks",
    "reinforcement learning",
    "time series forecasting",
    "xgboost",
    # Cloud, DevOps and cybersecurity
    "aws",
    "microsoft azure",
    "google cloud",
    "cloud computing",
    "docker",
    "kubernetes",
    "git",
    "github",
    "gitlab",
    "linux",
    "windows server",
    "ci/cd",
    "jenkins",
    "terraform",
    "ansible",
    "network security",
    "cybersecurity",
    "ethical hacking",
    "penetration testing",
    "firewalls",
    "tcp/ip",
    "networking",
    "devops",
    "monitoring",
    "system administration",
    # Software engineering
    "data structures",
    "algorithms",
    "object-oriented programming",
    "oop",
    "software engineering",
    "software testing",
    "unit testing",
    "debugging",
    "agile",
    "scrum",
    "microservices",
    "system design",
    "api development",
    # Electronics and communication
    "electronics",
    "digital electronics",
    "analog electronics",
    "embedded systems",
    "microcontrollers",
    "arduino",
    "esp32",
    "internet of things",
    "iot",
    "pcb design",
    "circuit design",
    "circuit debugging",
    "signal processing",
    "communication systems",
    "verilog hdl",
    "fpga",
    "uart",
    "spi",
    "i2c",
    "oscilloscope",
    "vlsi",
    "matlab simulink",
    # Electrical engineering
    "electrical engineering",
    "power systems",
    "electrical machines",
    "power electronics",
    "plc",
    "scada",
    "control systems",
    "electrical maintenance",
    "electrical safety",
    "autoCAD electrical",
    "transformers",
    "motor control",
    "renewable energy",
    "solar energy",
    # Mechanical engineering
    "mechanical engineering",
    "autocad",
    "solidworks",
    "catia",
    "creo",
    "ansys",
    "finite element analysis",
    "fea",
    "cad",
    "cam",
    "gd&t",
    "manufacturing processes",
    "product design",
    "thermal engineering",
    "fluid mechanics",
    "robotics",
    "cnc machining",
    "quality control",
    "computer-aided design",
    "computer-aided manufacturing",
    # Civil engineering
    "civil engineering",
    "revit",
    "staad.pro",
    "etabs",
    "quantity surveying",
    "estimation",
    "bill of quantities",
    "boq",
    "site supervision",
    "construction management",
    "structural analysis",
    "structural design",
    "geotechnical engineering",
    "surveying",
    "building information modeling",
    "bim",
    "project planning",
    "concrete technology",
    # Teaching, faculty and research
    "teaching",
    "curriculum design",
    "lesson planning",
    "classroom management",
    "student mentoring",
    "faculty development",
    "academic administration",
    "academic coordination",
    "outcome-based education",
    "course development",
    "laboratory instruction",
    "research methodology",
    "scientific writing",
    "technical writing",
    "literature review",
    "experimental design",
    "research and development",
    "project supervision",
    "publication writing",
    "technical documentation",
    "project management",
    "team leadership",
    "communication skills",
]


# Map alternative spellings/abbreviations to standard skills.
SKILL_ALIASES = {
    "js": "javascript",
    "py": "python",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "opencv": "opencv",
    "open cv": "opencv",
    "natural language processing": "natural language processing",
    "restful api": "rest api",
    "rest apis": "rest api",
    "postgres": "postgresql",
    "postgre sql": "postgresql",
    "powerbi": "power bi",
    "pytorch framework": "pytorch",
    "tensorflow framework": "tensorflow",
    "amazon web services": "aws",
    "amazon aws": "aws",
    "azure cloud": "microsoft azure",
    "gcp": "google cloud",
    "internet of things (iot)": "internet of things",
    "iot": "iot",
    "machine-learning": "machine learning",
    "deep-learning": "deep learning",
    "artificial intelligence (ai)": "artificial intelligence",
    "ai/ml": "artificial intelligence",
    "ml": "machine learning",
    "natural-language processing": "natural language processing",
    "c plus plus": "c++",
    "c sharp": "c#",
    "object oriented programming": "object-oriented programming",
    "computer aided design": "computer-aided design",
    "computer aided manufacturing": "computer-aided manufacturing",
    "bill of quantities (boq)": "bill of quantities",
    "finite-element analysis": "finite element analysis",
}


def normalize_skill(skill):
    """Normalize a skill into lowercase, trimmed text."""
    skill = unicodedata.normalize("NFKC", str(skill))
    return skill.strip().lower()


def _contains_skill(text, skill):
    """
    Match a skill without matching it as part of an unrelated word.
    Allows punctuation variations in common technical terms.
    """
    escaped = re.escape(skill.lower())

    # Allow flexible spaces around multiword skill names.
    escaped = escaped.replace(r"\ ", r"\s+")

    # Boundaries avoid matches such as 'c' inside 'civil'.
    pattern = r"(?<!\w)" + escaped + r"(?!\w)"
    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def extract_skills(text):
    """
    Extract known skills from resume text.

    Returns:
        list[str]: unique normalized skills detected in the resume.
    """
    if not isinstance(text, str) or not text.strip():
        return []

    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("\u2013", "-").replace("\u2014", "-")

    found_skills = set()

    # Detect canonical skills.
    for skill in KNOWN_SKILLS:
        if _contains_skill(text, skill):
            found_skills.add(normalize_skill(skill))

    # Detect aliases and map them to canonical skill names.
    for alias, canonical in SKILL_ALIASES.items():
        if _contains_skill(text, alias):
            found_skills.add(normalize_skill(canonical))

    # Return deterministic output for repeatable testing.
    return sorted(found_skills)
