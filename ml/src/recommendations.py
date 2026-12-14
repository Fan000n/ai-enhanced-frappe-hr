# 1. The Skill Taxonomy & Course Catalog (30-50 skills, 1 course per skill)
# In a real app, this would be a database table. Here, it's a Python dictionary.
COURSE_CATALOG = {
    # Data Skills
    "Python": "Python for Everybody (Coursera)",
    "SQL": "SQL for Data Science (Coursera)",
    "Statistics": "Introduction to Statistics (edX)",
    "Data Visualization": "Data Visualization with Tableau (Coursera)",
    "Excel": "Excel Skills for Business (Coursera)",
    "Machine Learning": "Machine Learning Specialization (Coursera)",
    "Deep Learning": "Deep Learning Specialization (Coursera)",
    "NLP": "Natural Language Processing (Hugging Face)",
    "Time Series": "Time Series Analysis (Udemy)",
    "A/B Testing": "A/B Testing (Udacity)",
    
    # Engineering Skills
    "Git": "Git and GitHub Crash Course (Udemy)",
    "Docker": "Docker Mastery (Udemy)",
    "Cloud Computing": "AWS Cloud Practitioner (AWS)",
    "API Development": "REST APIs with Flask and Python (Udemy)",
    "System Design": "Grokking the System Design Interview (Educative)",
    "JavaScript": "The Complete JavaScript Course (Udemy)",
    "React": "React - The Complete Guide (Udemy)",
    "HTML/CSS": "Web Development Bootcamp (Udemy)",
    "Database Design": "Database Design and Management (Coursera)",
    "Linux/Bash": "Linux Command Line Basics (Udacity)",
    
    # Soft/HR Skills
    "Project Management": "Google Project Management (Coursera)",
    "Agile/Scrum": "Agile with Atlassian Jira (Coursera)",
    "Communication": "Effective Communication (Coursera)",
    "Problem Solving": "Creative Problem Solving (Coursera)",
    "Leadership": "Leading People and Teams (Coursera)",
    "Domain Knowledge": "Business Analytics (Coursera)"
}

# 2. Target Roles and Required Skills (3-5 roles)
ROLE_REQUIREMENTS = {
    "Data Analyst": ["SQL", "Excel", "Data Visualization", "Statistics", "Communication"],
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Data Visualization"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Deep Learning", "Docker", "Cloud Computing", "Git"],
    "Software Engineer": ["Python", "Git", "System Design", "Database Design", "API Development"],
    "HR Manager": ["Leadership", "Communication", "Project Management", "Agile/Scrum"]
}

def get_skill_gap(employee_skills: list, target_role: str):
    """
    Compares employee skills against target role requirements.
    Returns missing skills and recommended courses.
    """
    # 1. Check if role exists
    if target_role not in ROLE_REQUIREMENTS:
        raise ValueError(f"Unknown target role: {target_role}")
    
    required_skills = set(ROLE_REQUIREMENTS[target_role])
    current_skills = set(employee_skills)
    
    # 2. Identify the gap
    missing_skills = required_skills - current_skills
    
    # 3. Map missing skills to courses
    recommendations = []
    for skill in missing_skills:
        # Fallback if a course isn't cataloged (prevents crashes)
        course = COURSE_CATALOG.get(skill, f"No course found for {skill}")
        recommendations.append({
            "skill": skill,
            "recommended_course": course
        })
        
    return {
        "target_role": target_role,
        "current_skills": list(current_skills),
        "missing_skills": list(missing_skills),
        "recommendations": recommendations
    }

# --- Quick Local Test ---
if __name__ == "__main__":
    print("=== SKILL GAP ENGINE TEST ===")
    
    # Example Employee
    employee_current_skills = ["Python", "Excel", "Communication"]
    target = "Data Scientist"
    
    print(f"Employee Skills: {employee_current_skills}")
    print(f"Target Role: {target}\n")
    
    result = get_skill_gap(employee_current_skills, target)
    
    print("--- Results ---")
    print(f"Missing Skills ({len(result['missing_skills'])}):")
    for rec in result['recommendations']:
        print(f" - {rec['skill']}: {rec['recommended_course']}")