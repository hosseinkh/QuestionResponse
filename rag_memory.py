from typing import Optional,Dict,Any,List
import chromadb
import pathlib
import os
import shutil
from chromadb.utils import embedding_functions
import uuid
from contracts import Hit

embed = embedding_functions.DefaultEmbeddingFunction()
_client = None
_collection = None

base_folder = os.path.dirname(os.path.abspath(__file__))
_persist_path = os.path.join(base_folder,'RAG_MEMORY')
_active_persist_path = None
def init(persist_path: Optional[str] = None, collection_name : Optional[str] = None):
    global _client, _collection, _activa_persist_path
    p_path = _persist_path or persist_path
    _active_persist_path = p_path
    c_name = collection_name or 'rag_memeory'
    
    if _client is not None:
        return
    
    _client = chromadb.PersistentClient(
        path = p_path
    )
    
    _collection = _client.get_or_create_collection(
        name = c_name,
        metadata = {'hnsw:space': 'cosine'}
    )
    
def restore_memory():
    global _client, _collection,_active_persist_path
    
    _client = None
    _collection = None
    
    if _active_persist_path and os.path.exists(_active_persist_path):
        shutil.rmtree(_active_persist_path)
        
def _embed(text):
    text = [text]
    embedding_text = embed(text)[0]
    return embedding_text
    
def upsert_text(text: str, record_id: Optional[str]= None, metadata : Optional[Dict[str,Any]]=None) -> str:
    init()
    embed_text = _embed(text)
    
    doc_id = record_id or str(uuid.uuid4())
    
    _collection.upsert(
        ids = [doc_id],
        documents = [text],
        embeddings = [embed_text],
        metadatas = [metadata]
    )
    return doc_id


def similar(query:str, k:int = 3, where : Optional[Dict[str, Any]]=None) -> List[Hit]:
    query_embed = _embed(query)
    results = _collection.query(
        query_embeddings = [query_embed],
        n_results = k,
        where = where,
        include = ['documents','distances','metadatas']    
    )
    
    ids = results.get(ids,[[]])
    documents = results.get(documents,[[]])
    distances = results.get(distances,[[]])
    metadatas = results.get(metadatas,[[]])
    
    hits = []
    for i in range(len(ids)):
        similarity = 1-distances[i]
        hits.append(Hit(
            id = ids[i],
            document = documents[i],
            distance = distances[i],
            metadata = metadatas[i],
            )
        )
        
    hits.sort(key = lambda h: h.similarity, reverse = True)
    
    return hits
    

    
