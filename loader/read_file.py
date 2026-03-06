from typing import List
from pathlib import Path
from pypdf import PdfReader
from docx import Document
from contracts import DocumentText

def _read_docx(path:Path, logger=None) -> str:
    document = Document(str(path))
    context = []
    for paragraph in document.paragraphs:
        text = paragraph.text
        text = text.strip()
        context.append(text)
    return '/n'.join(context)

def _read_pdf(path:Path, logger = None)->str:
    reader = PdfReader(str(path))
    context = []
    for page in reader.pages:
        text = page.extract_text() or ""
        text = text.strip()
        context.append(text)
    return "/n".join(context)

def folder_parser(path : str="Resources") -> List[DocumentText]:
    path_obj = Path(path)
    if not path_obj.exists():
        return []
    extracted_docs:List[DocumentText] = []
    for dir in path_obj.iterdir():
        if not dir.is_file():
            continue
        if dir.name.startswith('~$'):
            continue
        
        if dir.name.endswith('.docx'):
            text = _read_docx(dir)
        elif dir.name.endswith('.pdf'):
            text = _read_pdf(dir)
        else:
            print("file type is not supported")
        text = text.strip()
        if not text:
            continue    
        
        
        extracted_docs.append(DocumentText(
            text = text,
            file_name = dir.name))
    
    return extracted_docs
        
        
    