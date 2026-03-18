import ollama
import time
from typing import List
from contracts import Hit
from rag_memory import similar
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from observability.metrics import LLM_CALL_NUM,LLM_RESPONSE_TIME_S,TOTAL_NUM_TOKEN,PROMPT_TOKEN_COUNT,RESPONSE_TOKEN_COUNT
from api.config import (
    MODEL,
    CAUSES_BY_DOMAIN,
    LLM_TIMEOUT_S
)



CAUSES_BY_DOMAIN = CAUSES_BY_DOMAIN

def _get_domain_causes(domain:str):
    return CAUSES_BY_DOMAIN.get(domain)

def llm_answer(prompt:str, domain:str,logger = None) -> str:
    def _call():
        system_message = (
            f"You are an expert in {domain}, answer carefully and clearly only based on the provided domain."
        )
        response = ollama.chat(
            model = MODEL,
            messages = [
                {"role":"system", "content":system_message},
                {"role":"user", "content" : prompt}
            ],
            options = {"num_predict": 100, "temprature": 0.0}
        )
        
        return response['message']['content']
    
    with ThreadPoolExecutor(max_workers= 1) as executer:
        future = executer.submit(_call)
        try:
            import tiktoken
            encoder = tiktoken.get_encoding("cl100k_base")
            prompt_token = len(encoder.encode(prompt)) 
            start = time.perf_counter()
            out = future.result(timeout= LLM_TIMEOUT_S)
            duration_ms = int((time.perf_counter()-start))
            out_token = len(encoder.encode(out))
            LLM_CALL_NUM.inc()
            LLM_RESPONSE_TIME_S.labels(provider = f"Ollama {MODEL}").observe(duration_ms/1000)
            PROMPT_TOKEN_COUNT.labels(provider=f"Ollama{MODEL}").inc(prompt_token)
            RESPONSE_TOKEN_COUNT.labels(provider=f"Ollama{MODEL}").inc(out_token)
            TOTAL_NUM_TOKEN.labels(provider= f"Ollama{MODEL}").inc(prompt_token+out_token)
            logger.info("llm_answer.success call", extra = {
                "prompt":prompt,
                "provider":f"Ollama {MODEL}",
                "prompt_token_count":prompt_token,
                "response_token_count":out_token,
                "duration_ms": duration_ms,
            })
            return out
        except TimeoutError as e:
            raise TimeoutError(e)
        

def similarity_check(query:str, logger = None) -> List[Hit]:
    query = query.strip()
    hits = similar(query = query)
    return hits

def make_blocks(hits: List[Hit], logger = None) -> str:
    blocks =[]
    if not hits:
        return ""
    for hit in hits:
        block = f"The id of the chunk is {hit.id},the text is {hit.document}, and it is similar to the query by {hit.similarity} score"
        blocks.append(block)
    return "\n".join(blocks)

def make_prompt(query:str, block:str, domain:str ,logger = None)-> str:
    possible_causes = "|".join(_get_domain_causes(domain))
    prompt = f""" The question is {query}, give an answer based on the following context: {block}
your answer should Only follow a specific json format that is provided below:
{{
  "cause": "<{possible_causes}>",
  "confidence": <a number between 0 and 1>
  "source" : "<the relevant file name indicated in the content>"
}}
Do not add any extra text to that.
"""
    #print ("from prompt: ", prompt)
    return prompt
        