"""Automated documentation screenshot generator for openPypeline Studio.

Creates a temporary ``DemoProject`` populated with sample assets, shots,
components, versioned WIP files, playblasts, notes, and generated thumbnail
images, then captures cropped PNG screenshots into ``docs/_static/images/``.

Usage::

    PYTHONPATH=. /Applications/Autodesk/maya2027/Maya.app/Contents/bin/mayapy scripts/generate_doc_screenshots.py
"""

import json
import os
import sys
import tempfile
from typing import Any
from unittest import mock

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets  # type: ignore[no-redef]

from openpypeline.core.models import Tab
from openpypeline.ui.ops_main_controller import OpsMainController
from openpypeline.ui.ops_proj_dialog_controller import OpsProjDialogController
from openpypeline.ui.ops_settings_controller import (
    NamingPresetEditorDialog,
    OpsSettingsController,
)

OUTPUT_DIR = os.path.join("docs", "_static", "images")


def _write_thumbnail(filepath: str, title: str, accent_hex: str = "#3b6ea5") -> None:
    """Generate a clean 320x180 JPEG preview thumbnail on disk."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    image = QtGui.QImage(320, 180, QtGui.QImage.Format_RGB32)
    painter = QtGui.QPainter(image)

    gradient = QtGui.QLinearGradient(0, 0, 320, 180)
    gradient.setColorAt(0.0, QtGui.QColor("#23272e"))
    gradient.setColorAt(1.0, QtGui.QColor(accent_hex))
    painter.fillRect(0, 0, 320, 180, gradient)

    painter.setPen(QtGui.QColor("#e6edf3"))
    font = painter.font()
    font.setPointSize(13)
    font.setBold(True)
    painter.setFont(font)
    painter.drawText(
        QtCore.QRect(16, 16, 288, 148),
        QtCore.Qt.AlignCenter | QtCore.Qt.TextWordWrap,
        title,
    )
    painter.end()
    image.save(filepath, "JPG", 90)


def _write_notes(item_dir: str, note_text: str) -> None:
    """Write a sample ``notes/info.json`` file inside ``item_dir``."""
    notes_dir = os.path.join(item_dir, "notes")
    os.makedirs(notes_dir, exist_ok=True)
    with open(os.path.join(notes_dir, "info.json"), "w", encoding="utf-8") as fh:
        json.dump({"description": note_text}, fh, indent=2)


def _touch_file(filepath: str, content: bytes = b"// Maya ASCII 2027 scene\n") -> None:
    """Create parent directories and write placeholder bytes to ``filepath``."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as fh:
        fh.write(content)


def _seed_sample_project(project_root: str) -> None:
    """Populate ``project_root`` with sample assets, shots, WIPs, and thumbnails."""
    assets_root = os.path.join(project_root, "scenes", "assets")
    shots_root = os.path.join(project_root, "scenes")

    asset_specs = [
        (
            "character",
            "hermies",
            ["model", "rig", "surface"],
            "#3b6ea5",
            "Hero character rig v02 ready for layout and blocking.",
        ),
        (
            "prop",
            "sword",
            ["model", "texture"],
            "#4f7a5a",
            "Hero prop with parent constraint sockets on hilt.",
        ),
        (
            "environment",
            "canyon",
            ["layout", "light"],
            "#8a5a3c",
            "Exterior canyon set with proxy terrain for animation.",
        ),
    ]

    for asset_type, asset_name, components, color, note in asset_specs:
        asset_dir = os.path.join(assets_root, asset_type, asset_name)
        _write_thumbnail(
            os.path.join(asset_dir, "preview.jpg"),
            f"{asset_type.upper()}\n{asset_name}",
            color,
        )
        _write_notes(asset_dir, note)
        _touch_file(
            os.path.join(
                asset_dir, f"MP2601_{asset_type}_{asset_name}_MR.ma"
            )
        )

        for comp in components:
            comp_dir = os.path.join(asset_dir, "components", comp)
            task = comp[:4].upper()
            _write_thumbnail(
                os.path.join(comp_dir, "preview.jpg"),
                f"{asset_name} ({task})",
                color,
            )
            _write_notes(comp_dir, f"{comp.title()} task for {asset_name}.")
            for ver in (1, 2):
                _touch_file(
                    os.path.join(
                        comp_dir,
                        "wip",
                        f"MP2601_{asset_type}_{asset_name}_{task}_v{ver:02d}_ABA.ma",
                    )
                )

    shot_specs = [
        (
            "sq01",
            "shot01",
            ["layout", "anim", "light"],
            "#4c5c96",
            "Establishing dolly shot; secondary overlap approved in v02.",
            True,
        ),
        (
            "sq01",
            "shot02",
            ["layout", "anim"],
            "#5b4c8a",
            "Close-up dialogue reaction; awaiting facial pass.",
            False,
        ),
        (
            "sq02",
            "shot01",
            ["layout"],
            "#3c787e",
            "Sequence 02 camera blocking.",
            False,
        ),
    ]

    for seq, shot, components, color, note, has_pb in shot_specs:
        shot_dir = os.path.join(shots_root, seq, shot)
        _write_thumbnail(
            os.path.join(shot_dir, "preview.jpg"),
            f"{seq.upper()} / {shot.upper()}",
            color,
        )
        _write_notes(shot_dir, note)
        _touch_file(os.path.join(shot_dir, f"MP2601_{seq}_{shot}.ma"))

        for comp in components:
            comp_dir = os.path.join(shot_dir, "components", comp)
            task = comp[:4].upper()
            _write_thumbnail(
                os.path.join(comp_dir, "preview.jpg"),
                f"{seq}_{shot} [{task}]",
                color,
            )
            _write_notes(comp_dir, note)
            for ver in (1, 2):
                _touch_file(
                    os.path.join(
                        comp_dir,
                        "wip",
                        f"MP2601_{seq}_{shot}_{task}_v{ver:02d}_ABA.ma",
                    )
                )
            if has_pb and comp == "anim":
                _touch_file(
                    os.path.join(
                        comp_dir,
                        f"MP2601_{seq}_{shot}_{task}_v02_ABA.mp4",
                    ),
                    b"mock-mp4",
                )


