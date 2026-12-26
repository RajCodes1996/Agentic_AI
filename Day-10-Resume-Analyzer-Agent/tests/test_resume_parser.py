
import io
import fitz
import pytest

from src.services.resume_parser import ResumeParser


def create_test_pdf(text="John Doe Resume"):

    document = fitz.open()
    page = document.new_page()
    page.insert_text((50, 50), text)

    pdf_bytes = document.tobytes()
    document.close()

    return io.BytesIO(pdf_bytes)


def test_extract_text_success():

    parser = ResumeParser()
    pdf_file = create_test_pdf("John Doe Python Developer")

    result = parser.extract_text(pdf_file)

    assert "John Doe" in result
    assert "Python Developer" in result


def test_extract_text_no_file():

    parser = ResumeParser()

    with pytest.raises(ValueError, match="No resume file provided"):
        parser.extract_text(None)



def test_extract_text_empty_pdf():

    parser = ResumeParser()

    document = fitz.open()
    document.new_page()

    pdf_bytes = document.tobytes()
    document.close()

    pdf_file = io.BytesIO(pdf_bytes)

    with pytest.raises(ValueError, match="No readable text"):
        parser.extract_text(pdf_file)


def test_extract_text_invalid_pdf():

    parser = ResumeParser()
    invalid_file = io.BytesIO(b"This is not a PDF")

    with pytest.raises(ValueError, match="Unable to process PDF"):
        parser.extract_text(invalid_file)


def test_extract_text_scanned_pdf_without_text():

    parser = ResumeParser()
    document = fitz.open()
    document.new_page()

    pdf_bytes = document.tobytes()
    document.close()

    pdf_file = io.BytesIO(pdf_bytes)

    with pytest.raises(ValueError, match="No readable text"):
        parser.extract_text(pdf_file)
