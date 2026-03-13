import re
from typing import Dict, List
from contracts import DocumentText, Chunk
from loader.read_file import folder_parser
import uuid

def divide_sentence(document: DocumentText, logger = None) -> Dict[str, List[str]]:
    text = document.text
    sentences = re.split(r'(?<=[.!?])\s+', text)
    #print("from divide_sentence", sentences)
    return {document.file_name: sentences}
    

def chunking(doc_sentence:Dict[str,List[str]], chunk_size:int = 10, overlap_size:int = 1)->Dict[str,List[str]]:
    filename = next(iter(doc_sentence))
    sentences = doc_sentence[filename]

    chunks = []
    current_chunk = []
    current_chunk_size = 0

    for sentence in sentences:
        sentence_length = len(sentence)

        if current_chunk and (current_chunk_size + sentence_length > chunk_size):
            chunk_str = "\n".join(current_chunk)
            chunks.append(chunk_str)

            if overlap_size > 0:
                current_chunk = current_chunk[-overlap_size:]
            else:
                current_chunk = []

            current_chunk_size = sum(len(s) for s in current_chunk)

        current_chunk.append(sentence)
        current_chunk_size += sentence_length

    if current_chunk:
        chunk_str = "\n".join(current_chunk)
        chunks.append(chunk_str)

    return {filename: chunks}
                
            
        
    
    
def make_chunk(documentText: DocumentText, source:str = "Resources", logger = None)-> List[Chunk]:
    dict_sentences = divide_sentence(documentText)
    dict_chunks = chunking(dict_sentences)
    file_name = next(iter(dict_chunks))
    chunks = dict_chunks[file_name]
    chunk_list =[]
    for chunk in chunks:
        chunk_list.append(Chunk(
            chunk_id = f"chunk_{id}_{file_name}",
            text = chunk,
            file_name = file_name,
            source = source,
            )
        )
        
    return chunk_list

    


        
        
        