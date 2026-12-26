
import fitz


class ResumeParser:

    def extract_text(self, pdf_file):

        if pdf_file is None:
            raise ValueError("No resume file provided.")

        try:
            document = fitz.open(stream=pdf_file.read(), filetype="pdf")

            if len(document) == 0:
                raise ValueError("The uploaded PDF is empty.")

            extracted_text = []

            for page in document:
                extracted_text.append(page.get_text())

            document.close()

            text = "\n".join(extracted_text).strip()

            if not text:
                raise ValueError("No readable text found in the PDF.")

            return text

        except ValueError:
            raise

        except Exception as error:
            raise ValueError(f"Unable to process PDF: {error}") from error