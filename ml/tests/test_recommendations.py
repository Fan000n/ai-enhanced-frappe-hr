import pytest
import sys
import os

# Add the ml/src folder to the path so we can import our recommendation engine
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from recommendations import get_skill_gap

def test_no_skills():
    """Test an employee with zero skills. Should return all required skills."""
    result = get_skill_gap([], "Data Analyst")
    # Data Analyst requires 5 skills, so all 5 should be missing
    assert len(result['missing_skills']) == 5
    assert len(result['recommendations']) == 5

def test_unknown_role():
    """Test passing a role that doesn't exist. Should raise a ValueError."""
    with pytest.raises(ValueError, match="Unknown target role: Astronaut"):
        get_skill_gap(["Python"], "Astronaut")

def test_all_skills_present():
    """Test an employee who already has every required skill. Should return empty lists."""
    # Get the exact skills required for Data Analyst
    from recommendations import ROLE_REQUIREMENTS
    all_da_skills = ROLE_REQUIREMENTS["Data Analyst"]
    
    result = get_skill_gap(all_da_skills, "Data Analyst")
    assert len(result['missing_skills']) == 0
    assert len(result['recommendations']) == 0

def test_duplicate_course_prevention():
    """Test that if an employee has duplicate skills, or multiple missing skills map to the same logic, it doesn't duplicate courses."""
    # Passing duplicate skills should still only result in unique missing skills
    result = get_skill_gap(["Python", "Python", "Excel"], "Data Analyst")
    
    # Extract recommended courses to check for duplicates
    courses = [rec['recommended_course'] for rec in result['recommendations']]
    assert len(courses) == len(set(courses)), "Duplicate courses found in recommendations!"