"""
Tests - JSON Parsing Utilities
"""
import pytest

from app.utils.json_utils import (
    extract_json_block,
    from_json_string,
    safe_parse_json,
    to_json_string,
)


class TestExtractJsonBlock:
    def test_extracts_from_json_fence(self):
        text = '```json\n{"key": "value"}\n```'
        result = extract_json_block(text)
        assert result == '{"key": "value"}'

    def test_extracts_from_plain_fence(self):
        text = '```\n{"key": "value"}\n```'
        result = extract_json_block(text)
        assert result == '{"key": "value"}'

    def test_extracts_raw_json_object(self):
        text = 'Here is the result: {"key": "value"} done.'
        result = extract_json_block(text)
        assert '{"key": "value"}' in result

    def test_returns_text_unchanged_if_no_json(self):
        text = "No JSON here"
        result = extract_json_block(text)
        assert result == "No JSON here"


class TestSafeParseJson:
    def test_parses_valid_json(self):
        result = safe_parse_json('{"name": "Alice", "age": 30}')
        assert result == {"name": "Alice", "age": 30}

    def test_parses_json_with_markdown_fence(self):
        text = '```json\n{"status": "ok"}\n```'
        result = safe_parse_json(text)
        assert result == {"status": "ok"}

    def test_returns_none_for_invalid_json(self):
        result = safe_parse_json("this is not json")
        assert result is None

    def test_returns_none_for_empty_string(self):
        result = safe_parse_json("")
        assert result is None

    def test_handles_trailing_commas(self):
        text = '{"a": 1, "b": 2,}'
        result = safe_parse_json(text)
        assert result is not None
        assert result["a"] == 1

    def test_parses_nested_json(self):
        text = '{"phases": [{"phase_number": 1, "title": "Basics"}]}'
        result = safe_parse_json(text)
        assert result is not None
        assert result["phases"][0]["title"] == "Basics"


class TestJsonRoundTrip:
    def test_to_and_from_json_string(self):
        data = {"goal": "Learn Python", "days": 90, "active": True}
        serialized = to_json_string(data)
        deserialized = from_json_string(serialized)
        assert deserialized == data

    def test_from_json_string_returns_none_on_invalid(self):
        result = from_json_string("not valid json")
        assert result is None

    def test_from_json_string_returns_none_for_empty(self):
        result = from_json_string("")
        assert result is None
