"""Shared host-agnostic controller for Global Preferences and Settings.

Mediates between :class:`~openpypeline.ui.ops_settings_gui.OpsSettingsGUI` and
:mod:`~openpypeline.core.util.prefs` to load, validate, and persist global
localization formats, default WIP/master tokens, production tracking
credentials, external review player settings, artist initials, and shared
naming presets in ``openpypeline_naming.json``.

:File: ops_settings_controller.py
:Original Framework: openPipeline by Kickstand
:License: Apache License 2.0 (Apache-2.0)
"""

from __future__ import annotations

import re
from typing import Any

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets  # type: ignore[no-redef]

from openpypeline.core.localization import localization
from openpypeline.core.models import ItemContext, Tab
from openpypeline.core.util import naming, prefs, review_player
from openpypeline.ui import ops_ui_wrappers as opsUIWrappers
from openpypeline.ui import ui_objects as UIObjects
from openpypeline.ui.ops_settings_gui import OpsSettingsGUI

_DATE_FORMATS: tuple[str, ...] = ("%m/%d/%Y", "%d/%m/%Y", "%Y-%m-%d")
_TIME_FORMATS: tuple[str, ...] = ("%I:%M:%S %p", "%H:%M:%S")
_TRACKER_TYPES: tuple[str, ...] = ("none", "shotgrid")


