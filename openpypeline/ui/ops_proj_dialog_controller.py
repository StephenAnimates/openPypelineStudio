"""Shared host-agnostic controller for the openPypeline Studio Project Dialog.

Handles form population, real-time validation, path selection, and project
creation or editing between :class:`~openpypeline.ui.ops_proj_dialog_gui.OpsProjDialogGUI`
and the core :mod:`~openpypeline.core.ops_actions` and
:mod:`~openpypeline.core.ops_project` backends using
:class:`~openpypeline.core.models.ProjectConfig`.

:File: ops_proj_dialog_controller.py
:Original Framework: openPipeline by Kickstand
:License: Apache License 2.0 (Apache-2.0)
"""

import re
from typing import Any

try:
    from PySide6 import QtCore, QtWidgets
except ImportError:
    from PySide2 import QtCore, QtWidgets  # type: ignore[no-redef]

from openpypeline.core import ops_actions as opsActions
from openpypeline.core import ops_info as opsInfo
from openpypeline.core import ops_project as opsProject
from openpypeline.core.localization import localization
from openpypeline.core.models import ProjectConfig
from openpypeline.ui import ops_ui_wrappers as opsUIWrappers
from openpypeline.ui import ui_objects as UIObjects
from openpypeline.ui.ops_proj_dialog_gui import OpsProjDialogGUI
from openpypeline.core.models import ItemContext, ProjectConfig, Tab
from openpypeline.core.util import naming


