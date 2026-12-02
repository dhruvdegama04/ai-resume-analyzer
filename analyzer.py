from pypdf import PdfReader

def read_pdf(path):
    text=""
    for page in PdfReader(path).pages:
        text +=page.extract_text()
    return text

job_keywords=["python","django","sql","html","css","git","java","api"]

resume = read_pdf("sample.pdf").lower()

found=[k for k in job_keywords if k in resume]
missing = [k for k in job_keywords if k not in resume]

print("Found :",found)
print("Missing :",missing)
print("Score :",len(found),"/",len(job_keywords))

