"""Tests for the Scale Converter Textual application."""

import pytest
from textual.widgets import DataTable, Input, Label, Select, Static

from scale_converter.app import ScaleConverterApp


@pytest.mark.anyio
async def test_app_initial_state():
    """Verify default widget state on app mount."""
    app = ScaleConverterApp()
    async with app.run_test():
        scale_select = app.query_one("#scale_select", Select)
        from_select = app.query_one("#from_unit_select", Select)
        to_select = app.query_one("#to_unit_select", Select)
        value_input = app.query_one("#value_input", Input)
        custom_container = app.query_one("#custom_scale_container")
        summary_text = app.query_one("#summary_text", Static)
        table = app.query_one("#results_table", DataTable)

        assert scale_select.value == "HO"
        assert from_select.value == "meter"
        assert to_select.value == "millimeter"
        assert value_input.value == ""
        assert custom_container.display is False
        assert "Enter a value" in str(summary_text.render())
        assert table.row_count == 0


@pytest.mark.anyio
async def test_app_conversion_on_enter():
    """Verify converting 10 meters to mm in HO scale on Enter."""
    app = ScaleConverterApp()
    async with app.run_test() as pilot:
        value_input = app.query_one("#value_input", Input)
        value_input.value = "10"

        # Press enter while focused
        await pilot.press("enter")

        summary_text = app.query_one("#summary_text", Static)
        table = app.query_one("#results_table", DataTable)

        assert "10 meter ≈ 114.9425 millimeter" in str(summary_text.render())
        assert table.row_count == 1
        row = table.get_row_at(0)
        assert row[0] == "millimeter"
        assert row[1] == "114.9425 mm"


@pytest.mark.anyio
async def test_app_metric_to_imperial_additional_values():
    """Verify metric to inch conversion includes fractional inches and feet+inches."""
    app = ScaleConverterApp()
    async with app.run_test() as pilot:
        to_select = app.query_one("#to_unit_select", Select)
        to_select.value = "inch"

        value_input = app.query_one("#value_input", Input)
        value_input.value = "10"

        await pilot.press("enter")

        summary_text = app.query_one("#summary_text", Static)
        table = app.query_one("#results_table", DataTable)

        assert "10 meter ≈ 4.5253 inch" in str(summary_text.render())
        assert table.row_count == 3
        assert table.get_row_at(0)[0] == "inch"
        assert table.get_row_at(1)[0] == "fractional inches (round to 1/64)"
        assert table.get_row_at(2)[0] == "feet + inches"


@pytest.mark.anyio
async def test_app_custom_scale_toggle_and_validation():
    """Verify selecting custom scale shows custom input and validates 1:X format."""
    app = ScaleConverterApp()
    async with app.run_test() as pilot:
        scale_select = app.query_one("#scale_select", Select)
        custom_container = app.query_one("#custom_scale_container")
        custom_input = app.query_one("#custom_scale_input", Input)
        value_input = app.query_one("#value_input", Input)
        error_label = app.query_one("#error_message", Label)

        # Select custom scale
        scale_select.value = "custom"
        await pilot.pause()
        assert custom_container.display is True

        # Enter value and invalid custom scale format
        value_input.value = "10"
        custom_input.value = "72"  # Missing "1:"
        await pilot.press("enter")

        assert error_label.display is True
        assert "strict '1:X' format" in str(error_label.render())

        # Correct custom scale format
        custom_input.value = "1:72"
        await pilot.press("enter")

        assert error_label.display is False
        summary_text = app.query_one("#summary_text", Static)
        # 10 m / 72 = 0.138888 m = 138.8889 mm
        assert "10 meter ≈ 138.8889 millimeter" in str(summary_text.render())


@pytest.mark.anyio
async def test_app_invalid_value_error():
    """Verify error displayed when non-numeric or empty value is submitted."""
    app = ScaleConverterApp()
    async with app.run_test() as pilot:
        value_input = app.query_one("#value_input", Input)
        error_label = app.query_one("#error_message", Label)

        # Empty value
        value_input.value = ""
        await pilot.press("enter")
        assert error_label.display is True
        assert "Please enter a numeric value" in str(error_label.render())

        # Non-numeric value
        value_input.value = "not_a_number"
        await pilot.press("enter")
        assert error_label.display is True
        assert "Must be a valid number" in str(error_label.render())


@pytest.mark.anyio
async def test_app_custom_scale_toggle_back_and_empty():
    """Verify toggling custom scale to preset hides input and empty custom scale shows error."""
    app = ScaleConverterApp()
    async with app.run_test() as pilot:
        scale_select = app.query_one("#scale_select", Select)
        custom_container = app.query_one("#custom_scale_container")
        custom_input = app.query_one("#custom_scale_input", Input)
        value_input = app.query_one("#value_input", Input)
        error_label = app.query_one("#error_message", Label)

        # Switch to custom
        scale_select.value = "custom"
        await pilot.pause()
        assert custom_container.display is True

        # Leave custom scale empty and submit
        value_input.value = "5"
        custom_input.value = ""
        await pilot.press("enter")
        assert error_label.display is True
        assert "Please enter a custom scale" in str(error_label.render())

        # Switch back to preset
        scale_select.value = "HO"
        await pilot.pause()
        assert custom_container.display is False


def test_main_entrypoint(monkeypatch):
    """Verify main entry point initializes and runs app."""
    from scale_converter import __main__

    called = False

    def mock_run(self):
        nonlocal called
        called = True

    monkeypatch.setattr(ScaleConverterApp, "run", mock_run)
    __main__.main()
    assert called is True
