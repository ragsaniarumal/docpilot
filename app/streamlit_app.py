from pathlib import Path
import tempfile

import streamlit as st

from docpilot.agent import DocPilotAgent
from docpilot.ocr import build_document

st.set_page_config(page_title="DocPilot", layout="wide")
st.title("DocPilot")
st.caption("Question-directed tool use over document images")

uploaded = st.file_uploader(
    "Upload a document image",
    type=["png", "jpg", "jpeg", "tif", "tiff"],
)

if uploaded is None:
    st.info("Upload a document image to begin.")
    st.stop()

suffix = Path(uploaded.name).suffix or ".png"
with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as f:
    f.write(uploaded.getbuffer())
    image_path = f.name

left, right = st.columns([1, 1])

with left:
    st.image(uploaded, use_container_width=True)

with right:
    with st.spinner("Running OCR..."):
        document = build_document(
            [image_path],
            document_id=uploaded.name,
        )

    st.metric("OCR lines", len(document.lines))
    question = st.text_input(
        "Ask a question",
        "What is the invoice number?",
    )

    if question:
        agent = DocPilotAgent(document)
        result = agent.answer(question)

        st.subheader("Answer")
        st.write(result.answer)
        st.caption(
            f"intent={result.intent} · confidence={result.confidence:.2f}"
        )

        st.subheader("Evidence")
        st.write(result.evidence)

        with st.expander("Tool trace"):
            for step in result.trace:
                st.write(step.tool)
                st.json(
                    {
                        "input": step.input,
                        "output": step.output,
                    }
                )

        with st.expander("OCR text"):
            for line in document.lines:
                st.write(
                    f"{line.line_id} · {line.confidence:.0f}: {line.text}"
                )
