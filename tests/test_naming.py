"""Unit tests for token-based file naming, presets, and JSON auto-loading.

Covers :mod:`openpypeline.core.util.naming` and its integration with
:mod:`openpypeline.core.ops_info`.

Run headlessly from the repository root::

    python3 -m unittest tests/test_naming.py -v

:File: test_naming.py
:License: Apache License 2.0 (Apache-2.0)
"""

import json
import os
import tempfile
import unittest
from unittest import mock

from openpypeline.core import ops_info
from openpypeline.core.models import ItemContext, Tab
from openpypeline.core.util import naming


class TestNamingFormatter(unittest.TestCase):
    """Tests for token formatting across ``classic`` and ``production`` presets."""

    def setUp(self) -> None:
        """Reset preset cache and provide deterministic base preferences."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config_dir = self.temp_dir.name.replace("\\", "/")
        self.prefs_map: dict[str, object] = {
            "ops_projectFilePath": self.config_dir,
            "ops_currProjectName": "MainProject",
            "ops_project_code": "MP2601",
            "ops_naming_preset": "classic",
            "ops_wip": "wip",
            "ops_wipFormat": "ma",
            "ops_masterName": "master",
            "ops_masterFormat": "ma",
            "ops_artistInitials": "ABA",
            "ops_shot_wip_template": "",
            "ops_shot_master_template": "",
            "ops_asset_wip_template": "",
            "ops_asset_master_template": "",
            "ops_playblast_template": "",
        }
        naming._LOADED_PRESETS_STATE = ("", -1.0)
        naming.load_custom_naming_presets(force=True)

    def tearDown(self) -> None:
        """Clean up temporary directory and reset custom presets."""
        self.temp_dir.cleanup()
        naming._LOADED_PRESETS_STATE = ("", -1.0)
        for key in list(naming.NAMING_PRESETS.keys()):
            if key not in naming.BUILTIN_PRESET_KEYS:
                del naming.NAMING_PRESETS[key]

    def _get_pref(self, key: str, default: object = None) -> object:
        return self.prefs_map.get(key, default)

    def test_classic_shot_and_asset_templates(self) -> None:
        """``classic`` preset reproduces original openPipeline naming conventions."""
        with mock.patch("openpypeline.core.util.prefs.get_pref", side_effect=self._get_pref):
            shot_ctx = ItemContext(Tab.SHOT, "sq01", "shot01")
            shot_comp_ctx = ItemContext(Tab.SHOT, "sq01", "shot01", "anim")
            asset_ctx = ItemContext(Tab.ASSET, "character", "hermies")
            asset_comp_ctx = ItemContext(Tab.ASSET, "character", "hermies", "rig")

            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "workshop", version=1),
                "shot01_wip_0001",
            )
            self.assertEqual(
                naming.format_filename_stem(shot_comp_ctx, "workshop", version=3),
                "shot01_anim_wip_0003",
            )
            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "master"),
                "shot01_shot",
            )
            self.assertEqual(
                naming.format_filename_stem(asset_ctx, "master"),
                "hermies_asset",
            )
            self.assertEqual(
                naming.format_filename_stem(asset_comp_ctx, "master"),
                "hermies_rig",
            )
            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "playblast", version=1),
                "shot01_playblast",
            )

    def test_production_shot_and_asset_templates(self) -> None:
        """``production`` preset formats project code, tokens, version, and initials."""
        self.prefs_map["ops_naming_preset"] = "production"
        with mock.patch("openpypeline.core.util.prefs.get_pref", side_effect=self._get_pref):
            shot_ctx = ItemContext(Tab.SHOT, "sq01", "shot01", "animation")
            asset_ctx = ItemContext(Tab.ASSET, "character", "hermies", "sculpt")

            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "workshop", version=1),
                "MP2601_sq01_shot01_ANIM_v01_ABA",
            )
            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "master"),
                "MP2601_sq01_shot01",
            )
            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "playblast", version=2),
                "MP2601_sq01_shot01_ANIM_v02_ABA",
            )
            self.assertEqual(
                naming.format_filename_stem(asset_ctx, "workshop", version=5),
                "MP2601_character_hermies_SCUL_v05_ABA",
            )
            self.assertEqual(
                naming.format_filename_stem(asset_ctx, "master"),
                "MP2601_character_hermies_MR",
            )

    def test_collapses_empty_tokens_cleanly(self) -> None:
        """Missing optional tokens (such as ``{seq}`` or ``{task}``) do not leave ``__``."""
        self.prefs_map["ops_naming_preset"] = "production"
        with mock.patch("openpypeline.core.util.prefs.get_pref", side_effect=self._get_pref):
            shot_no_task = ItemContext(Tab.SHOT, "sq01", "shot01")
            self.assertEqual(
                naming.format_filename_stem(shot_no_task, "workshop", version=1),
                "MP2601_sq01_shot01_v01_ABA",
            )

    def test_save_and_autoload_custom_json_presets(self) -> None:
        """``save_custom_naming_presets`` writes JSON and auto-loads into available presets."""
        custom_presets = {
            "episodic": {
                "label": "Episodic Series",
                "shot_wip": "{project}_{seq}_{shot}_{task}_v{version:03d}_{initials}",
                "shot_master": "{project}_{seq}_{shot}_{task}_master",
                "asset_wip": "{project}_{type}_{asset}_{task}_v{version:03d}_{initials}",
                "asset_master": "{project}_{type}_{asset}_MR",
                "playblast": "{project}_{seq}_{shot}_{task}_v{version:03d}_{initials}",
            }
        }
        with mock.patch("openpypeline.core.util.prefs.get_pref", side_effect=self._get_pref):
            saved = naming.save_custom_naming_presets(custom_presets)
            self.assertTrue(saved)

            json_path = os.path.join(self.config_dir, "openpypeline_naming.json")
            self.assertTrue(os.path.isfile(json_path))

            # Reset cache to confirm fresh disk auto-loading
            naming._LOADED_PRESETS_STATE = ("", -1.0)
            for key in list(naming.NAMING_PRESETS.keys()):
                if key not in naming.BUILTIN_PRESET_KEYS:
                    del naming.NAMING_PRESETS[key]

            available = dict(naming.get_available_presets())
            self.assertIn("episodic", available)
            self.assertEqual(available["episodic"], "Episodic Series")

            self.prefs_map["ops_naming_preset"] = "episodic"
            shot_ctx = ItemContext(Tab.SHOT, "ep01", "sh010", "layout")
            self.assertEqual(
                naming.format_filename_stem(shot_ctx, "workshop", version=7),
                "MP2601_ep01_sh010_LAYO_v007_ABA",
            )

    def test_ops_info_integration_with_production_preset(self) -> None:
        """``ops_info.get_file_name`` and ``get_version_from_file`` work with production names."""
        shots_root = os.path.join(self.config_dir, "scenes").replace("\\", "/")
        wip_dir = os.path.join(shots_root, "sq01", "shot01", "components", "anim", "wip")
        os.makedirs(wip_dir, exist_ok=True)

        existing_wip = os.path.join(wip_dir, "MP2601_sq01_shot01_ANIM_v01_ABA.ma")
        with open(existing_wip, "w", encoding="utf-8") as fh:
            fh.write("// Maya ASCII\n")

        self.prefs_map["ops_naming_preset"] = "production"
        self.prefs_map["ops_shotPath"] = shots_root

        ctx = ItemContext(Tab.SHOT, "sq01", "shot01", "anim")
        with mock.patch("openpypeline.core.util.prefs.get_pref", side_effect=self._get_pref):
            latest = ops_info.get_file_name(ctx, "workshop")
            next_wip = ops_info.get_file_name(ctx, "nextWorkshop")
            master_path = ops_info.get_file_name(ctx, "master")

        self.assertEqual(latest, existing_wip.replace("\\", "/"))
        self.assertTrue(next_wip.endswith("/MP2601_sq01_shot01_ANIM_v02_ABA.ma"))
        self.assertTrue(master_path.endswith("/MP2601_sq01_shot01.ma"))


if __name__ == "__main__":
    unittest.main()
