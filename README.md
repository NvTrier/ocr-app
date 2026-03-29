# OCR Tekstherkenning

Streamlit-app voor OCR van ingescande PDF-documenten, geoptimaliseerd voor Nederlands.

## Functionaliteit

- Upload een ingescande PDF
- Automatische tekstherkenning via Tesseract OCR (taal: Nederlands)
- Download het resultaat als nette tekst-PDF
- Statistieken: pagina's, woordtelling, verwerkingstijd
- Preview van herkende tekst (eerste pagina)

## Lokaal draaien

### Vereisten

Installeer systeem-afhankelijkheden:

```bash
# Ubuntu / Debian
sudo apt-get install tesseract-ocr tesseract-ocr-nld poppler-utils

# macOS (via Homebrew)
brew install tesseract tesseract-lang poppler
```

Installeer Python-packages:

```bash
pip install -r requirements.txt
```

Start de app:

```bash
streamlit run app.py
```

## Deployment op Streamlit Cloud

1. Push deze repository naar GitHub
2. Ga naar [share.streamlit.io](https://share.streamlit.io)
3. Koppel je GitHub-repo
4. Stel `app.py` in als hoofdbestand
5. Deploy — Streamlit Cloud leest automatisch `packages.txt` (Tesseract + Poppler) en `requirements.txt`

## Bestandsstructuur

```
ocr-app/
├── app.py            # Hoofdapplicatie
├── requirements.txt  # Python-dependencies
├── packages.txt      # Systeempakketten (Streamlit Cloud)
└── README.md
```

## Technische stack

| Component | Pakket |
|-----------|--------|
| Web UI | `streamlit` |
| PDF → afbeelding | `pdf2image` + Poppler |
| OCR | `pytesseract` + Tesseract (`nld`) |
| Output PDF | `reportlab` |
