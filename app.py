import os
import re
import fitz  # PyMuPDF
from flask import Flask, request, send_file, render_template, jsonify
from werkzeug.utils import secure_filename
import tempfile

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max

ALLOWED_EXTENSIONS = {'pdf'}

# ─── Patterns ────────────────────────────────────────────────────────────────
# Tunisian CIN  : 7-8 digits  e.g. 11118797
# Matricule Fiscal: alphanumeric code like 1609221Y/A/M000
CIN_PATTERN       = re.compile(r'\b\d{7,8}\b')
MATRICULE_PATTERN = re.compile(r'\b\d{6,8}[A-Z]/[A-Z]/[A-Z]\d{3}\b')

# Lines that explicitly carry a sensitive label — only these lines are parsed
SENSITIVE_LABELS = [
    "matricule fiscal",
    "matricule fiscal / cin",
    "/ cin",
    "n° cin",
    "n° matricule",
]
# ─────────────────────────────────────────────────────────────────────────────


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def find_sensitive_numbers(page):
    """
    Extracts CIN / Matricule Fiscal numbers dynamically.

    Only considers lines that explicitly contain a known label such as
    'Matricule Fiscal / CIN'. This avoids false positives on phone numbers,
    order numbers, etc., which live on different lines.
    """
    found = set()

    for line in page.get_text("text").splitlines():
        line_lower = line.lower()

        # Skip lines that do NOT carry a sensitive label
        if not any(label in line_lower for label in SENSITIVE_LABELS):
            continue

        # Extract Matricule Fiscal codes  (e.g. 1609221Y/A/M000)
        for m in MATRICULE_PATTERN.finditer(line):
            found.add(m.group())

        # Extract CIN numbers (7-8 pure digits) on the same labelled line
        for m in CIN_PATTERN.finditer(line):
            found.add(m.group())

    return found


def clean_pdf(input_path, output_path):
    """
    Removes from every page:
    - CIN / Matricule Fiscal numbers (detected dynamically via label context)
    - The Arabic contract section (عـقـد / تـوكيل and everything below)
    """
    doc = fitz.open(input_path)

    for page in doc:

        # 1. Detect & redact sensitive numbers
        sensitive_numbers = find_sensitive_numbers(page)
        for number in sensitive_numbers:
            for rect in page.search_for(number):
                page.add_redact_annot(rect, fill=(1, 1, 1))

        # 2. Detect Arabic contract header and wipe everything below it
        arabic_hits = (
            page.search_for("عـقـ") or
            page.search_for("عقد") or
            page.search_for("توكيل")
        )
        if arabic_hits:
            start_y = arabic_hits[0].y0 - 5
            cover_rect = fitz.Rect(0, start_y, page.rect.width, page.rect.height - 10)
            page.add_redact_annot(cover_rect, fill=(1, 1, 1))

        page.apply_redactions()

    doc.save(output_path)
    doc.close()


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/clean', methods=['POST'])
def clean():
    if 'file' not in request.files:
        return jsonify({'error': 'Aucun fichier envoyé'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Aucun fichier sélectionné'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Seuls les fichiers PDF sont acceptés'}), 400

    filename = secure_filename(file.filename)
    base_name = os.path.splitext(filename)[0]

    with tempfile.TemporaryDirectory() as tmpdir:
        input_path  = os.path.join(tmpdir, filename)
        output_path = os.path.join(tmpdir, f"{base_name}_clean.pdf")

        file.save(input_path)

        try:
            clean_pdf(input_path, output_path)
        except Exception as e:
            return jsonify({'error': f'Erreur lors du traitement : {str(e)}'}), 500

        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"{base_name}_clean.pdf",
            mimetype='application/pdf'
        )


if __name__ == '__main__':
    app.run(debug=True)
