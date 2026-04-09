from docpilot.fields import extract_fields,best_field
from docpilot.schema import OCRDocument,OCRLine

def doc():
    lines=[
      OCRLine("Invoice Number: INV-42",1,"P1:L1",(0,0,1,1),99),
      OCRLine("Customer: Mira Joshi",1,"P1:L2",(0,0,1,1),99),
      OCRLine("Subtotal: $100.00",1,"P1:L3",(0,0,1,1),99)]
    return OCRDocument("x",[],lines)

def test_extract_and_match():
    fields=extract_fields(doc())
    field,score=best_field("What is the customer name?",fields)
    assert field.label=="Customer"
    assert field.value=="Mira Joshi"
    assert score>0.1
