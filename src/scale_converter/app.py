"""Textual user interface application for Scale Converter."""

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Footer, Header, Input, Label, Select, Static

from scale_converter.converter import convert, parse_custom_scale
from scale_converter.units import ORDERED_UNITS, SCALE_PRESETS, ScalePreset

CSS_PATH = Path(__file__).parent / "tui.tcss"


class ScaleConverterApp(App):
    """Textual TUI for scale model unit conversion."""

    TITLE = "Scale Converter"
    CSS_PATH = CSS_PATH

    BINDINGS = [
        Binding("enter", "convert", "Convert", show=True),
        Binding("ctrl+m", "convert", "Convert", show=False),
        Binding("ctrl+j", "convert", "Convert", show=False),
        Binding("super+enter", "convert", "Convert", show=False),
        Binding("q", "quit", "Quit", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._presets_by_id: dict[str, ScalePreset] = {p.id: p for p in SCALE_PRESETS}

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with Vertical(id="main_container"):
            # Row 1: Scale selection (Preset dropdown + optional custom edit line)
            with Horizontal(classes="horizontal-fields form-row", id="scale_row"):
                with Vertical(classes="field-container", id="scale_preset_container"):
                    yield Label("Scale", classes="field-label")
                    yield Select(
                        [(p.label, p.id) for p in SCALE_PRESETS],
                        value="HO",
                        allow_blank=False,
                        id="scale_select",
                    )
                with Vertical(classes="field-container", id="custom_scale_container"):
                    yield Label("Custom Scale (1:X)", classes="field-label")
                    yield Input(
                        placeholder="e.g. 1:72",
                        id="custom_scale_input",
                    )

            # Row 2: From Unit and To Unit combo boxes
            with Horizontal(classes="horizontal-fields form-row", id="units_row"):
                with Vertical(classes="field-container", id="from_unit_container"):
                    yield Label("From Unit", classes="field-label")
                    yield Select(
                        [(u, u) for u in ORDERED_UNITS],
                        value="meter",
                        allow_blank=False,
                        id="from_unit_select",
                    )
                with Vertical(classes="field-container", id="to_unit_container"):
                    yield Label("To Unit", classes="field-label")
                    yield Select(
                        [(u, u) for u in ORDERED_UNITS],
                        value="millimeter",
                        allow_blank=False,
                        id="to_unit_select",
                    )

            # Row 3: Value to convert edit line
            with Vertical(classes="form-row", id="value_row"):
                with Vertical(classes="field-container", id="value_container"):
                    yield Label("Value to convert", classes="field-label")
                    yield Input(
                        placeholder="Enter prototype length (e.g. 10.5)",
                        id="value_input",
                    )

            # Frame around summary and table-like output
            with Vertical(id="results_frame"):
                yield Label("", id="error_message")
                yield Static(
                    "Enter a value and press Enter to convert",
                    id="summary_text",
                )
                yield DataTable(id="results_table")

        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one("#results_table", DataTable)
        table.cursor_type = "none"
        table.show_header = True
        table.zebra_stripes = True
        table.add_columns("Output Unit / Breakdown", "Value")

        # Focus value input by default for quick typing
        self.query_one("#value_input", Input).focus()

    def on_select_changed(self, event: Select.Changed) -> None:
        if event.select.id == "scale_select":
            custom_container = self.query_one("#custom_scale_container", Vertical)
            if event.value == "custom":
                custom_container.display = True
                self.query_one("#custom_scale_input", Input).focus()
            else:
                custom_container.display = False

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.action_convert()

    def _show_error(self, message: str) -> None:
        error_label = self.query_one("#error_message", Label)
        error_label.update(message)
        error_label.display = True

        summary_text = self.query_one("#summary_text", Static)
        summary_text.display = False

        table = self.query_one("#results_table", DataTable)
        table.display = False

    def _clear_error(self) -> None:
        error_label = self.query_one("#error_message", Label)
        error_label.display = False

        summary_text = self.query_one("#summary_text", Static)
        summary_text.display = True

        table = self.query_one("#results_table", DataTable)
        table.display = True

    def action_convert(self) -> None:
        """Perform conversion and update results frame."""
        value_input = self.query_one("#value_input", Input)
        raw_value = value_input.value.strip()

        if not raw_value:
            self._show_error("Please enter a numeric value to convert.")
            return

        try:
            value = float(raw_value)
        except ValueError:
            self._show_error(f"Invalid value: '{raw_value}'. Must be a valid number.")
            return

        scale_select = self.query_one("#scale_select", Select)
        selected_scale_id = str(scale_select.value)

        if selected_scale_id == "custom":
            custom_input = self.query_one("#custom_scale_input", Input)
            raw_scale = custom_input.value.strip()
            if not raw_scale:
                self._show_error(
                    "Please enter a custom scale in strict '1:X' format (e.g. '1:72')."
                )
                return
            try:
                scale_ratio = parse_custom_scale(raw_scale)
                scale_label = f"Custom (1:{scale_ratio:g})"
            except ValueError as err:
                self._show_error(str(err))
                return
        else:
            preset = self._presets_by_id.get(selected_scale_id)
            if not preset or preset.ratio is None:
                self._show_error("Please select a valid scale.")
                return
            scale_ratio = preset.ratio
            scale_label = preset.label

        from_select = self.query_one("#from_unit_select", Select)
        to_select = self.query_one("#to_unit_select", Select)

        from_unit = str(from_select.value)
        to_unit = str(to_select.value)

        try:
            result = convert(
                value=value,
                from_unit_name=from_unit,
                to_unit_name=to_unit,
                scale_ratio=scale_ratio,
                scale_label=scale_label,
            )
        except ValueError as err:
            self._show_error(str(err))
            return

        self._clear_error()

        # Update summary line (<input> <input unit> ≈ <output> <output unit>)
        summary_text = self.query_one("#summary_text", Static)
        summary_text.update(result.summary_line)

        # Update table output
        table = self.query_one("#results_table", DataTable)
        table.clear(columns=True)
        table.add_columns("Output Unit / Breakdown", "Value")
        for row in result.table_rows:
            table.add_row(row.label, row.value)
