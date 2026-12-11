import pytest

from app.chunking import split_text


@pytest.fixture
def sample_text():
    return (
        "Python is a programming language. "
        "Python is used in machine learning. "
        "Python supports object-oriented programming."
    )

@pytest.fixture
def short_text():
    return "Python is a programming language."

def test_empty_text():
    assert split_text("") == []


def test_text_shorter_than_chunk_size(short_text):
    chunks = split_text(short_text, chunk_size=100, chunk_overlap=20)

    assert len(chunks) == 1
    assert chunks[0] == short_text


def test_multiple_sentences(sample_text):
    chunks = split_text(sample_text, chunk_size=100, chunk_overlap=40)

    assert len(chunks) > 1

    for chunk in chunks:
        assert chunk.endswith((".", "!", "?"))


def test_overlap():
    text = (
        "First sentence. "
        "Second sentence. "
        "Third sentence. "
        "Fourth sentence."
    )

    chunks = split_text(text, chunk_size=40, chunk_overlap=20)

    assert len(chunks) > 1
    assert chunks[0].split(". ")[-1] in chunks[1]


def test_long_sentence():
    text = "Python " * 30

    chunks = split_text(text, chunk_size=50, chunk_overlap=10)

    assert len(chunks) == 1
    assert chunks[0] == text.strip()


@pytest.mark.parametrize(
    "chunk_size, chunk_overlap",
    [
        (0, 0),
        (-10, 0),
        (100, -1),
        (100, 100),
        (50, 60),
    ]
)
def test_invalid_parameters(chunk_size, chunk_overlap):
    with pytest.raises(ValueError):
        split_text("Python is a programming language.", chunk_size, chunk_overlap)
