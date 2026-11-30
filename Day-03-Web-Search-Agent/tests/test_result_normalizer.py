
import pytest

from src.search.result_normalizer import (
    SearchResultNormalizer,
    SearchResult,
)

def test_normalize_valid_search_result():

    response = {
        "results": [
            {
                "title": "Artificial Intelligence",
                "url": "https://www.ibm.com/ai",
                "content": "AI is transforming industries.",
                "score": 0.95,
            }
        ]
    }

    results = SearchResultNormalizer.normalize(response)

    assert len(results) == 1

    result = results[0]

    assert isinstance(result, SearchResult)
    assert result.title == "Artificial Intelligence"
    assert result.url == "https://www.ibm.com/ai"
    assert result.content == "AI is transforming industries."
    assert result.score == 0.95
    assert result.source == "ibm.com"

def test_normalize_multiple_results():

    response = {
        "results": [
            {
                "title": "Website One",
                "url": "https://example.com",
                "content": "Content one",
                "score": 0.9,
            },
            {
                "title": "Website Two",
                "url": "https://google.com",
                "content": "Content two",
                "score": 0.8,
            },
        ]
    }

    results = SearchResultNormalizer.normalize(response)

    assert len(results) == 2

def test_normalize_empty_response():

    response = {"results": []}

    results = SearchResultNormalizer.normalize(response)

    assert results == []

def test_normalize_skips_invalid_results():

    response = {
        "results": [
            {
                "title": "",
                "url": "https://example.com",
                "content": "Invalid title",
            },
            {
                "title": "Invalid URL",
                "url": "javascript:alert(1)",
                "content": "Invalid URL",
            },
            "not a dictionary",
        ]
    }

    results = SearchResultNormalizer.normalize(response)

    assert results == []

def test_normalize_missing_score():

    response = {
        "results": [
            {
                "title": "Example",
                "url": "https://example.com",
                "content": "Example content",
            }
        ]
    }

    results = SearchResultNormalizer.normalize(response)

    assert results[0].score is None

def test_normalize_invalid_response():

    with pytest.raises(ValueError):

        SearchResultNormalizer.normalize("invalid response")

def test_normalize_to_dictionary():

    response = {
        "results": [
            {
                "title": "Example",
                "url": "https://example.com",
                "content": "Example content",
                "score": 0.85,
            }
        ]
    }

    results = SearchResultNormalizer.normalize(response)

    result_dict = results[0].to_dict()

    assert isinstance(result_dict, dict)
    assert result_dict["title"] == "Example"
    assert result_dict["source"] == "example.com"