import json
import frappe
from frappe import _
from frappe.utils import now_datetime

from ai_hr.inference import get_inference_engine
from ml.src.recommendations import get_skill_gap as run_skill_gap


ALLOWED_ATTRITION_ROLES = {"HR Manager", "HR Admin", "System Manager"}


@frappe.whitelist()
def predict_attrition(employee):
    """
    Whitelisted in-process inference API.
    Route: ai_hr.api.predict_attrition(employee)
    """
    # 1. Authorization check: employees and regular users must get 403
    user_roles = set(frappe.get_roles(frappe.session.user))
    if not (user_roles & ALLOWED_ATTRITION_ROLES):
        frappe.throw(
            _("You are not permitted to view attrition risk assessments."),
            frappe.PermissionError,
        )

    if not employee:
        frappe.throw(_("Employee is required."))

    # 2. Retrieve Employee document
    if not frappe.db.exists("Employee", employee):
        frappe.throw(_("Employee {0} not found.").format(employee))

    employee_doc = frappe.get_doc("Employee", employee)

    # 3. Run inference using singleton engine (model loaded once at startup)
    engine = get_inference_engine()
    result = engine.predict(employee_doc)

    predicted_at = now_datetime()

    # 4. Store result in Employee Attrition Assessment DocType
    assessment = frappe.get_doc({
        "doctype": "Employee Attrition Assessment",
        "employee": employee,
        "probability": result["probability"],
        "risk_category": result["risk_category"],
        "top_factors": json.dumps(result["top_factors"]),
        "model_version": result["model_version"],
        "predicted_at": predicted_at,
    })
    assessment.insert(ignore_permissions=True)

    # 5. Return response for UI
    return {
        "assessment_name": assessment.name,
        "employee": employee,
        "probability": result["probability"],
        "risk_category": result["risk_category"],
        "top_factors": result["top_factors"],
        "model_version": result["model_version"],
        "threshold_used": result["threshold_used"],
        "predicted_at": str(predicted_at),
    }


@frappe.whitelist()
def get_employee_skill_gap(employee, target_role):
    """
    Whitelisted skill-gap API accessible to Employees and HR.
    """
    if not employee or not target_role:
        frappe.throw(_("Both employee and target_role are required."))

    # Employees can view their own skill gap; HR/System Manager can view any
    user = frappe.session.user
    user_roles = set(frappe.get_roles(user))
    emp_user = frappe.db.get_value("Employee", employee, "user_id")

    if not (user_roles & ALLOWED_ATTRITION_ROLES) and emp_user != user:
        frappe.throw(
            _("You are not permitted to view this employee's skill gap."),
            frappe.PermissionError,
        )

    # Look up current skills stored on the Employee Skill Map / child table if present,
    # or accept a fallback list from custom skill table.
    current_skills = []
    skill_map_name = frappe.db.get_value("Employee Skill Map", {"employee": employee}, "name")
    if skill_map_name:
        skill_map = frappe.get_doc("Employee Skill Map", skill_map_name)
        for row in skill_map.get("employee_skills", []):
            skill = row.get("skill")
            if skill and skill not in current_skills:
                current_skills.append(skill)

    try:
        gap = run_skill_gap(current_skills, target_role)
    except ValueError as e:
        frappe.throw(str(e))

    return gap