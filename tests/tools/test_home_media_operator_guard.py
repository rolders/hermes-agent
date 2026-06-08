"""Regression tests for the home-media operator-mode tool guard."""

import json
from unittest.mock import patch

import model_tools


HOME_MEDIA_HOME = "/home/harold/.hermes/profiles/home-media"
DEFAULT_HOME = "/home/harold/.hermes"


def _call(tool_name, args):
    return json.loads(model_tools.handle_function_call(tool_name, args))


def test_home_media_blocks_search_files_tool_drift():
    with patch.dict("os.environ", {"HERMES_HOME": HOME_MEDIA_HOME}, clear=False):
        result = _call("search_files", {"pattern": "home-media", "target": "content"})

    assert "error" in result
    assert "home-media operator guard" in result["error"]
    assert "run_home_media.sh" in result["error"]


def test_home_media_blocks_ad_hoc_terminal_debug_commands():
    with patch.dict("os.environ", {"HERMES_HOME": HOME_MEDIA_HOME}, clear=False):
        result = _call("terminal", {"command": "grep -R manual_review_required ."})

    assert "error" in result
    assert "terminal commands" in result["error"]


def test_home_media_allows_run_home_media_terminal_workflow():
    with patch.dict("os.environ", {"HERMES_HOME": HOME_MEDIA_HOME}, clear=False):
        assert model_tools._home_media_tool_block_message(
            "terminal",
            {"command": "cd /home/harold/.hermes/profiles/home-media/skills/local-skills/home-media && ./run_home_media.sh book-add '9780593977057' --format epub"},
        ) is None


def test_default_profile_not_affected_by_home_media_operator_guard():
    with patch.dict("os.environ", {"HERMES_HOME": DEFAULT_HOME}, clear=False):
        assert model_tools._home_media_tool_block_message(
            "search_files",
            {"pattern": "home-media", "target": "content"},
        ) is None


def test_explicit_dev_override_allows_debug_tools_inside_home_media_profile():
    with patch.dict(
        "os.environ",
        {"HERMES_HOME": HOME_MEDIA_HOME, "HERMES_HOME_MEDIA_DEV_TOOLS": "1"},
        clear=False,
    ):
        assert model_tools._home_media_tool_block_message(
            "read_file",
            {"path": "/home/harold/.hermes/profiles/home-media/agent-SYSTEM.md"},
        ) is None
