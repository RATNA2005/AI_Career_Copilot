import fitz  # PyMuPDF

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extracts plain text from a PDF byte stream using PyMuPDF.
    """
    text = ""
    try:
        # Open the PDF using fitz from raw bytes
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text += page.get_text()
        doc.close()
    except Exception as e:
        text = f"Error parsing PDF: {str(e)}"
    return text
