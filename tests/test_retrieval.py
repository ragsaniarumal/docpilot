from docpilot.retrieval import LineRetriever
from docpilot.schema import OCRDocument,OCRLine

def test_line_retrieval():
    lines=[
      OCRLine("Customer: Mira Joshi",1,"a",(0,0,1,1),99),
      OCRLine("Shipping: $10.00",1,"b",(0,1,1,1),99)]
    doc=OCRDocument("x",[],lines)
    result=LineRetriever(doc).search("customer name",k=1)
    assert result[0]["line_id"]=="a"
