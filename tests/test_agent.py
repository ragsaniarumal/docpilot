from docpilot.agent import DocPilotAgent
from docpilot.schema import OCRDocument,OCRLine

def make_doc():
    texts=[
      "Invoice Number: INV-42",
      "Customer: Mira Joshi",
      "Subtotal: $100.00",
      "Shipping: $10.00",
      "Tax: $8.00",
      "Total: $118.00",
      "Item 1: Product-A - $40.00",
      "Item 2: Product-B - $60.00",
    ]
    lines=[OCRLine(t,1,f"P1:L{i}",(0,i,1,1),99) for i,t in enumerate(texts,1)]
    return OCRDocument("x",[],lines)

def test_lookup_and_arithmetic_and_count():
    agent=DocPilotAgent(make_doc())
    assert agent.answer("What is the invoice number?").answer=="INV-42"
    assert agent.answer("What is the subtotal plus shipping?").answer=="110"
    assert agent.answer("How much larger is the total than the subtotal?").answer=="18"
    assert agent.answer("How many items are listed?").answer=="2"

def test_missing_field_abstains():
    agent=DocPilotAgent(make_doc())
    result=agent.answer("What is the discount code?")
    assert result.abstained is True
    assert result.answer=="<ABSTAIN>"
