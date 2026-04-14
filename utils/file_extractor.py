import io
import fitz
import docx
import openpyxl
import pytesseract
from PIL import Image

def extract_text(file_bytes: bytes, filename: str) -> str:
    ext = filename.lower().split(".")[-1]

    if ext == "pdf":
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)

    elif ext == "docx":
        d = docx.Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in d.paragraphs if p.text.strip())

    elif ext in ["xlsx", "xls"]:
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        text = []
        for sheet in wb.sheetnames:
            ws = wb[sheet]
            for row in ws.iter_rows(values_only=True):
                row_text = " | ".join(str(c) for c in row if c is not None)
                if row_text:
                    text.append(row_text)
        return "\n".join(text)

    elif ext in ["png", "jpg", "jpeg", "webp"]:
        img = Image.open(io.BytesIO(file_bytes))
        return pytesseract.image_to_string(img)

    elif ext == "txt":
        return file_bytes.decode("utf-8", errors="ignore")

    else:
        return "Unsupported file type."