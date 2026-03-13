from agents.runner import router, agent_run
from agents.agent_state import AgentState

def test_router():
    state1 = AgentState(query="what is the reason of medication A to be in shortage?", domain="medical")
    state1 = router(state = state1, logger = None)
    state1 = agent_run(state = state1)
    
    state2 = AgentState(query="Based on documents, what is the reason of medication A to be in shortage?", domain="medical")
    state2 = router(state = state2, logger = None)
    state2 = agent_run(state = state2)
    
    assert state1['tool'] == "llm_only"
    assert state2['tool'] == "rag_llm"