frappe.ui.form.on("Employee", {
    refresh(frm) {
        console.log("AI HR employee.js loaded for", frm.doc.name);

        if (frm.is_new()) return;

        const roles = frappe.boot.user.roles || [];
        const canViewAttrition =
            roles.includes("HR Manager") ||
            roles.includes("HR Admin") ||
            roles.includes("System Manager");

        // ---------------------------------------------------------
        // 1. ATTRITION RISK PANEL (HR Admin / HR Manager only)
        // ---------------------------------------------------------
        if (canViewAttrition) {
            const attrition_html = `
                <div id="ai-attrition-panel" style="padding: 10px 0;">
                    <p style="color: #6c757d; margin-bottom: 10px;">
                        Run the calibrated model to estimate attrition risk for this employee.
                    </p>
                    <button class="btn btn-primary btn-sm" id="btn-run-attrition">
                        Run Attrition Assessment
                    </button>
                    <div id="ai-attrition-result" style="margin-top: 15px;"></div>
                </div>
            `;

            frm.dashboard.add_section(
                attrition_html,
                __("Estimated Attrition Risk (AI Decision Support)")
            );

            setTimeout(() => {
                const btn = document.getElementById("btn-run-attrition");
                if (btn) {
                    btn.addEventListener("click", () => {
                        btn.disabled = true;
                        btn.textContent = "Running...";
                        frappe.call({
                            method: "ai_hr.api.predict_attrition",
                            args: { employee: frm.doc.name },
                            callback: (r) => {
                                btn.disabled = false;
                                btn.textContent = "Run Attrition Assessment";
                                if (r.message) {
                                    renderAttritionResult(r.message);
                                }
                            },
                            error: () => {
                                btn.disabled = false;
                                btn.textContent = "Run Attrition Assessment";
                            }
                        });
                    });
                }
            }, 100);
        }

        // ---------------------------------------------------------
        // 2. SKILL-GAP PANEL (Employees + HR)
        // ---------------------------------------------------------
        const skill_roles = [
            "Data Analyst",
            "Data Scientist",
            "Machine Learning Engineer",
            "Software Engineer",
            "HR Manager"
        ];
        const role_options = skill_roles
            .map(r => `<option value="${r}">${r}</option>`)
            .join("");

        const skill_html = `
            <div id="ai-skillgap-panel" style="padding: 10px 0;">
                <div style="display: flex; gap: 10px; align-items: center; margin-bottom: 10px;">
                    <label style="margin: 0; font-weight: 500;">Target Role:</label>
                    <select id="ai-target-role" class="form-control input-sm" style="width: 220px;">
                        ${role_options}
                    </select>
                    <button class="btn btn-default btn-sm" id="btn-run-skillgap">
                        Analyze Skill Gap
                    </button>
                </div>
                <div id="ai-skillgap-result"></div>
            </div>
        `;

        frm.dashboard.add_section(
            skill_html,
            __("Skill-Gap & Training Recommendations")
        );

        setTimeout(() => {
            const btn = document.getElementById("btn-run-skillgap");
            if (btn) {
                btn.addEventListener("click", () => {
                    const targetRole = document.getElementById("ai-target-role").value;
                    frappe.call({
                        method: "ai_hr.api.get_employee_skill_gap",
                        args: {
                            employee: frm.doc.name,
                            target_role: targetRole
                        },
                        callback: (r) => {
                            if (r.message) {
                                renderSkillGapResult(frm, r.message);
                            }
                        }
                    });
                });
            }
        }, 100);

        // Reveal the dashboard section so the AI panels are visible
        if (frm.dashboard) {
            frm.dashboard.show();
        }
    }
});

function renderAttritionResult(data) {
    const container = document.getElementById("ai-attrition-result");
    if (!container) return;

    const pct = Math.round(data.probability * 100);
    const factorsHtml = (data.top_factors || [])
        .map((f, i) => `<li><strong>${i + 1}. ${frappe.utils.escape_html(f.factor)}</strong> (${frappe.utils.escape_html(f.direction)}, impact: ${f.impact})</li>`)
        .join("");

    container.innerHTML = `
        <div style="border: 1px solid #d1d8dd; border-radius: 6px; padding: 12px; background: #fafbfc;">
            <p style="font-size: 16px; margin-bottom: 6px;">
                <strong>Estimated Attrition Risk:</strong> ${pct}%
                &nbsp;|&nbsp;
                <strong>Risk Category:</strong> ${frappe.utils.escape_html(data.risk_category)}
            </p>
            <p style="margin-bottom: 4px;"><strong>Top factors identified by the model:</strong></p>
            <ol style="margin-bottom: 10px;">${factorsHtml}</ol>
            <p style="font-size: 12px; color: #6c757d; margin-bottom: 6px;">
                Model Version: ${frappe.utils.escape_html(data.model_version)} &nbsp;|&nbsp;
                Predicted At: ${frappe.utils.escape_html(data.predicted_at)}
            </p>
            <p style="font-size: 12px; color: #8a6d3b; background: #fcf8e3; border: 1px solid #faebcc; padding: 8px; border-radius: 4px; margin: 0;">
                <strong>Disclaimer:</strong> This is a statistical model estimate intended to support human review. It is not a factual prediction of an employee's future behavior.
            </p>
        </div>
    `;
}

function renderSkillGapResult(frm, data) {
    const container = document.getElementById("ai-skillgap-result");
    if (!container) return;

    const missing = (data.missing_skills || []).length
        ? `<ul>${data.missing_skills.map(s => `<li>${frappe.utils.escape_html(s)}</li>`).join("")}</ul>`
        : "<p>No missing skills! This employee already meets the role requirements.</p>";

    const courses = (data.recommendations || []).length
        ? `<ul>${data.recommendations.map(r => `<li><strong>${frappe.utils.escape_html(r.skill)}</strong>: ${frappe.utils.escape_html(r.recommended_course)}</li>`).join("")}</ul>`
        : "";

    container.innerHTML = `
        <div style="border: 1px solid #d1d8dd; border-radius: 6px; padding: 12px; background: #fafbfc;">
            <p><strong>Current Role:</strong> ${frappe.utils.escape_html(frm.doc.designation || "Not set")} &nbsp;|&nbsp;
               <strong>Target Role:</strong> ${frappe.utils.escape_html(data.target_role)}</p>
            <p style="margin-bottom: 4px;"><strong>Missing Skills:</strong></p>
            ${missing}
            ${courses ? `<p style="margin-bottom: 4px;"><strong>Recommended Courses:</strong></p>${courses}` : ""}
        </div>
    `;
}