def _select_main_ui_items(main_ctrl: OpsMainController) -> None:
    """Select first rows across Asset and Shot list widgets so previews populate."""
    view = main_ctrl.view
    for list_attr in (
        "ops_assetType_txtScrollList",
        "ops_asset_scrollList",
        "ops_componentScrollList",
        "ops_sequenceScrollList",
        "ops_shotScrollList",
        "ops_shotComponentScrollList",
    ):
        widget = getattr(view, list_attr, None)
        if widget is not None and widget.count() > 0:
            widget.setCurrentRow(0)
            QtWidgets.QApplication.processEvents()


def capture_widget(widget: QtWidgets.QWidget, filename: str) -> None:
    """Process pending layout events and save ``widget`` to ``OUTPUT_DIR/filename``."""
    widget.show()
    QtWidgets.QApplication.processEvents()
    pixmap = widget.grab()
    out_path = os.path.join(OUTPUT_DIR, filename)
    pixmap.save(out_path, "PNG")
    widget.close()
    print(f"Saved {out_path}")


def main() -> None:
    """Render all documentation screenshots into ``docs/_static/images/``."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)

    with tempfile.TemporaryDirectory() as tmp_dir:
        project_root = os.path.join(tmp_dir, "DemoProject").replace("\\", "/")
        _seed_sample_project(project_root)

        mock_prefs: dict[str, Any] = {
            "ops_projectFilePath": tmp_dir.replace("\\", "/"),
            "ops_currProjectName": "DemoProject",
            "ops_currProjectPath": project_root,
            "ops_libPath": f"{project_root}/scenes/assets",
            "ops_shotPath": f"{project_root}/scenes",
            "ops_scriptsPath": f"{project_root}/scripts",
            "ops_rendersPath": f"{project_root}/images/renders",
            "ops_particlesPath": f"{project_root}/particles",
            "ops_texturesPath": f"{project_root}/sourceimages",
            "ops_archivePath": f"{project_root}/archive",
            "ops_deletePath": f"{project_root}/deleted",
            "ops_wip": "wip",
            "ops_wipFormat": "ma",
            "ops_masterName": "master",
            "ops_masterFormat": "ma",
            "ops_project_code": "MP2601",
            "ops_naming_preset": "production",
            "ops_artistInitials": "ABA",
            "ops_reviewPlayerPath": "/Applications/OpenRV.app/Contents/MacOS/OpenRV",
            "ops_reviewPlayerReuseSession": True,
            "ops_currOpenTab": int(Tab.SHOT),
            "ops_currOpenLevel1": "sq01",
            "ops_currOpenLevel2": "shot01",
            "ops_currOpenLevel3": "anim",
            "ops_currOpenVersion": 2,
        }

        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                side_effect=lambda k, d=None: mock_prefs.get(k, d),
            ),
            mock.patch(
                "openpypeline.core.util.prefs.set_pref",
                side_effect=lambda k, v: mock_prefs.__setitem__(k, v),
            ),
        ):
            main_ctrl = OpsMainController()
            main_ctrl.view.show()
            QtWidgets.QApplication.processEvents()
            _select_main_ui_items(main_ctrl)
            capture_widget(main_ctrl.view, "main_ui.png")

            tabs = main_ctrl.view.findChild(QtWidgets.QTabWidget)
            if tabs is not None and tabs.count() >= 3:
                tabs.setCurrentIndex(1)
                _select_main_ui_items(main_ctrl)
                capture_widget(main_ctrl.view, "main_ui_assets.png")

                tabs.setCurrentIndex(2)
                _select_main_ui_items(main_ctrl)
                capture_widget(main_ctrl.view, "main_ui_shots.png")

            proj_ctrl = OpsProjDialogController()
            proj_ctrl.mode = 0
            proj_ctrl._populate_fields()
            proj_ctrl.view.proj_name_field.setText("DemoProject")
            proj_ctrl.view.proj_code_field.setText("MP2601")
            proj_ctrl._refresh_naming_preset_combo("production")
            proj_ctrl._on_naming_preset_changed()
            capture_widget(proj_ctrl.view, "create_project_naming.png")

            settings_ctrl = OpsSettingsController()
            settings_ctrl._populate_fields()
            capture_widget(settings_ctrl.view, "global_settings.png")

            preset_dialog = NamingPresetEditorDialog()
            capture_widget(preset_dialog, "naming_preset_builder.png")

    app.quit()


if __name__ == "__main__":
    main()
