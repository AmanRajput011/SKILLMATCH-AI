from utils.skill_extractor import extract_skills

text = """
I am a Python developer with knowledge of SQL,
Pandas, NumPy, Machine Learning and Git.
"""

skills = extract_skills(text)

print("Detected Skills:")
print(skills)
