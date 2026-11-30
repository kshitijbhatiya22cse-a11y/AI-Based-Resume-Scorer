import os
import pytest
from app.extract import extract_text

SAMPLE = "data/samples/Sample RESUME for project.pdf"


def test_missing_file_raises():
    # call extract_text with a fake path inside "with pytest.raises(FileNotFoundError):"
    with pytest.raises(FileNotFoundError):
        extract_text("fake/path.pdf")


def test_wrong_format_raises(tmp_path):
    # 1. create a .txt file inside tmp_path (tmp_path / "notes.txt", then .write_text("hello"))
    # 2. call extract_text(str(that file)) inside "with pytest.raises(ValueError):"
   fake = tmp_path / "notes.txt"      # a path inside the temp folder
   fake.write_text("hello")
   with pytest.raises(ValueError):
    extract_text(str(fake))


@pytest.mark.skipif(not os.path.exists(SAMPLE), reason="sample resume not available")
def test_valid_pdf_returns_text():
    # call extract_text(SAMPLE)
    # assert the result is a str and its length is greater than 0
     result = extract_text(SAMPLE)       # run the function on the real PDF
     assert isinstance(result, str)      # it returned a string
     assert len(result) > 0              # and the string isn't empty

