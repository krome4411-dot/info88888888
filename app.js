function scrollToAnalyze() {
    const el = document.getElementById("analyze");
    if (el) el.scrollIntoView({ behavior: "smooth" });
}

// تبديل التبويبات
document.addEventListener("DOMContentLoaded", () => {
    const tabButtons = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");

    tabButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            tabButtons.forEach((b) => b.classList.remove("active"));
            tabContents.forEach((c) => c.classList.remove("active"));

            btn.classList.add("active");
            const tabId = btn.getAttribute("data-tab");
            document.getElementById(tabId).classList.add("active");
        });
    });

    // نماذج التحليل
    const fileForm = document.getElementById("file-form");
    const urlForm = document.getElementById("url-form");
    const textForm = document.getElementById("text-form");

    if (fileForm) {
        fileForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const status = document.getElementById("file-status");
            const fileInput = document.getElementById("file-input");
            if (!fileInput.files.length) {
                status.textContent = "الرجاء اختيار ملف.";
                return;
            }
            status.textContent = "جاري رفع الملف وتحليله...";
            const formData = new FormData();
            formData.append("file", fileInput.files[0]);

            try {
                const res = await fetch("/analyze-file", {
                    method: "POST",
                    body: formData,
                });
                const data = await res.json();
                redirectToResults(data);
            } catch (err) {
                status.textContent = "حدث خطأ أثناء التحليل.";
            }
        });
    }

    if (urlForm) {
        urlForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const status = document.getElementById("url-status");
            const urlInput = document.getElementById("url-input");
            if (!urlInput.value.trim()) {
                status.textContent = "الرجاء إدخال رابط.";
                return;
            }
            status.textContent = "جاري تحليل الرابط...";
            try {
                const res = await fetch("/analyze-url", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ url: urlInput.value.trim() }),
                });
                const data = await res.json();
                redirectToResults(data);
            } catch (err) {
                status.textContent = "حدث خطأ أثناء التحليل.";
            }
        });
    }

    if (textForm) {
        textForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const status = document.getElementById("text-status");
            const textInput = document.getElementById("text-input");
            if (!textInput.value.trim()) {
                status.textContent = "الرجاء إدخال نص.";
                return;
            }
            status.textContent = "جاري تحليل النص...";
            try {
                const res = await fetch("/analyze-text", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ text: textInput.value.trim() }),
                });
                const data = await res.json();
                redirectToResults(data);
            } catch (err) {
                status.textContent = "حدث خطأ أثناء التحليل.";
            }
        });
    }
});

// تخزين النتائج في localStorage ثم الانتقال لصفحة النتائج
function redirectToResults(data) {
    localStorage.setItem("analysisResult", JSON.stringify(data));
    window.location.href = "results.html";
}
