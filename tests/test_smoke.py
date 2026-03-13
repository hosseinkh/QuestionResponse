from agents.runner import run_agent

def test_smoke_agent():
    query ="what is the cause of shortage according to the document?"
    domain = "medical"
    print("from test smoke******************** ")
    answer = run_agent(query = query, domain = domain)
    assert answer is not None
    assert isinstance(answer, str)
    assert len(answer) > 0