class OpsSettingsController(QtCore.QObject):
    """Controls Global Settings behavior and preference persistence.

    :ivar UIObjects: Shared :class:`~openpypeline.ui.ui_objects.WindowManager`
        singleton reference.
    :vartype UIObjects: openpypeline.ui.ui_objects.WindowManager
    :ivar view: Settings window widget managed by this controller.
    :vartype view: openpypeline.ui.ops_settings_gui.OpsSettingsGUI
    """

    def __init__(self) -> None:
        """Initialize the settings view and connect UI signals."""
        super().__init__()
        self.UIObjects = UIObjects.UIObjects()
        self.view: OpsSettingsGUI = self._create_view()
        self._connect_signals()

    def _create_view(self) -> OpsSettingsGUI:
        """Instantiate and return the settings view widget.

        :returns: Settings window view instance.
        """
        return OpsSettingsGUI()

    def showWindow(self) -> None:
        """Populate preference fields and display the settings window."""
        self._populate_fields()
        self.view.show()

    def _connect_signals(self) -> None:
        """Connect UI buttons and input fields to controller handlers."""
        self.view.browse_review_player_btn.clicked.connect(
            self.on_browse_review_player
        )
        self.view.detect_review_player_btn.clicked.connect(
            self.on_detect_review_player
        )
        self.view.manage_presets_btn.clicked.connect(
            self.on_manage_naming_presets
        )
        self.view.artist_initials_field.textEdited.connect(
            self._sanitize_initials
        )
        self.view.save_btn.clicked.connect(self.on_save)
        self.view.cancel_btn.clicked.connect(self.view.close)

    def _populate_fields(self) -> None:
        """Populate all settings widgets from stored user preferences."""
        date_fmt = prefs.get_pref("ops_dateFormat", "%m/%d/%Y")
        if date_fmt in _DATE_FORMATS:
            self.view.date_format_combo.setCurrentIndex(
                _DATE_FORMATS.index(date_fmt)
            )

        time_fmt = prefs.get_pref("ops_timeFormat", "%H:%M:%S")
        if time_fmt in _TIME_FORMATS:
            self.view.time_format_combo.setCurrentIndex(
                _TIME_FORMATS.index(time_fmt)
            )

        self.view.wip_name_field.setText(prefs.get_pref("ops_wip", "wip"))
        self.view.master_name_field.setText(
            prefs.get_pref("ops_masterName", "master")
        )

        default_fmt = prefs.get_pref("ops_wipFormat", "ma")
        fmt_idx = self.view.file_format_combo.findText(default_fmt)
        if fmt_idx >= 0:
            self.view.file_format_combo.setCurrentIndex(fmt_idx)

        tracker_type = str(prefs.get_pref("ops_trackerType", "none") or "none").lower()
        if tracker_type in _TRACKER_TYPES:
            self.view.tracker_type_combo.setCurrentIndex(
                _TRACKER_TYPES.index(tracker_type)
            )
        self.view.tracker_url_field.setText(prefs.get_pref("ops_trackerUrl", ""))
        self.view.tracker_user_field.setText(
            prefs.get_pref("ops_trackerUser", "")
        )
        self.view.tracker_key_field.setText(prefs.get_pref("ops_trackerKey", ""))

        self.view.review_player_field.setText(
            prefs.get_pref("ops_reviewPlayerPath", "")
        )
        self.view.reuse_rv_session_chk.setChecked(
            bool(prefs.get_pref("ops_reviewPlayerReuseSession", False))
        )
        self.view.artist_initials_field.setText(
            prefs.get_pref("ops_artistInitials", "")
        )

    def _sanitize_initials(self, text: str) -> None:
        """Restrict ``artist_initials_field`` to uppercase alphanumeric characters.

        :param text: Current text emitted by ``artist_initials_field.textEdited``.
        """
        cleaned = re.sub(r"[^A-Za-z0-9]", "", text).upper()[:4]
        if cleaned != text:
            self.view.artist_initials_field.blockSignals(True)
            self.view.artist_initials_field.setText(cleaned)
            self.view.artist_initials_field.blockSignals(False)

    def on_browse_review_player(self, *args: Any) -> None:
        """Open a file dialog to choose an Open RV or Autodesk RV executable.

        :param args: Optional variadic arguments passed by Qt signals (ignored).
        """
        del args
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self.view,
            "Select Open RV / RV Executable",
            self.view.review_player_field.text().strip(),
        )
        if path:
            self.view.review_player_field.setText(path.replace("\\", "/"))

    def on_detect_review_player(self, *args: Any) -> None:
        """Populate :attr:`view.review_player_field` by scanning for an RV binary.

        :param args: Optional variadic arguments passed by Qt signals (ignored).
        """
        del args
        detected = review_player.detect_rv_executable()
        if detected:
            self.view.review_player_field.setText(detected)
        else:
            QtWidgets.QMessageBox.information(
                self.view,
                "Review Player Not Found",
                "Could not find Open RV or RV on your PATH or in /Applications.\n"
                "Use Browse... to select the executable manually, or leave blank to use your OS default player.",
            )

    def on_manage_naming_presets(self, *args: Any) -> None:
        """Open the visual Naming Preset Builder dialog for ``openpypeline_naming.json``.

        :param args: Optional variadic arguments passed by Qt signals (ignored).
        """
        del args
        if not naming.get_naming_presets_file():
            QtWidgets.QMessageBox.warning(
                self.view,
                "Project Registry Unset",
                "Set your Project File Location first before managing shared naming presets.",
            )
            return
        dialog = NamingPresetEditorDialog(parent=self.view)
        dialog.exec()

    def on_save(self, *args: Any) -> None:
        """Persist all modified settings to user preferences and close the window.

        :param args: Optional variadic arguments passed by Qt signals (ignored).
        """
        del args
        date_idx = self.view.date_format_combo.currentIndex()
        if 0 <= date_idx < len(_DATE_FORMATS):
            prefs.set_pref("ops_dateFormat", _DATE_FORMATS[date_idx])

        time_idx = self.view.time_format_combo.currentIndex()
        if 0 <= time_idx < len(_TIME_FORMATS):
            prefs.set_pref("ops_timeFormat", _TIME_FORMATS[time_idx])

        wip_name = self.view.wip_name_field.text().strip() or "wip"
        master_name = self.view.master_name_field.text().strip() or "master"
        default_fmt = self.view.file_format_combo.currentText().strip() or "ma"
        prefs.set_pref("ops_wip", wip_name)
        prefs.set_pref("ops_masterName", master_name)
        prefs.set_pref("ops_wipFormat", default_fmt)
        prefs.set_pref("ops_masterFormat", default_fmt)

        tracker_idx = self.view.tracker_type_combo.currentIndex()
        if 0 <= tracker_idx < len(_TRACKER_TYPES):
            prefs.set_pref("ops_trackerType", _TRACKER_TYPES[tracker_idx])
        prefs.set_pref("ops_trackerUrl", self.view.tracker_url_field.text().strip())
        prefs.set_pref("ops_trackerUser", self.view.tracker_user_field.text().strip())
        prefs.set_pref("ops_trackerKey", self.view.tracker_key_field.text().strip())

        prefs.set_pref(
            "ops_reviewPlayerPath",
            self.view.review_player_field.text().strip().replace("\\", "/"),
        )
        prefs.set_pref(
            "ops_reviewPlayerReuseSession",
            self.view.reuse_rv_session_chk.isChecked(),
        )
        prefs.set_pref(
            "ops_artistInitials",
            re.sub(
                r"[^A-Za-z0-9]", "", self.view.artist_initials_field.text()
            ).upper()[:4],
        )

        self.view.close()
        opsUIWrappers.refresh_ui()


