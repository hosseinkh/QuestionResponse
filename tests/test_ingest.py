from loader.ingest import ingest_from_folder_to_rag
from reasoner import similarity_check

def test_ingest():
    folder_dir = "tests/test_data"
    stored = ingest_from_folder_to_rag(folder_dir = folder_dir)
    assert stored >= 1
    
def test_similarity_check():
    query = "what is the reason of medication X being in shortage"
    hits = similarity_check(query = query)
    assert len(hits)>=1
    

    