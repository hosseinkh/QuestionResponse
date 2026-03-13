from loader.read_file import folder_parser
from loader.text_opts import make_chunk
from rag_memory import upsert_text

def ingest_from_folder_to_rag(folder_dir:str = "Resources", logger = None):
    list_doc_text = folder_parser(path = folder_dir)
    counter = 0
    for doc_text in list_doc_text:
        chunks_list = make_chunk(doc_text)
        for chunk in chunks_list:
            text = chunk.text
            chunk_id = str(chunk.chunk_id)
            metadata = {'file_name': chunk.file_name, 'source':chunk.source}
            record_id = upsert_text(text = text, record_id = chunk_id, metadata = metadata)
            counter = counter + 1
            print(f"the chunk is stocked in RAG with id {record_id}")
    return counter
            
        