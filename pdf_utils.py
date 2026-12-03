import base64
import hashlib
import os
from tempfile import NamedTemporaryFile

import streamlit as st
from langchain_community.document_loaders import PyPDFLoader


@st.cache_data(show_spinner=False)
def encode_pdf_bytes(pdf_bytes):
    return base64.b64encode(pdf_bytes).decode("utf-8")


def display_pdf(file, col, page_number=1):
    file.seek(0)
    base64_pdf = encode_pdf_bytes(file.read())
    pdf_display = f"""
        <iframe
        src="data:application/pdf;base64,{base64_pdf}#page={max(page_number, 1)}"
        width="100%"
        height="700px"
        type="application/pdf">
        </iframe>
    """
    col.markdown(pdf_display, unsafe_allow_html=True)


def load_documents(pdf_docs, progress_callback=None):
    all_docs = []
    temp_paths = []
    total_docs = len(pdf_docs)

    try:
        for index, pdf_doc in enumerate(pdf_docs, start=1):
            pdf_bytes = pdf_doc.getvalue()
            file_size = len(pdf_bytes)
            if progress_callback:
                progress_callback(
                    stage="loading",
                    current=index,
                    total=total_docs,
                    file_name=pdf_doc.name,
                    file_size=file_size,
                )

            with NamedTemporaryFile(delete=False, suffix=".pdf") as temp:
                temp.write(pdf_bytes)
                temp_paths.append(temp.name)

            loader = PyPDFLoader(temp_paths[-1])
            docs = loader.load()
            page_count = len(docs)
            for doc in docs:
                doc.metadata["source_name"] = pdf_doc.name
                doc.metadata["source_page_count"] = page_count
                doc.metadata["source_file_size"] = file_size
            all_docs.extend(docs)
            if progress_callback:
                progress_callback(
                    stage="loaded",
                    current=index,
                    total=total_docs,
                    file_name=pdf_doc.name,
                    page_count=page_count,
                    file_size=file_size,
                )
    finally:
        for temp_path in temp_paths:
            try:
                os.remove(temp_path)
            except OSError:
                pass

    return all_docs


def build_document_set_id(pdf_docs, config_signature=None):
    digest = hashlib.sha256()

    for pdf_doc in pdf_docs:
        content = pdf_doc.getvalue()
        digest.update(pdf_doc.name.encode("utf-8"))
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(content)

    if config_signature:
        digest.update(repr(sorted(config_signature.items())).encode("utf-8"))

    return digest.hexdigest()
