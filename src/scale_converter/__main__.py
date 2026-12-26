"""CLI entry point for Scale Converter."""

import argparse
from typing import Optional, Sequence

from scale_converter import __version__
from scale_converter.app import ScaleConverterApp


def main(argv: Optional[Sequence[str]] = None) -> None:
    """Run the Scale Converter application."""
    parser = argparse.ArgumentParser(
        prog="scale-converter",
        description="A unit conversion TUI tool for scale modeling.",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.parse_args(argv)

    app = ScaleConverterApp()
    app.run()


if __name__ == "__main__":
    main()
