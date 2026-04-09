from docpilot.router import route_question

def test_router():
    assert route_question("What is the invoice number?")=="lookup"
    assert route_question("How many items are listed?")=="count"
    assert route_question("What is the subtotal plus shipping?")=="addition"
    assert route_question("How much larger is total than subtotal?")=="difference"
    assert route_question("What percentage of total is shipping?")=="percentage"
