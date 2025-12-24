from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from drot.ui.window import DrotWindow


def main() -> None:
    parser = argparse.ArgumentParser(description="Drot sketchpad.")
    parser.add_argument(
        "--save-bundle",
        dest="save_bundle",
        help="Save Groggy bundle on close (path).",
    )
    args = parser.parse_args()

    app = QApplication(sys.argv)
    window = DrotWindow(save_bundle_path=args.save_bundle)
    window.resize(900, 700)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