class OpsProjDialogController(QtCore.QObject):
    """Controls project-dialog behavior, validation, and project creation or editing.

    Mediates between :class:`~openpypeline.ui.ops_proj_dialog_gui.OpsProjDialogGUI`
    and :mod:`~openpypeline.core.ops_actions`, handling create (``mode = 0``) and
    edit (``mode = 1``) form initialization, live input sanitization, directory
    browsing, and submission. Host-specific subclasses may override
    :meth:`_create_view` and :meth:`_populate_from_host`.

    :ivar UIObjects: Shared :class:`~openpypeline.ui.ui_objects.WindowManager` singleton reference used to refresh sibling controllers after save.
    :vartype UIObjects: openpypeline.ui.ui_objects.WindowManager
    :ivar view: Project creation/edit dialog widget managed by this controller.
    :vartype view: openpypeline.ui.ops_proj_dialog_gui.OpsProjDialogGUI
    :ivar mode: Dialog operation mode—``0`` for creating a new project or ``1`` for editing an existing project.
    :vartype mode: int
    :ivar old_name: Original project name when :attr:`mode` is ``1`` (edit mode), or ``""`` when creating a new project.
    :vartype old_name: str
    """

    def __init__(self) -> None:
        """Initialize the dialog view, state, timer, and signal connections."""
        super().__init__()
        self.UIObjects = UIObjects.UIObjects()

        self.view: OpsProjDialogGUI = self._create_view()
        self.mode: int = 0
        self.old_name: str = ""

        self._warning_timer = QtCore.QTimer(self)
        self._warning_timer.setSingleShot(True)
        self._warning_timer.timeout.connect(self._clear_warning)

        self._connect_signals()

    def _create_view(self) -> OpsProjDialogGUI:
        """Instantiate and return the project dialog view widget.

        :returns: Project dialog view instance.
        """
        return OpsProjDialogGUI()

    def _populate_from_host(self) -> None:
        """Seed project and subfolder fields from the active DCC workspace.

        Host-specific subclasses may override this hook to populate initial
        paths from the active application environment.
        """

    def showWindow(self) -> None:
        """Configure the dialog title and fields for :attr:`mode` and show it."""
        if self.mode == 1:
            win_title = localization.get_string(
                "win_editProject", "Edit Project: {0}"
            )
            self.view.setWindowTitle(win_title.format(self.old_name))
        else:
            self.view.setWindowTitle(
                localization.get_string(
                    "win_createProject", "Create New Project"
                )
            )

        self._populate_fields()
        self.view.show()

    def _connect_signals(self) -> None:
        """Connect dialog controls to their handlers and live field validation."""
        self.view.proj_code_field.textEdited.connect(self._validate_project_code)
        self.view.naming_preset_combo.currentIndexChanged.connect(
            self._on_naming_preset_changed
        )
        for widget in (
            self.view.proj_name_field,
            self.view.proj_code_field,
            self.view.master_name_field,
            self.view.wip_name_field,
            self.view.shot_wip_template_field,
            self.view.shot_master_template_field,
            self.view.asset_wip_template_field,
            self.view.asset_master_template_field,
            self.view.playblast_template_field,
        ):
            widget.textChanged.connect(self._update_naming_preview)
        self.view.master_format_combo.currentTextChanged.connect(
            self._update_naming_preview
        )
        self.view.wip_format_combo.currentTextChanged.connect(
            self._update_naming_preview
        )

        self.view.path_override_btn.clicked.connect(self._override_project_path)

        self.view.custom_users_chk.stateChanged.connect(
            self._toggle_custom_users
        )
        self.view.custom_users_btn.clicked.connect(self._select_custom_users)

        self.view.archive_btn.clicked.connect(
            lambda: self._browse_directory(self.view.archive_field)
        )
        self.view.deleted_btn.clicked.connect(
            lambda: self._browse_directory(self.view.deleted_field)
        )

        self.view.accept_btn.clicked.connect(self.on_accept)
        self.view.cancel_btn.clicked.connect(self.view.close)

        self.view.proj_name_field.textEdited.connect(
            lambda t: self._validate_name_field(t, self.view.proj_name_field)
        )
        self.view.master_name_field.textEdited.connect(
            lambda t: self._validate_name_field(t, self.view.master_name_field)
        )
        self.view.wip_name_field.textEdited.connect(
            lambda t: self._validate_name_field(t, self.view.wip_name_field)
        )

        self.view.asset_lib_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.asset_lib_field)
        )
        self.view.scripts_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.scripts_field)
        )
        self.view.shot_lib_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.shot_lib_field)
        )
        self.view.textures_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.textures_field)
        )
        self.view.renders_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.renders_field)
        )
        self.view.particles_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.particles_field)
        )
        self.view.archive_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.archive_field)
        )
        self.view.deleted_field.textEdited.connect(
            lambda t: self._validate_folder_field(t, self.view.deleted_field)
        )

    def _show_warning(self, message: str) -> None:
        """Display a validation warning temporarily in the dialog status label.

        :param message: Localized warning string to display.
        """
        self.view.validation_warning_label.setText(message)
        self._warning_timer.start(3500)

    def _clear_warning(self) -> None:
        """Clear the validation warning label."""
        self.view.validation_warning_label.setText("")

    def _validate_project_code(self, text: str) -> None:
        """Sanitize ``proj_code_field`` to uppercase ASCII letters and digits."""
        self._apply_validation(text.upper(), self.view.proj_code_field, r"[^A-Z0-9]")

    def _refresh_naming_preset_combo(self, selected_key: str = "classic") -> None:
        """Populate ``naming_preset_combo`` from built-in and JSON presets."""
        self.view.naming_preset_combo.blockSignals(True)
        self.view.naming_preset_combo.clear()
        selected_idx = 0
        for idx, (key, label) in enumerate(naming.get_available_presets()):
            self.view.naming_preset_combo.addItem(label, key)
            if key == selected_key:
                selected_idx = idx
        self.view.naming_preset_combo.setCurrentIndex(selected_idx)
        self.view.naming_preset_combo.blockSignals(False)

    def _on_naming_preset_changed(self, *args: Any) -> None:
        """Populate template fields from the selected preset and update preview."""
        del args
        preset_key = self.view.naming_preset_combo.currentData() or "classic"
        is_custom = preset_key == "custom"

        if not is_custom:
            spec = naming.NAMING_PRESETS.get(
                preset_key, naming.NAMING_PRESETS["classic"]
            )
            self.view.shot_wip_template_field.setText(spec.get("shot_wip", ""))
            self.view.shot_master_template_field.setText(spec.get("shot_master", ""))
            self.view.asset_wip_template_field.setText(spec.get("asset_wip", ""))
            self.view.asset_master_template_field.setText(spec.get("asset_master", ""))
            self.view.playblast_template_field.setText(spec.get("playblast", ""))

        if self.mode == 0:
            for field in (
                self.view.shot_wip_template_field,
                self.view.shot_master_template_field,
                self.view.asset_wip_template_field,
                self.view.asset_master_template_field,
                self.view.playblast_template_field,
            ):
                field.setReadOnly(not is_custom)

        self._update_naming_preview()

    def _update_naming_preview(self, *args: Any) -> None:
        """Render live example filenames from the current dialog settings."""
        del args
        preset_key = self.view.naming_preset_combo.currentData() or "classic"
        proj_code = self.view.proj_code_field.text().strip()
        if not proj_code:
            raw_name = self.view.proj_name_field.text().strip() or "MP2601"
            proj_code = re.sub(r"[^A-Za-z0-9]", "", raw_name).upper()[:6]

        overrides = {
            "project_code": proj_code,
            "naming_preset": preset_key,
            "wip": self.view.wip_name_field.text().strip() or "wip",
            "master": self.view.master_name_field.text().strip() or "master",
            "ops_shot_wip_template": self.view.shot_wip_template_field.text().strip(),
            "ops_shot_master_template": self.view.shot_master_template_field.text().strip(),
            "ops_asset_wip_template": self.view.asset_wip_template_field.text().strip(),
            "ops_asset_master_template": self.view.asset_master_template_field.text().strip(),
            "ops_playblast_template": self.view.playblast_template_field.text().strip(),
        }
        w_ext = self.view.wip_format_combo.currentText().strip() or "ma"
        m_ext = self.view.master_format_combo.currentText().strip() or "ma"

        shot_ctx = ItemContext(Tab.SHOT, "sq01", "shot01", "anim")
        asset_ctx = ItemContext(Tab.ASSET, "character", "hermies", "scpt")

        try:
            shot_wip = naming.format_filename_stem(shot_ctx, "workshop", 1, overrides)
            shot_master = naming.format_filename_stem(shot_ctx, "master", 1, overrides)
            asset_wip = naming.format_filename_stem(asset_ctx, "workshop", 1, overrides)
            asset_master = naming.format_filename_stem(asset_ctx, "master", 1, overrides)
            pb_stem = naming.format_filename_stem(shot_ctx, "playblast", 1, overrides)
            self.view.naming_preview_label.setText(
                f"Shot WIP:   {shot_wip}.{w_ext}  |  Master: {shot_master}.{m_ext}\n"
                f"Asset WIP:  {asset_wip}.{w_ext}  |  Master: {asset_master}.{m_ext}\n"
                f"Playblast:  {pb_stem}.mp4"
            )
        except ValueError as error:
            self.view.naming_preview_label.setText(f"Template error: {error}")

    def _validate_name_field(
        self, text: str, line_edit: QtWidgets.QLineEdit
    ) -> None:
        """Restrict a project or token name to ASCII letters, digits, and underscores.

        :param text: Current text emitted by ``line_edit.textEdited``.
        :param line_edit: Target input widget being sanitized.
        """
        self._apply_validation(text, line_edit, r"[^a-zA-Z0-9_]")

    def _validate_folder_field(
        self, text: str, line_edit: QtWidgets.QLineEdit
    ) -> None:
        """Normalize backslashes and validate a relative folder path as it is edited.

        :param text: Current text emitted by ``line_edit.textEdited``.
        :param line_edit: Target folder input widget being sanitized.
        """
        if "\\" in text:
            text = text.replace("\\", "/")
            self._show_warning(localization.get_string("msg_warnBackslashes"))
        self._apply_validation(text, line_edit, r"[^a-zA-Z0-9_/]")

    def _apply_validation(
        self,
        text: str,
        line_edit: QtWidgets.QLineEdit,
        regex_pattern: str,
    ) -> None:
        """Sanitize spaces and disallowed characters in ``line_edit`` while preserving cursor position.

        :param text: Candidate string to normalize.
        :param line_edit: Target ``QLineEdit`` updated in place when modified.
        :param regex_pattern: Regular expression matching characters to strip.
        """
        original_text = text
        warning_msg = ""

        if " " in text:
            text = text.replace(" ", "_")
            warning_msg = localization.get_string("msg_warnSpaces")

        filtered_text = re.sub(regex_pattern, "", text)
        if filtered_text != text:
            text = filtered_text
            warning_msg = localization.get_string("msg_warnSpecialChars")

        if text != original_text:
            cursor_pos = line_edit.cursorPosition()
            diff = len(original_text) - len(text)
            line_edit.blockSignals(True)
            line_edit.setText(text)
            line_edit.blockSignals(False)
            line_edit.setCursorPosition(max(0, cursor_pos - diff))
            self._show_warning(warning_msg)

    def _browse_directory(self, line_edit: QtWidgets.QLineEdit) -> None:
        """Set a directory field to the folder selected in the browser.

        :param line_edit: Target ``QLineEdit`` updated with the normalized
            forward-slash directory path.
        """
        dir_path = QtWidgets.QFileDialog.getExistingDirectory(
            self.view, localization.get_string("win_selectLocation")
        )
        if dir_path:
            line_edit.setText(dir_path.replace("\\", "/"))

    def _override_project_path(self) -> None:
        """Confirm and choose a custom project root directory."""
        reply = QtWidgets.QMessageBox.warning(
            self.view,
            localization.get_string("win_projectPathOverride"),
            localization.get_string("msg_projectPathOverride"),
            QtWidgets.QMessageBox.StandardButton.Yes
            | QtWidgets.QMessageBox.StandardButton.Cancel,
            QtWidgets.QMessageBox.StandardButton.Cancel,
        )
        if reply == QtWidgets.QMessageBox.StandardButton.Yes:
            self._browse_directory(self.view.proj_path_field)

    def _toggle_custom_users(self, state: int) -> None:
        """Enable or disable the custom project-users controls.

        :param state: Checkbox state value emitted by ``custom_users_chk.stateChanged``.
        """
        is_enabled = bool(state)
        self.view.custom_users_field.setEnabled(is_enabled)
        self.view.custom_users_btn.setEnabled(is_enabled)

    def _select_custom_users(self) -> None:
        """Show a dialog for selecting users assigned to the project."""
        users = opsProject.get_users()
        dialog = QtWidgets.QDialog(self.view)
        dialog.setWindowTitle(localization.get_string("win_setProjectUsers"))
        dialog.setMinimumSize(300, 240)
        layout = QtWidgets.QVBoxLayout(dialog)

        layout.addWidget(
            QtWidgets.QLabel(localization.get_string("lbl_selectUsersToAdd"))
        )
        list_widget = QtWidgets.QListWidget()
        list_widget.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection
        )
        list_widget.addItems(users)
        layout.addWidget(list_widget)

        current_users = self.view.custom_users_field.text().split(",")
        for i in range(list_widget.count()):
            item = list_widget.item(i)
            if item.text() in current_users:
                item.setSelected(True)

        btn_layout = QtWidgets.QHBoxLayout()
        set_btn = QtWidgets.QPushButton(localization.get_string("btn_setUsers"))
        edit_btn = QtWidgets.QPushButton(
            localization.get_string("btn_editGlobalUsers")
        )
        cancel_btn = QtWidgets.QPushButton(localization.get_string("btn_cancel"))

        def on_set() -> None:
            """Apply the selected users and close the selection dialog."""
            selected = [item.text() for item in list_widget.selectedItems()]
            self.view.custom_users_field.setText(",".join(selected))
            dialog.accept()

        set_btn.clicked.connect(on_set)
        edit_btn.clicked.connect(opsProject.proj_edit_users)
        cancel_btn.clicked.connect(dialog.reject)

        btn_layout.addWidget(set_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        dialog.exec()

    def _populate_fields(self) -> None:
        """Populate the dialog with defaults or the selected project's settings.

        In edit mode (``mode == 1``), loads the existing project configuration
        via :func:`~openpypeline.core.ops_project.get_project` and locks
        structural folder and naming fields. In create mode (``mode == 0``),
        resets project inputs and seeds defaults via :meth:`_populate_from_host`.
        """
        date_str = opsInfo.get_date()
        self.view.creation_date_field.setText(date_str)
        self.view.deadline_field.setText(date_str)

        if self.mode == 1 and self.old_name:
            proj = opsProject.get_project(self.old_name)
            if proj:
                self.view.proj_name_field.setText(proj.get("name", ""))
                self.view.proj_code_field.setText(proj.get("project_code", ""))
                self.view.proj_path_field.setText(proj.get("path", ""))
                self.view.desc_field.setText(proj.get("description", ""))
                self.view.creation_date_field.setText(proj.get("date", ""))
                self.view.deadline_field.setText(proj.get("deadline", ""))

                self.view.asset_lib_field.setText(proj.get("libraryfolder", ""))
                self.view.shot_lib_field.setText(proj.get("scenesfolder", ""))
                self.view.archive_field.setText(proj.get("archivefolder", ""))
                self.view.deleted_field.setText(proj.get("deletedfolder", ""))
                self.view.renders_field.setText(proj.get("rendersfolder", ""))
                self.view.particles_field.setText(
                    proj.get("particlesfolder", "")
                )
                self.view.textures_field.setText(proj.get("texturesfolder", ""))
                self.view.scripts_field.setText(proj.get("scriptsfolder", ""))

                self.view.master_name_field.setText(proj.get("mastername", ""))
                self.view.master_format_combo.setCurrentText(
                    proj.get("masterformat", "")
                )
                self.view.wip_name_field.setText(proj.get("wipname", ""))
                self.view.wip_format_combo.setCurrentText(
                    proj.get("wipformat", "")
                )

                preset_key = proj.get("naming_preset", "classic") or "classic"
                self._refresh_naming_preset_combo(preset_key)
                self._on_naming_preset_changed()
                if proj.get("shot_wip_template"):
                    self.view.shot_wip_template_field.setText(
                        proj["shot_wip_template"]
                    )
                if proj.get("shot_master_template"):
                    self.view.shot_master_template_field.setText(
                        proj["shot_master_template"]
                    )
                if proj.get("asset_wip_template"):
                    self.view.asset_wip_template_field.setText(
                        proj["asset_wip_template"]
                    )
                if proj.get("asset_master_template"):
                    self.view.asset_master_template_field.setText(
                        proj["asset_master_template"]
                    )
                if proj.get("playblast_template"):
                    self.view.playblast_template_field.setText(
                        proj["playblast_template"]
                    )
                self._update_naming_preview()

                status = int(proj.get("status") or 1)
                self.view.status_combo.setCurrentIndex(1 - status)

                user_mode = int(proj.get("userMode") or 0)
                self.view.custom_users_chk.setChecked(bool(user_mode))

                curr_users = proj.get("users", "")
                if curr_users:
                    global_users = opsProject.get_users()
                    valid_users = [
                        u for u in curr_users.split(",") if u in global_users
                    ]
                    self.view.custom_users_field.setText(",".join(valid_users))
                else:
                    self.view.custom_users_field.setText("")

                self.view.proj_code_field.setReadOnly(True)
                self.view.naming_preset_combo.setEnabled(False)
                for field in (
                    self.view.shot_wip_template_field,
                    self.view.shot_master_template_field,
                    self.view.asset_wip_template_field,
                    self.view.asset_master_template_field,
                    self.view.playblast_template_field,
                ):
                    field.setReadOnly(True)

                self.view.asset_lib_field.setReadOnly(True)
                self.view.shot_lib_field.setReadOnly(True)
                self.view.master_name_field.setReadOnly(True)
                self.view.wip_name_field.setReadOnly(True)
                self.view.master_format_combo.setEnabled(False)
                self.view.wip_format_combo.setEnabled(False)
        else:
            self.view.custom_users_chk.setChecked(False)
            self.view.proj_name_field.clear()
            self.view.proj_code_field.clear()
            self.view.proj_path_field.clear()
            self.view.desc_field.clear()
            self.view.custom_users_field.clear()

            self._populate_from_host()

            self.view.proj_code_field.setReadOnly(False)
            self.view.naming_preset_combo.setEnabled(True)
            self._refresh_naming_preset_combo("classic")
            self._on_naming_preset_changed()

            self.view.asset_lib_field.setReadOnly(False)
            self.view.shot_lib_field.setReadOnly(False)
            self.view.master_name_field.setReadOnly(False)
            self.view.wip_name_field.setReadOnly(False)
            self.view.master_format_combo.setEnabled(True)
            self.view.wip_format_combo.setEnabled(True)

    def on_accept(self, *args: Any) -> None:
        """Create or update the project using the values entered in the dialog.

        Collects and trims all form inputs into a
        :class:`~openpypeline.core.models.ProjectConfig` instance, persists it
        via :func:`~openpypeline.core.ops_actions.create_or_edit_project`,
        displays a warning dialog on
        :exc:`~openpypeline.core.ops_actions.ProjectActionError`, and refreshes
        the main UI and open Project Manager list on success.

        :param args: Optional variadic arguments passed by Qt signals (ignored).
        """
        del args
        new_name = self.view.proj_name_field.text().strip()
        new_path = self.view.proj_path_field.text().strip()
        new_description = self.view.desc_field.text().strip()
        new_status = "1" if self.view.status_combo.currentIndex() == 0 else "0"
        new_date = self.view.creation_date_field.text().strip()
        new_deadline = self.view.deadline_field.text().strip()
        new_master_name = self.view.master_name_field.text().strip()
        new_master_format = self.view.master_format_combo.currentText().strip()
        new_wip_name = self.view.wip_name_field.text().strip()
        new_wip_format = self.view.wip_format_combo.currentText().strip()
        new_lib_loc = self.view.asset_lib_field.text().strip()
        new_shot_loc = self.view.shot_lib_field.text().strip()
        new_renders_loc = self.view.renders_field.text().strip()
        new_scripts_loc = self.view.scripts_field.text().strip()
        new_textures_loc = self.view.textures_field.text().strip()
        new_particles_loc = self.view.particles_field.text().strip()
        new_archive_loc = self.view.archive_field.text().strip()
        new_deleted_loc = self.view.deleted_field.text().strip()
        new_users = self.view.custom_users_field.text().strip()
        user_mode = "1" if self.view.custom_users_chk.isChecked() else "0"

        config = ProjectConfig(
            name=new_name,
            path=new_path,
            description=new_description,
            status=new_status,
            date=new_date,
            deadline=new_deadline,
            mastername=new_master_name,
            masterformat=new_master_format,
            wipname=new_wip_name,
            wipformat=new_wip_format,
            libraryfolder=new_lib_loc,
            scenesfolder=new_shot_loc,
            rendersfolder=new_renders_loc,
            scriptsfolder=new_scripts_loc,
            texturesfolder=new_textures_loc,
            particlesfolder=new_particles_loc,
            archivefolder=new_archive_loc,
            deletedfolder=new_deleted_loc,
            users=new_users,
            userMode=user_mode,
            project_code=self.view.proj_code_field.text().strip().upper(),
            naming_preset=self.view.naming_preset_combo.currentData() or "classic",
            shot_wip_template=self.view.shot_wip_template_field.text().strip(),
            shot_master_template=self.view.shot_master_template_field.text().strip(),
            asset_wip_template=self.view.asset_wip_template_field.text().strip(),
            asset_master_template=self.view.asset_master_template_field.text().strip(),
            playblast_template=self.view.playblast_template_field.text().strip(),
        )


        try:
            result = opsActions.create_or_edit_project(
                self.mode, self.old_name, config
            )
        except opsActions.ProjectActionError as error:
            QtWidgets.QMessageBox.warning(
                self.view, "Could Not Save Project", str(error)
            )
            return

        if result:
            self.view.close()
            opsUIWrappers.refresh_ui()
            if hasattr(self.UIObjects, "opsProjectManagerController"):
                try:
                    self.UIObjects.opsProjectManagerController.on_refresh_list()
                except Exception:
                    pass
