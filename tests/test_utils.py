"""Tests for tools/utils/ — get_datetime, calculator, json_tool."""

import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from tools.utils.datetime_tool import get_datetime
from tools.utils.calculator import calculator
from tools.utils.json_tool import json_tool


# ── get_datetime ───────────────────────────────────────────

class TestGetDatetime:
    def test_utc(self):
        result = get_datetime.invoke({"timezone_name": "UTC"})
        today = datetime.now(ZoneInfo("UTC")).strftime("%Y-%m-%d")
        assert today in result
        assert "UTC" in result

    def test_specific_timezone(self):
        result = get_datetime.invoke({"timezone_name": "America/Sao_Paulo"})
        assert "Sao_Paulo" in result
        assert "Date" in result

    def test_offset_days(self):
        result = get_datetime.invoke({"timezone_name": "UTC", "offset_days": 1})
        from datetime import timedelta
        tomorrow = (datetime.now(ZoneInfo("UTC")) + timedelta(days=1)).strftime("%Y-%m-%d")
        assert tomorrow in result

    def test_negative_offset(self):
        result = get_datetime.invoke({"timezone_name": "UTC", "offset_days": -1})
        from datetime import timedelta
        yesterday = (datetime.now(ZoneInfo("UTC")) - timedelta(days=1)).strftime("%Y-%m-%d")
        assert yesterday in result

    def test_invalid_timezone(self):
        result = get_datetime.invoke({"timezone_name": "Fake/Timezone"})
        assert "Error" in result


# ── calculator ─────────────────────────────────────────────

class TestCalculator:
    def test_basic_arithmetic(self):
        result = calculator.invoke({"expression": "2 + 3"})
        assert "5" in result

    def test_power(self):
        result = calculator.invoke({"expression": "2**10"})
        assert "1024" in result

    def test_sqrt(self):
        result = calculator.invoke({"expression": "sqrt(144)"})
        assert "12" in result

    def test_pi(self):
        result = calculator.invoke({"expression": "round(pi, 4)"})
        assert "3.1416" in result

    def test_complex_expression(self):
        result = calculator.invoke({"expression": "sqrt(144) + 2**10"})
        assert "1036" in result

    def test_division_by_zero(self):
        result = calculator.invoke({"expression": "1/0"})
        assert "Error" in result

    def test_rejects_imports(self):
        result = calculator.invoke({"expression": "__import__('os')"})
        assert "Error" in result

    def test_negative_number(self):
        result = calculator.invoke({"expression": "-5 + 3"})
        assert "-2" in result

    def test_floor_division(self):
        result = calculator.invoke({"expression": "7 // 2"})
        assert "3" in result

    def test_modulo(self):
        result = calculator.invoke({"expression": "10 % 3"})
        assert "1" in result

    def test_nested_functions(self):
        result = calculator.invoke({"expression": "round(sqrt(2), 3)"})
        assert "1.414" in result


# ── json_tool ──────────────────────────────────────────────

class TestJsonTool:
    def test_format(self):
        raw = '{"a":1,"b":2}'
        result = json_tool.invoke({"input_data": raw, "action": "format"})
        assert '"a": 1' in result
        assert "json" in result  # code block marker

    def test_validate_valid(self):
        result = json_tool.invoke({"input_data": '{"ok": true}', "action": "validate"})
        assert "Valid" in result

    def test_validate_invalid(self):
        result = json_tool.invoke({"input_data": "{bad json", "action": "validate"})
        assert "Invalid" in result

    def test_query_simple(self):
        raw = '{"name": "Renan", "age": 30}'
        result = json_tool.invoke({"input_data": raw, "action": "query", "query": "name"})
        assert "Renan" in result

    def test_query_nested(self):
        raw = '{"data": {"items": [{"id": 1}, {"id": 2}]}}'
        result = json_tool.invoke({"input_data": raw, "action": "query", "query": "data.items.1.id"})
        assert "2" in result

    def test_query_returns_object(self):
        raw = '{"nested": {"a": 1, "b": 2}}'
        result = json_tool.invoke({"input_data": raw, "action": "query", "query": "nested"})
        assert '"a": 1' in result

    def test_query_missing_key(self):
        raw = '{"a": 1}'
        result = json_tool.invoke({"input_data": raw, "action": "query", "query": "b"})
        assert "Error" in result

    def test_from_file(self, sample_json_file):
        result = json_tool.invoke({"input_data": sample_json_file, "action": "format"})
        assert "Renan" in result

    def test_query_from_file(self, sample_json_file):
        result = json_tool.invoke({"input_data": sample_json_file, "action": "query", "query": "nested.key"})
        assert "value" in result

    def test_unknown_action(self):
        result = json_tool.invoke({"input_data": '{}', "action": "explode"})
        assert "Error" in result

    def test_query_without_path(self):
        result = json_tool.invoke({"input_data": '{"a":1}', "action": "query"})
        assert "Error" in result
