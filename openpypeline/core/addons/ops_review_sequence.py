"""Sequence Dailies Review add-on for openPypeline Studio.

Collects the latest playblasts across all shots in a sequence in editorial order and launches them together in Open RV / Autodesk RV (or the operating system's default media player when no review player is configured).

:File: ops_review_sequence.py
:License: Apache License 2.0 (Apache-2.0)
"""

import logging
from typing import Any

def _get_qtwidgets() -> Any:
    """Lazily import ``QtWidgets`` from PySide6 or PySide2 when UI dialogs are needed."""
    try:
        from PySide6 import QtWidgets

        return QtWidgets
    except ImportError:
        from PySide2 import QtWidgets  # type: ignore[no-redef]

        return QtWidgets

from openpypeline.core import ops_info
from openpypeline.core.models import ItemContext, Level, Tab
from openpypeline.core.util import prefs, review_player

#: Module logger for sequence dailies playback.
logger = logging.getLogger("openPypeline.addons.review_sequence")

#: Display label shown in the Tools -> Core Add-ons menu.
ADDON_NAME: str = "Sequence Dailies Review"

#: Enable automatic discovery in the Add-ons menu.
ADDON_ENABLED: bool = True

#: Hover tooltip and status bar description for the menu action.
ADDON_TOOLTIP: str = (
    "Load all available shot playblasts in the selected sequence into Open RV."
)


def _resolve_target_sequence(sequences: list[str]) -> str:
    """Return the active sequence selection or prompt the user to choose one.

    Uses the sequence currently selected in the Shot Browser when available; otherwise prompts with a dropdown list when multiple sequences exist.

    :param sequences: Sorted list of sequence names in the active project.
    :returns: Selected sequence name, or an empty string if canceled.
    """

    current_ctx = ops_info.get_current_context(Tab.SHOT, Level.TYPE_OR_SEQUENCE)
    if current_ctx.level1 and current_ctx.level1 in sequences:
        return current_ctx.level1

    if len(sequences) == 1:
        return sequences[0]

    QtWidgets = _get_qtwidgets()
    selected, ok = QtWidgets.QInputDialog.getItem(
        None,
        ADDON_NAME,
        "Select a sequence for dailies review:",
        sequences,
        0,
        False,
    )
    return selected if ok and selected else ""


def collect_sequence_playblasts(sequence: str) -> tuple[list[str], list[str]]:
    """Gather ordered playblast paths for all shots in ``sequence``.

    Iterates through shots in sorted editorial order and resolves each shot's newest playblast movie or image sequence via :func:`~openpypeline.core.ops_info.get_playblast_file`.

    :param sequence: Sequence directory name under the active project's shot root.
    :returns: Two-tuple ``(playblasts, missing_shots)`` containing the ordered list of existing playblast paths/masks and a list of shot names that had no playblast on disk.
    """
    shots = sorted(ops_info.get_children(ItemContext(Tab.SHOT, sequence)))
    playblasts: list[str] = []
    missing_shots: list[str] = []

    for shot in shots:
        shot_ctx = ItemContext(Tab.SHOT, sequence, shot)
        pb_path = ops_info.get_playblast_file(shot_ctx)
        if pb_path:
            playblasts.append(pb_path)
        else:
            missing_shots.append(shot)

    return playblasts, missing_shots


def run() -> None:
    """Launch Open RV / Review Player with all playblasts in a sequence."""

    QtWidgets = _get_qtwidgets()
    if not prefs.get_pref("ops_currProjectName", ""):
        QtWidgets.QMessageBox.warning(
            None,
            ADDON_NAME,
            "No project is currently active. Select a project first.",
        )
        return

    sequences = sorted(ops_info.get_children(ItemContext(Tab.SHOT)))
    if not sequences:
        QtWidgets.QMessageBox.information(
            None,
            ADDON_NAME,
            "No sequences were found in the active project.",
        )
        return

    sequence = _resolve_target_sequence(sequences)
    if not sequence:
        return

    playblasts, missing_shots = collect_sequence_playblasts(sequence)
    if not playblasts:
        QtWidgets.QMessageBox.information(
            None,
            ADDON_NAME,
            f"No playblasts were found for any shots in sequence '{sequence}'.",
        )
        return

    if missing_shots:
        logger.info(
            "Sequence '%s': launching %d playblast(s); skipped %d shot(s) without playblasts (%s).",
            sequence,
            len(playblasts),
            len(missing_shots),
            ", ".join(missing_shots),
        )

    if not review_player.launch_review_player(playblasts):
        QtWidgets.QMessageBox.warning(
            None,
            ADDON_NAME,
            f"Could not launch the review player for sequence '{sequence}'.",
        )
