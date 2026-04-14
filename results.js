document.addEventListener("DOMContentLoaded", () => {
    const container = document.getElementById("results-container");
    const raw = localStorage.getItem("analysisResult");

    if (!raw) {
        container.innerHTML = "<p>لا توجد نتائج تحليل متاحة. الرجاء إجراء تحليل جديد.</p>";
        return;
    }

    const data = JSON.parse(raw);

    const {
        source_type,
        source_label,
        summary,
        toxicity_level,
        bias_level,
        misinformation_level,
        plagiarism_risk,
        relevance_level,
        flags,
        recommendations,
    } = data;

    const html = `
        <p><strong>نوع المصدر:</strong> ${source_type || "غير محدد"}</p>
        <p><strong>الوصف:</strong> ${source_label || "-"}</p>
        <hr style="margin: 16px 0; border-color: rgba(255,255,255,0.08);" />
        <h3>مؤشرات المخاطر</h3>
        <div style="margin: 10px 0;">
            ${renderBadge("مستوى التسمم المعلوماتي", toxicity_level)}
            ${renderBadge("مستوى التحيز", bias_level)}
            ${renderBadge("مستوى التضليل", misinformation_level)}
            ${renderBadge("مؤشر السرقة العلمية", plagiarism_risk)}
            ${renderBadge("مدى الصلة بالموضوع", relevance_level)}
        </div>
        <h3 style="margin-top: 18px;">ملخص التحليل</h3>
        <p>${summary || "لا يوجد ملخص متاح."}</p>
        <h3 style="margin-top: 18px;">أعلام وتحذيرات</h3>
        <ul>
            ${flags && flags.length ? flags.map((f) => `<li>${f}</li>`).join("") : "<li>لا توجد تحذيرات كبيرة.</li>"}
        </ul>
        <h3 style="margin-top: 18px;">توصيات</h3>
        <ul>
            ${recommendations && recommendations.length ? recommendations.map((r) => `<li>${r}</li>`).join("") : "<li>لا توجد توصيات إضافية.</li>"}
        </ul>
    `;

    container.innerHTML = html;
});

function renderBadge(label, level) {
    if (!level) return "";
    let cls = "badge-low";
    if (level === "متوسط") cls = "badge-medium";
    if (level === "مرتفع") cls = "badge-high";
    return `<span class="result-badge ${cls}">${label}: ${level}</span>`;
}
