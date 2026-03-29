import streamlit as st
import pytesseract
from pdf2image import convert_from_bytes
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT
import io
import time

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="OCR • Tekstherkenning",
    page_icon="🔍",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* Dark canvas */
.stApp {
    background-color: #0f1117;
    color: #e8e8e8;
}

/* Header strip */
.ocr-header {
    background: linear-gradient(135deg, #1a1f2e 0%, #0f1117 100%);
    border: 1px solid #2a3040;
    border-left: 4px solid #4f8ef7;
    border-radius: 6px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
}
.ocr-header h1 {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.8rem;
    font-weight: 600;
    color: #ffffff;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.02em;
}
.ocr-header p {
    color: #7a8499;
    font-size: 0.9rem;
    margin: 0;
    font-weight: 300;
}

/* Upload zone */
.upload-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #4f8ef7;
    margin-bottom: 0.4rem;
    display: block;
}

/* File uploader restyling */
[data-testid="stFileUploader"] {
    background: #1a1f2e;
    border: 1.5px dashed #2a3040;
    border-radius: 8px;
    padding: 0.5rem;
    transition: border-color 0.2s;
}
[data-testid="stFileUploader"]:hover {
    border-color: #4f8ef7;
}

/* Status / info cards */
.info-card {
    background: #1a1f2e;
    border: 1px solid #2a3040;
    border-radius: 6px;
    padding: 1rem 1.25rem;
    margin: 0.75rem 0;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    color: #7a8499;
}
.info-card span { color: #e8e8e8; }

/* Progress bar */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #4f8ef7, #7ab4ff);
    border-radius: 4px;
}

/* Preview box */
.preview-box {
    background: #1a1f2e;
    border: 1px solid #2a3040;
    border-radius: 6px;
    padding: 1.25rem 1.5rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.7;
    color: #c8d0e0;
    max-height: 320px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}

/* Success banner */
.success-banner {
    background: linear-gradient(135deg, #0d2137 0%, #0a1a2e 100%);
    border: 1px solid #1e4a7a;
    border-left: 4px solid #4f8ef7;
    border-radius: 6px;
    padding: 1rem 1.5rem;
    margin: 1rem 0;
    color: #7ab4ff;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
}

/* Section divider */
.section-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #3d4a60;
    margin: 1.5rem 0 0.5rem 0;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #2a3040;
}

/* Download button */
[data-testid="stDownloadButton"] button {
    background: #4f8ef7 !important;
    color: #ffffff !important;
    border: none !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    border-radius: 6px !important;
    padding: 0.55rem 1.5rem !important;
    transition: background 0.2s !important;
}
[data-testid="stDownloadButton"] button:hover {
    background: #3a7be0 !important;
}

