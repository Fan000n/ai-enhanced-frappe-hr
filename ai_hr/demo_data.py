import frappe


def ensure_warehouse_types():
    for wt in ["Transit", "Default"]:
        if not frappe.db.exists("Warehouse Type", wt):
            frappe.get_doc({
                "doctype": "Warehouse Type",
                "name": wt,
            }).insert(ignore_permissions=True)


def ensure_genders():
    for g in ["Male", "Female", "Other"]:
        if not frappe.db.exists("Gender", g):
            frappe.get_doc({
                "doctype": "Gender",
                "gender": g,
            }).insert(ignore_permissions=True)


def get_or_create_company():
    existing = frappe.db.get_value("Company", {}, "name")
    if existing:
        return existing

    ensure_warehouse_types()

    company = frappe.get_doc({
        "doctype": "Company",
        "company_name": "Demo Corp",
        "abbr": "DC",
        "default_currency": "USD",
        "country": "United States",
    })
    company.insert(ignore_permissions=True)
    return company.name


def get_or_create_demo_employee():
    company = get_or_create_company()
    ensure_genders()

    existing = frappe.db.get_value(
        "Employee",
        {"first_name": "Demo", "last_name": "Employee"},
        "name",
    )
    if existing:
        return existing

    emp = frappe.get_doc({
        "doctype": "Employee",
        "first_name": "Demo",
        "last_name": "Employee",
        "gender": "Male",
        "date_of_birth": "1995-05-15",
        "date_of_joining": "2021-01-10",
        "company": company,
        "status": "Active",
    })
    emp.insert(ignore_permissions=True)
    return emp.name


def run_demo():
    emp_name = get_or_create_demo_employee()
    print(f"Demo Employee created/found: {emp_name}")

    from ai_hr.api import predict_attrition
    result = predict_attrition(emp_name)

    print("\n--- Attrition Prediction API Result ---")
    for key, value in result.items():
        print(f"{key}: {value}")

    frappe.db.commit()
    print("\nTransaction committed to database.")
    return result
