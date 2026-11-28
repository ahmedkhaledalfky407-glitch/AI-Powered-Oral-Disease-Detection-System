# Web interface (standalone) — Oral Disease Detection

Added 2026-11-28 as an **additional** entrypoint. Nothing in the original
project was removed or replaced.

## Why this was added

The original Streamlit app (`app/app.py`) starts and its pages render, but
its **Disease detection** flow cannot complete in a fresh clone:

1. **The trained model is not in the repository.** Inference scans a
   `models/` folder for `*.keras` / `*.h5` files (`app/utils/prediction.py`).
   No such file exists anywhere in the repo and there is no `models/`
   folder: `.gitignore` excludes `*.keras`, `*.h5` and `models/`, so the
   trained EfficientNetB0 weights (see `artifacts/model_summary.txt`)
   were never committed. `list_available_models()` reports all four
   catalog models as unavailable.
2. **TensorFlow is missing from `requirements.txt`.** The detection path
   imports `tensorflow` (`app/utils/prediction.py`,
   `app/utils/preprocessing.py`), so uploading an image fails with
   `ModuleNotFoundError: No module named 'tensorflow'` in an environment
   built strictly from `requirements.txt` (reproduced 2026-11-28).
3. Note: if TensorFlow *were* installed without a trained file, the
   original code silently falls back to an **untrained** "preview"
   EfficientNetB0 and page `2_Disease_Detection.py` presents its output
   as a prediction. Treat any such output as meaningless — it is not a
   trained model.

## What this interface does

`web_interface/app.py` reuses the project's own discovery, class mapping
and image utilities, and:

- shows the real availability status of every catalog model;
- accepts an image upload and runs real input checks (format, size,
  224×224×3 preprocessing contract) — these work with only
  `requirements.txt` installed;
- runs the project's genuine inference pipeline **only** when a trained
  model file is present in `models/` *and* TensorFlow is installed;
- otherwise states plainly that detection is unavailable and why —
  it never fabricates a diagnosis.

## Design (updated 2026-11-28)

The interface was redesigned (visual/UX layer only — all functional logic
and the honest availability reporting are unchanged):

- hero header with project identity, key facts and a live ready/unavailable badge;
- a clear 4-step journey: **Model status → Upload → Image checks → Detection result**;
- model status as cards with colour indicators (green = available, red = unavailable)
  instead of plain alert boxes;
- an organised sidebar (about, class list, how to enable detection, disclaimer);
- image checks in a clean key/value panel, classes as chips, and a consistent
  medical palette (deep navy + teal) via a custom theme/CSS.

Verified after the redesign with Streamlit AppTest (no exceptions, with
and without an uploaded image; the upload passes the input checks and the
honest "no result" notice is shown while no trained model exists).

## Faster hosting alternative

The hosted Streamlit deployment boots slowly mainly because of free-tier
sleep and the heavy root `requirements.txt` (it installs pandas,
matplotlib, seaborn, plotly, scikit-learn — none used by this interface —
and lists Streamlit twice). A ready-to-deploy **FastAPI alternative** with
a minimal stack (118 MB environment vs 483 MB measured locally, ~2× faster
server boot, ~21 ms status responses) lives in
[`fast_interface/`](../fast_interface/) with its own README and
Dockerfile.

## Run

```bash
pip install -r requirements.txt
streamlit run web_interface/app.py
```

Original app (unchanged):

```bash
streamlit run app/app.py
```

## To enable real detection

1. Copy the trained model file produced by
   `notebooks/03_Model_Training.ipynb` (e.g. `*.keras`) into a `models/`
   folder at the repository root.
2. Install TensorFlow: `pip install tensorflow`
3. Restart the interface — the model status turns green and the
   "Run detection" button appears.

> Research/educational prototype — not a medical diagnosis.

---

## ملخص بالعربية

- التطبيق الأصلي يفتح وصفحاته تعمل، لكن خطوة **الكشف** نفسها لا تكتمل:
  ملف النموذج المدرّب غير موجود أصلاً في المستودع (مستبعد في
  `.gitignore`)، وحزمة TensorFlow غير موجودة في `requirements.txt`.
- هذه الواجهة الإضافية تعمل مع المتاح فعلياً: رفع صورة وفحصها وعرض
  حالة النماذج بصدق، وتشغيل الكشف الحقيقي فقط عند وضع ملف النموذج
  المدرّب في مجلد `models/` وتثبيت TensorFlow — دون اختلاق أي نتيجة طبية.
- تحديث 2026-11-28: أُعيد تصميم شكل الواجهة احترافياً (ترويسة وهوية
  بصرية، خطوات واضحة، بطاقات حالة ملوّنة للنماذج، شريط جانبي منظم)
  دون تغيير أي منطق وظيفي، وتم التحقق منها باختبارات AppTest.
- ولأن استضافة Streamlit بطيئة الإقلاع (نوم الخطة المجانية وثقل
  المتطلبات)، أُضيف بديل أسرع جاهز للنشر في مجلد `fast_interface/`
  (FastAPI بمتطلبات مصغّرة وDockerfile) بنفس السلوك الصادق.
