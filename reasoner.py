import ollama
from typing import List
from contracts import Hit
from rag_memory import similar

CAUSES_BY_DOMAIN = {
    "medical": ["Manufacturing", "DemandSpike", "Quality", "Logistics", "Unknown"],
    "legislative": ["Compliance", "Interpretation", "ProceduralGap", "Conflict", "Unknown"],
    "technical": ["CodeBug", "Configuration", "Infrastructure", "Dependency", "Unknown"],
}

def _get_domain_causes(domain:str):
    return CAUSES_BY_DOMAIN.get(domain)

def llm_answer(prompt:str, domain:str,logger = None) -> str:
    system_message = (
        f"You are an expert in {domain}, answer carefully and clearly only based on the provided domain."
    )
    response = ollama.chat(
        model = "qwen2.5:1.5b-instruct",
        messages = [
            {"role":"system", "context":system_message},
            {"role":"user", "context" : prompt}
        ],
        options = {"num_predict": 100, "temprature": 0.0}
    )
    
    return response['message']['content']

def similarity_check(query:str, logger = None) -> List[Hit]:
    query = query.strip()
    hits = similar(query = query)
    return hits

def make_blocks(hits: List[Hit], logger = None) -> str:
    blocks =[]
    for hit in hits:
        block = f"The id of the chunk is {hit.id},the text is {hit.document}, and it is similar to the query by {hit.similarity} score"
        blocks.append(block)
    return "\n".join(blocks)

def make_prompt(query:str, block:str, domain:str ,logger = None)-> str:
    possible_causes = "|".join(_get_domain_causes(domain))
    return f""" The question is {query}, give an answer based on the following context: {block}
your answer should Only follow a specific json format that is provided below:
{{
  "cause": "<{possible_causes}>",
  "confidence": <a number between 0 and 1>
  "source" : "<the relevant file name indicated in the content>"
}}
Do not add any extra text to that.
"""
        