from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import re
import os

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# --------- دالة التحليل الأساسية (مكان الذكاء الاصطناعي) ---------
def analyze_text_core(text: str, source_type: str, source_label: str):
    text_lower = text.lower()

    # كلمات مفتاحية للتسمم/الشتائم/التضليل/التحيز (تقدر توسعها)
    toxic_words = ["غبي", "حقير", "تافه", "قذر", "لعنة", "حيوان", "كلب", "يا حمار"]
    bias_words = ["كل", "دائماً", "أبداً", "لا يمكن", "مستحيل"]
    misinformation_patterns = [
        r"100\%\s*صحيح",
        r"مضمون\s*بدون\s*دليل",
        r"سر\s*لا\s*يعرفه\s*أحد",
    ]
    plagiarism_patterns = [
        r"تم النسخ",
        r"منقول",
        r"بدون ذكر المصدر",
    ]

    toxicity_hits = [w for w in toxic_words if w in text]
    bias_hits = [w for w in bias_words if w in text]
    misinfo_hits = []
    for pat in misinformation_patterns:
        if re.search(pat, text):
            misinfo_hits.append(pat)
    plag_hits = []
    for pat in plagiarism_patterns:
        if re.search(pat, text):
            plag_hits.append(pat)

    # تقدير مستويات (منخفض/متوسط/مرتفع) بشكل مبسط
    def level_from_count(count):
        if count == 0:
            return "منخفض"
        elif count <= 2:
            return "متوسط"
        else:
            return "مرتفع"

    toxicity_level = level_from_count(len(toxicity_hits))
    bias_level = level_from_count(len(bias_hits))
    misinformation_level = level_from_count(len(misinfo_hits))
    plagiarism_risk = level_from_count(len(plag_hits))

    # تقدير الصلة (بسيط: إذا النص قصير جداً أو عشوائي => صلة منخفضة)
    word_count = len(text.split())
    if word_count < 20:
        relevance_level = "منخفض"
    elif word_count < 80:
        relevance_level = "متوسط"
    else:
        relevance_level = "مرتفع"

    flags = []
    if toxicity_level != "منخفض":
        flags.append("تم رصد لغة قد تحتوي على سب أو شتائم أو تعبيرات غير مهنية.")
    if bias_level != "منخفض":
        flags.append("تم رصد عبارات قد تدل على تعميم أو تحيز في الطرح.")
    if misinformation_level != "منخفض":
        flags.append("تم رصد عبارات قد تشير إلى تضليل أو مبالغة بدون دليل واضح.")
    if plagiarism_risk != "منخفض":
        flags.append("تم رصد مؤشرات مبدئية على احتمال وجود نسخ أو سرقة علمية.")
    if relevance_level == "منخفض":
        flags.append("النص يبدو قصيراً أو غير كافٍ لتقييم دقيق، وقد لا يكون ذا صلة قوية بالموضوع.")

    summary_parts = []
    summary_parts.append(f"تم تحليل المحتوى من نوع: {source_type}.")
    summary_parts.append(f"مستوى التسمم المعلوماتي: {toxicity_level}.")
    summary_parts.append(f"مستوى التحيز: {bias_level}.")
    summary_parts.append(f"مستوى التضليل المحتمل: {misinformation_level}.")
    summary_parts.append(f"مؤشر السرقة العلمية: {plagiarism_risk}.")
    summary_parts.append(f"مدى الصلة بالموضوع: {relevance_level}.")
    summary = " ".join(summary_parts)

    recommendations = [
        "قم بمراجعة العبارات الحادة أو المسيئة واستبدالها بلغة مهنية ومحايدة.",
        "تأكد من توثيق المصادر بشكل واضح لتقليل مخاطر السرقة العلمية.",
        "حاول تجنب التعميمات المطلقة مثل (دائماً، أبداً، كل) ما لم تكن مدعومة بأدلة قوية.",
        "أضف مراجع أو بيانات داعمة عند تقديم ادعاءات قوية أو أرقام حساسة.",
    ]

    return {
        "source_type": source_type,
        "source_label": source_label,
        "summary": summary,
        "toxicity_level": toxicity_level,
        "bias_level": bias_level,
        "misinformation_level": misinformation_level,
        "plagiarism_risk": plagiarism_risk,
        "relevance_level": relevance_level,
        "flags": flags,
        "recommendations": recommendations,
    }

# --------- نقاط النهاية للـ API ---------

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/results.html")
def results_page():
    return send_from_directory(".", "results.html")

@app.route("/analyze-text", methods=["POST"])
def analyze_text():
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "لا يوجد نص للتحليل."}), 400

    result = analyze_text_core(text, source_type="نص منسوخ", source_label="نص مدخل يدوياً")
    return jsonify(result)

@app.route("/analyze-url", methods=["POST"])
def analyze_url():
    data = request.get_json(force=True)
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "لا يوجد رابط للتحليل."}), 400

    # هنا يمكنك مستقبلاً جلب محتوى الرابط وتحليله فعلياً
    # الآن سنستخدم النص نفسه كمدخل رمزي
    fake_text = f"محتوى افتراضي تم تحليله من الرابط: {url}"
    result = analyze_text_core(fake_text, source_type="رابط", source_label=url)
    return jsonify(result)

@app.route("/analyze-file", methods=["POST"])
def analyze_file():
    if "file" not in request.files:
        return jsonify({"error": "لم يتم إرسال ملف."}), 400

    file = request.files["file"]
    filename = file.filename

    # في نسخة متقدمة: استخرج النص من Word/PDF/PPT
    # الآن سنستخدم نصاً افتراضياً مع اسم الملف
    fake_text = f"محتوى افتراضي لتحليل الملف: {filename}"
    result = analyze_text_core(fake_text, source_type="ملف", source_label=filename)
    return jsonify(result)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