class NamingPresetEditorDialog(QtWidgets.QDialog):
    """Visual editor for creating, modifying, and deleting presets in ``openpypeline_naming.json``."""

    def __init__(self, parent: QtWidgets.QWidget | None = None) -> None:
        """Initialize the preset selector, template fields, token buttons, and live preview.

        :param parent: Optional parent widget.
        """
        super().__init__(parent=parent)
        self.setWindowTitle(
            localization.get_string("win_manageNamingPresets", "Manage Naming Presets")
        )
        self.setMinimumSize(560, 460)

        naming.load_custom_naming_presets(force=True)
        self._presets: dict[str, dict[str, str]] = naming.read_custom_naming_presets()
        self._active_field: QtWidgets.QLineEdit | None = None

        self._build_ui()
        self._refresh_combo()

    def _build_ui(self) -> None:
        """Construct the dialog layout and connect signals."""
        layout = QtWidgets.QVBoxLayout(self)

        # Top preset selector + New / Delete buttons
        top_row = QtWidgets.QHBoxLayout()
        self.preset_combo = QtWidgets.QComboBox()
        self.new_btn = QtWidgets.QPushButton("New Preset...")
        self.delete_btn = QtWidgets.QPushButton("Delete")
        top_row.addWidget(QtWidgets.QLabel("Preset:"))
        top_row.addWidget(self.preset_combo, 1)
        top_row.addWidget(self.new_btn)
        top_row.addWidget(self.delete_btn)
        layout.addLayout(top_row)

        # Clickable token insertion bar
        token_row = QtWidgets.QHBoxLayout()
        token_row.addWidget(QtWidgets.QLabel("Insert Token:"))
        for token in (
            "{project}",
            "{seq}",
            "{shot}",
            "{type}",
            "{asset}",
            "{task}",
            "v{version:02d}",
            "{initials}",
        ):
            btn = QtWidgets.QPushButton(token)
            btn.setMaximumWidth(86)
            btn.clicked.connect(lambda _c=False, t=token: self._insert_token(t))
            token_row.addWidget(btn)
        layout.addLayout(token_row)

        # Template fields
        form = QtWidgets.QFormLayout()
        form.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)

        self.label_field = QtWidgets.QLineEdit()
        self.shot_wip_field = QtWidgets.QLineEdit()
        self.shot_master_field = QtWidgets.QLineEdit()
        self.asset_wip_field = QtWidgets.QLineEdit()
        self.asset_master_field = QtWidgets.QLineEdit()
        self.playblast_field = QtWidgets.QLineEdit()

        self._template_fields = (
            self.shot_wip_field,
            self.shot_master_field,
            self.asset_wip_field,
            self.asset_master_field,
            self.playblast_field,
        )
        for field in self._template_fields:
            field.installEventFilter(self)
            field.textChanged.connect(self._update_preview)

        form.addRow("Display Label:", self.label_field)
        form.addRow("Shot WIP:", self.shot_wip_field)
        form.addRow("Shot Master:", self.shot_master_field)
        form.addRow("Asset WIP:", self.asset_wip_field)
        form.addRow("Asset Master:", self.asset_master_field)
        form.addRow("Playblast:", self.playblast_field)
        layout.addLayout(form)

        # Live preview
        self.preview_label = QtWidgets.QLabel("")
        self.preview_label.setWordWrap(True)
        self.preview_label.setStyleSheet(
            "color: #a8c7fa; font-family: monospace; font-size: 11px; padding: 6px;"
        )
        layout.addWidget(self.preview_label)

        # Save / Close buttons
        btn_row = QtWidgets.QHBoxLayout()
        self.save_btn = QtWidgets.QPushButton("Save Preset")
        self.close_btn = QtWidgets.QPushButton("Close")
        btn_row.addStretch()
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.close_btn)
        layout.addLayout(btn_row)

        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.new_btn.clicked.connect(self._on_new_preset)
        self.delete_btn.clicked.connect(self._on_delete_preset)
        self.save_btn.clicked.connect(self._on_save_preset)
        self.close_btn.clicked.connect(self.accept)

    def eventFilter(self, watched: QtCore.QObject, event: QtCore.QEvent) -> bool:
        """Track whichever template ``QLineEdit`` last received focus for token insertion.

        :param watched: Object receiving the Qt event.
        :param event: Qt event instance.
        :returns: Result from the parent class ``eventFilter``.
        """
        if event.type() == QtCore.QEvent.FocusIn and watched in self._template_fields:
            self._active_field = watched  # type: ignore[assignment]
        return super().eventFilter(watched, event)

    def _insert_token(self, token: str) -> None:
        """Insert ``token`` at the cursor position of the focused template field.

        :param token: Placeholder string to insert.
        """
        target = self._active_field or self.shot_wip_field
        if target.isReadOnly():
            return
        target.insert(token)
        target.setFocus()

    def _refresh_combo(self, select_key: str = "") -> None:
        """Populate the preset dropdown with built-in and custom JSON presets.

        :param select_key: Optional preset key to select after repopulating.
        """
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        target_idx = 0
        all_keys = [*naming.BUILTIN_PRESET_KEYS, *sorted(self._presets.keys())]
        for idx, key in enumerate(all_keys):
            spec = (
                naming.NAMING_PRESETS[key]
                if key in naming.BUILTIN_PRESET_KEYS
                else self._presets[key]
            )
            suffix = " (Built-in)" if key in naming.BUILTIN_PRESET_KEYS else ""
            self.preset_combo.addItem(f"{spec.get('label', key.title())}{suffix}", key)
            if key == select_key:
                target_idx = idx
        self.preset_combo.setCurrentIndex(target_idx)
        self.preset_combo.blockSignals(False)
        self._on_preset_selected()

    def _on_preset_selected(self) -> None:
        """Load the selected preset into the form and toggle read-only for built-ins."""
        key = self.preset_combo.currentData() or "classic"
        is_builtin = key in naming.BUILTIN_PRESET_KEYS
        spec = (
            naming.NAMING_PRESETS[key]
            if is_builtin
            else self._presets.get(key, naming.NAMING_PRESETS["production"])
        )

        self.label_field.setText(spec.get("label", key.title()))
        self.shot_wip_field.setText(spec.get("shot_wip", ""))
        self.shot_master_field.setText(spec.get("shot_master", ""))
        self.asset_wip_field.setText(spec.get("asset_wip", ""))
        self.asset_master_field.setText(spec.get("asset_master", ""))
        self.playblast_field.setText(spec.get("playblast", ""))

        self.label_field.setReadOnly(is_builtin)
        for field in self._template_fields:
            field.setReadOnly(is_builtin)
        self.save_btn.setEnabled(not is_builtin)
        self.delete_btn.setEnabled(not is_builtin)
        self._update_preview()

    def _on_new_preset(self) -> None:
        """Prompt for a new preset key and seed it from the currently viewed templates."""
        raw_key, ok = QtWidgets.QInputDialog.getText(
            self, "New Naming Preset", "Preset identifier (e.g. episodic):"
        )
        if not ok or not raw_key.strip():
            return
        key = re.sub(r"[^a-z0-9_]", "", raw_key.strip().lower().replace(" ", "_"))
        if not key or key in naming.BUILTIN_PRESET_KEYS or key == "custom":
            QtWidgets.QMessageBox.warning(
                self,
                "Invalid Key",
                "Choose a unique name other than 'classic', 'production', or 'custom'.",
            )
            return

        self._presets[key] = {
            "label": raw_key.strip(),
            "shot_wip": self.shot_wip_field.text().strip()
            or "{project}_{seq}_{shot}_{task}_v{version:02d}_{initials}",
            "shot_master": self.shot_master_field.text().strip()
            or "{project}_{seq}_{shot}",
            "asset_wip": self.asset_wip_field.text().strip()
            or "{project}_{type}_{asset}_{task}_v{version:02d}_{initials}",
            "asset_master": self.asset_master_field.text().strip()
            or "{project}_{type}_{asset}_MR",
            "playblast": self.playblast_field.text().strip()
            or "{project}_{seq}_{shot}_{task}_v{version:02d}_{initials}",
        }
        naming.save_custom_naming_presets(self._presets)
        self._refresh_combo(select_key=key)

    def _on_save_preset(self) -> None:
        """Validate and write the current custom preset to ``openpypeline_naming.json``."""
        key = self.preset_combo.currentData() or ""
        if not key or key in naming.BUILTIN_PRESET_KEYS:
            return

        self._presets[key] = {
            "label": self.label_field.text().strip() or key.title(),
            "shot_wip": self.shot_wip_field.text().strip(),
            "shot_master": self.shot_master_field.text().strip(),
            "asset_wip": self.asset_wip_field.text().strip(),
            "asset_master": self.asset_master_field.text().strip(),
            "playblast": self.playblast_field.text().strip()
            or self.shot_wip_field.text().strip(),
            "asset_playblast": self.asset_wip_field.text().strip(),
        }
        try:
            naming.save_custom_naming_presets(self._presets)
            self._refresh_combo(select_key=key)
            QtWidgets.QMessageBox.information(
                self,
                "Saved",
                f"Saved naming preset '{key}' to openpypeline_naming.json.",
            )
        except ValueError as error:
            QtWidgets.QMessageBox.warning(self, "Invalid Template", str(error))

    def _on_delete_preset(self) -> None:
        """Delete the selected custom preset from ``openpypeline_naming.json``."""
        key = self.preset_combo.currentData() or ""
        if key in self._presets:
            del self._presets[key]
            naming.save_custom_naming_presets(self._presets)
            self._refresh_combo()

    def _update_preview(self) -> None:
        """Render sample filenames from the current template fields."""
        overrides = {
            "project_code": "MP2601",
            "naming_preset": "custom",
            "ops_shot_wip_template": self.shot_wip_field.text().strip(),
            "ops_shot_master_template": self.shot_master_field.text().strip(),
            "ops_asset_wip_template": self.asset_wip_field.text().strip(),
            "ops_asset_master_template": self.asset_master_field.text().strip(),
            "ops_playblast_template": self.playblast_field.text().strip(),
        }
        shot_ctx = ItemContext(Tab.SHOT, "sq01", "shot01", "anim")
        asset_ctx = ItemContext(Tab.ASSET, "character", "hermies", "scpt")
        try:
            s_wip = naming.format_filename_stem(shot_ctx, "workshop", 1, overrides)
            s_mst = naming.format_filename_stem(shot_ctx, "master", 1, overrides)
            a_wip = naming.format_filename_stem(asset_ctx, "workshop", 1, overrides)
            a_mst = naming.format_filename_stem(asset_ctx, "master", 1, overrides)
            self.preview_label.setText(
                f"Shot WIP:  {s_wip}.ma  |  Master: {s_mst}.ma\n"
                f"Asset WIP: {a_wip}.ma  |  Master: {a_mst}.ma"
            )
        except ValueError as error:
            self.preview_label.setText(f"Template error: {error}")
