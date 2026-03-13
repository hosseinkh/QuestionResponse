from loader.text_opts import divide_sentence, chunking, make_chunk
from contracts import DocumentText

def test_divide_sentence(documentText: DocumentText = DocumentText(text = "Hello! This is Hossein. How are you?", file_name = "dic1.pdf")):
    dict_list = divide_sentence(documentText)
    assert next(iter(dict_list)) == "dic1.pdf"
    assert dict_list["dic1.pdf"] == ["Hello!", "This is Hossein.", "How are you?"]
    
def test_chunking():
    #print("start test_chunking")
    documentDict = {"doc1.pdf": ["Hello!", "This is Hossein.", "How are you?"]}
    chunks = chunking(doc_sentence=documentDict, chunk_size=10, overlap_size=2)
    assert chunks["doc1.pdf"][0] == "Hello!"


def test_make_chunk():
    documentText = DocumentText(
        text="Hello! This is Hossein. How are you?",
        file_name="dic1.pdf"
    )
    chunk_type = make_chunk(documentText=documentText)

    assert isinstance(chunk_type, list)
    assert len(chunk_type) > 0
    assert isinstance(chunk_type[0].text, str)
        