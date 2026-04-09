from docpilot.metrics import anls_single

def test_anls_case_insensitive():
    assert anls_single("Mumbai",["mumbai"])==1.0
def test_anls_rejects_distant_answer():
    assert anls_single("abc",["xyz"])==0.0
