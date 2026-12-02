from pypdf import PdfReader

def read_pdf(path):
    reader=PdfReader(path)
    text=""
    for page in reader.pages:
        text += page.extract_text() or ""
        return text

print(read_pdf("sample.pdf"))