/* Metric */
.stat-row {
    display: flex;
    gap: 1rem;
    margin: 0.5rem 0;
}
.stat-box {
    flex: 1;
    background: #1a1f2e;
    border: 1px solid #2a3040;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    text-align: center;
}
.stat-box .val {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.3rem;
    font-weight: 600;
    color: #4f8ef7;
}
.stat-box .lbl {
    font-size: 0.72rem;
    color: #7a8499;
    margin-top: 0.2rem;
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="ocr-header">
    <h1>🔍 OCR Tekstherkenning</h1>
    <p>Upload een ingescande PDF → ontvang een doorzoekbare tekst-PDF in het Nederlands</p>
</div>
""", unsafe_allow_html=True)


# ── Helper: OCR verwerking ────────────────────────────────────────────────────
def run_ocr(pdf_bytes: bytes) -> tuple[list[str], int]:
    """Converts PDF pages to images and runs Tesseract OCR (Dutch)."""
    images = convert_from_bytes(pdf_bytes, dpi=300)
    page_texts = []
    for img in images:
        text = pytesseract.image_to_string(img, lang="nld")
        page_texts.append(text)
    word_count = sum(len(t.split()) for t in page_texts)
    return page_texts, word_count


def build_output_pdf(page_texts: list[str], source_filename: str) -> bytes:
    """Builds a clean, readable PDF from OCR text using ReportLab."""
    buf = io.BytesIO()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    styles = getSampleStyleSheet()

    style_body = ParagraphStyle(
        "body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#1a1a1a"),
        spaceAfter=6,
    )

    style_page_header = ParagraphStyle(
        "page_header",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        textColor=colors.HexColor("#888888"),
        spaceAfter=4,
        spaceBefore=16,
    )

    style_title = ParagraphStyle(
        "title",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=colors.HexColor("#1a1a1a"),
        spaceAfter=6,
        spaceBefore=0,
    )

    story = []

    # Title
    safe_name = source_filename.replace("<", "&lt;").replace(">", "&gt;")
    story.append(Paragraph(f"OCR-uitvoer: {safe_name}", style_title))
    story.append(Spacer(1, 0.3 * cm))

    for i, text in enumerate(page_texts, start=1):
        story.append(Paragraph(f"— Pagina {i} —", style_page_header))

        lines = text.splitlines()
        para_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped:
                para_lines.append(stripped)
            else:
                if para_lines:
                    combined = " ".join(para_lines)
                    # Escape XML-special chars for ReportLab
                    combined = (combined
                                .replace("&", "&amp;")
                                .replace("<", "&lt;")
                                .replace(">", "&gt;"))
                    story.append(Paragraph(combined, style_body))
                    para_lines = []
        if para_lines:
            combined = " ".join(para_lines)
            combined = (combined
                        .replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;"))
            story.append(Paragraph(combined, style_body))

        story.append(Spacer(1, 0.4 * cm))

    doc.build(story)
    return buf.getvalue()


# ── Upload ────────────────────────────────────────────────────────────────────
st.markdown('<span class="upload-label">Ingescande PDF</span>', unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    label="upload",
    type=["pdf"],
    label_visibility="collapsed",
    help="Ondersteund formaat: PDF (maximaal 200 MB)",
)

if uploaded_file is not None:
    pdf_bytes = uploaded_file.read()
    file_size_kb = len(pdf_bytes) / 1024

    st.markdown(f"""
    <div class="info-card">
        📄 Bestand: <span>{uploaded_file.name}</span> &nbsp;|&nbsp;
        Grootte: <span>{file_size_kb:.1f} KB</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Verwerken ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">Verwerking</div>', unsafe_allow_html=True)

    progress_bar = st.progress(0, text="Gereed om te starten…")
    status_text = st.empty()

    with st.spinner(""):
        t_start = time.time()

        progress_bar.progress(10, text="PDF omzetten naar afbeeldingen…")
        status_text.empty()

        try:
            page_texts, word_count = run_ocr(pdf_bytes)
            n_pages = len(page_texts)

            progress_bar.progress(75, text=f"{n_pages} pagina{'s' if n_pages != 1 else ''} herkend — PDF opbouwen…")

            output_pdf = build_output_pdf(page_texts, uploaded_file.name)
            elapsed = time.time() - t_start

            progress_bar.progress(100, text="Klaar ✓")

        except Exception as e:
            st.error(f"**Fout tijdens verwerking:** {e}")
            st.stop()

    # ── Statistieken ───────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-box"><div class="val">{n_pages}</div><div class="lbl">pagina's</div></div>
        <div class="stat-box"><div class="val">{word_count:,}</div><div class="lbl">woorden</div></div>
        <div class="stat-box"><div class="val">{elapsed:.1f}s</div><div class="lbl">verwerkingstijd</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tekstpreview ───────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">Tekstpreview (eerste pagina)</div>', unsafe_allow_html=True)
    preview = page_texts[0][:1200] if page_texts else "(geen tekst herkend)"
    st.markdown(f'<div class="preview-box">{preview}{"…" if len(page_texts[0]) > 1200 else ""}</div>',
                unsafe_allow_html=True)

    # ── Download ───────────────────────────────────────────────────────────────
    st.markdown('<div class="section-label">Download</div>', unsafe_allow_html=True)

    out_filename = uploaded_file.name.replace(".pdf", "_ocr.pdf")
    st.download_button(
        label="⬇  Download tekst-PDF",
        data=output_pdf,
        file_name=out_filename,
        mime="application/pdf",
    )

    st.markdown(f"""
    <div class="success-banner">
        ✓ OCR voltooid · {n_pages} pagina('s) · {word_count:,} woorden herkend ·
        Uitvoer: <span style="color:#ffffff">{out_filename}</span>
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="info-card" style="color:#3d4a60; text-align:center; padding: 2rem;">
        Upload een ingescande PDF om te beginnen
    </div>
    """, unsafe_allow_html=True)
