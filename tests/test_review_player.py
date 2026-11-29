"""Unit tests for Open RV / review player discovery, playblast lookup, and sequence review.

Covers :mod:`openpypeline.core.util.review_player`, playblast discovery in
:mod:`openpypeline.core.ops_info`, :func:`openpypeline.core.ops_actions.view_playblast`,
and :mod:`openpypeline.core.addons.ops_review_sequence`.

Run headlessly from the repository root::

    python3 -m unittest tests/test_review_player.py -v

:File: test_review_player.py
:License: Apache License 2.0 (Apache-2.0)
"""

import os
import sys
import tempfile
import time
import unittest
from unittest import mock

from openpypeline.core import ops_actions, ops_info
from openpypeline.core.addons import ops_review_sequence
from openpypeline.core.models import ItemContext, Tab
from openpypeline.core.util import review_player


class TestReviewPlayer(unittest.TestCase):
    """Tests for :mod:`openpypeline.core.util.review_player`."""

    def setUp(self) -> None:
        """Create a temporary workspace with dummy executables and media files."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = self.temp_dir.name.replace("\\", "/")

        self.fake_rv = os.path.join(self.root, "OpenRV").replace("\\", "/")
        with open(self.fake_rv, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n")
        os.chmod(self.fake_rv, 0o755)

        self.fake_rvpush = os.path.join(self.root, "rvpush").replace("\\", "/")
        with open(self.fake_rvpush, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n")
        os.chmod(self.fake_rvpush, 0o755)

        self.movie_path = os.path.join(self.root, "playblast.mp4").replace("\\", "/")
        with open(self.movie_path, "wb") as fh:
            fh.write(b"fake-mp4")

    def tearDown(self) -> None:
        """Clean up temporary test files."""
        self.temp_dir.cleanup()

    def test_detect_rv_executable_uses_which(self) -> None:
        """``detect_rv_executable`` returns the first matching RV binary on PATH."""

        def _fake_which(name: str) -> str | None:
            return self.fake_rv if name == "OpenRV" else None

        with mock.patch("shutil.which", side_effect=_fake_which):
            detected = review_player.detect_rv_executable()

        self.assertEqual(detected, self.fake_rv)

    def test_resolve_review_player_expands_macos_app_bundle(self) -> None:
        """Selecting a macOS ``.app`` bundle resolves to its ``Contents/MacOS`` binary."""
        app_bundle = os.path.join(self.root, "OpenRV.app")
        macos_bin_dir = os.path.join(app_bundle, "Contents", "MacOS")
        os.makedirs(macos_bin_dir, exist_ok=True)
        inner_bin = os.path.join(macos_bin_dir, "OpenRV").replace("\\", "/")
        with open(inner_bin, "w", encoding="utf-8") as fh:
            fh.write("#!/bin/sh\n")
        os.chmod(inner_bin, 0o755)

        with (
            mock.patch.object(sys, "platform", "darwin"),
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                return_value=app_bundle,
            ),
        ):
            resolved = review_player.resolve_review_player()

        self.assertEqual(resolved, inner_bin)

    def test_launch_review_player_invokes_configured_rv(self) -> None:
        """Configured RV executable is launched directly with all media paths."""
        prefs_map = {
            "ops_reviewPlayerPath": self.fake_rv,
            "ops_reviewPlayerReuseSession": False,
        }
        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                side_effect=lambda k, d=None: prefs_map.get(k, d),
            ),
            mock.patch("subprocess.Popen") as mock_popen,
        ):
            result = review_player.launch_review_player([self.movie_path])

        self.assertTrue(result)
        mock_popen.assert_called_once_with([self.fake_rv, self.movie_path])

    def test_launch_review_player_uses_rvpush_when_reuse_enabled(self) -> None:
        """When session reuse is enabled, ``rvpush merge`` is invoked."""
        prefs_map = {
            "ops_reviewPlayerPath": self.fake_rv,
            "ops_reviewPlayerReuseSession": True,
        }
        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                side_effect=lambda k, d=None: prefs_map.get(k, d),
            ),
            mock.patch("subprocess.Popen") as mock_popen,
        ):
            result = review_player.launch_review_player([self.movie_path])

        self.assertTrue(result)
        mock_popen.assert_called_once_with(
            [self.fake_rvpush, "merge", self.movie_path]
        )

    def test_launch_review_player_falls_back_to_os_player_when_unconfigured(self) -> None:
        """Unconfigured review player falls back to the OS default opener."""
        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                return_value="",
            ),
            mock.patch(
                "openpypeline.core.util.review_player.open_with_os_default",
                return_value=True,
            ) as mock_os_open,
        ):
            result = review_player.launch_review_player([self.movie_path])

        self.assertTrue(result)
        mock_os_open.assert_called_once_with(self.movie_path)

    def test_os_fallback_resolves_image_sequence_mask_to_first_frame(self) -> None:
        """``open_with_os_default`` resolves ``playblast.####.png`` to frame 0001."""
        frame1 = os.path.join(self.root, "playblast.0001.png").replace("\\", "/")
        frame2 = os.path.join(self.root, "playblast.0002.png").replace("\\", "/")
        for frame in (frame1, frame2):
            with open(frame, "wb") as fh:
                fh.write(b"png")

        mask = os.path.join(self.root, "playblast.####.png").replace("\\", "/")
        with (
            mock.patch.object(sys, "platform", "darwin"),
            mock.patch("subprocess.Popen") as mock_popen,
        ):
            result = review_player.open_with_os_default(mask)

        self.assertTrue(result)
        mock_popen.assert_called_once_with(["open", frame1])

    def test_launch_review_player_returns_false_for_missing_files(self) -> None:
        """Non-existent media paths return ``False`` without spawning processes."""
        missing = os.path.join(self.root, "does_not_exist.mp4")
        with mock.patch("subprocess.Popen") as mock_popen:
            result = review_player.launch_review_player([missing])

        self.assertFalse(result)
        mock_popen.assert_not_called()


class TestPlayblastDiscoveryAndSequenceReview(unittest.TestCase):
    """Tests for :func:`ops_info.get_playblast_file`, :func:`ops_actions.view_playblast`, and :mod:`ops_review_sequence`."""

    def setUp(self) -> None:
        """Create a temporary shot hierarchy with multiple playblast formats."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.proj_root = self.temp_dir.name.replace("\\", "/")
        self.shots_root = os.path.join(self.proj_root, "shots").replace("\\", "/")

        self.shot_010 = os.path.join(self.shots_root, "seq010", "sh010").replace("\\", "/")
        self.shot_020 = os.path.join(self.shots_root, "seq010", "sh020").replace("\\", "/")
        self.shot_030 = os.path.join(self.shots_root, "seq010", "sh030").replace("\\", "/")
        os.makedirs(self.shot_010, exist_ok=True)
        os.makedirs(self.shot_020, exist_ok=True)
        os.makedirs(self.shot_030, exist_ok=True)

        self.prefs_map = {
            "ops_currProjectName": "DemoProject",
            "ops_currProjectPath": self.proj_root,
            "ops_shotPath": self.shots_root,
            "ops_libPath": os.path.join(self.proj_root, "assets").replace("\\", "/"),
            "ops_wip": "wip",
            "ops_wipFormat": "ma",
            "ops_masterName": "master",
            "ops_masterFormat": "ma",
        }

    def tearDown(self) -> None:
        """Clean up temporary shot directories."""
        self.temp_dir.cleanup()

    def test_get_playblast_file_prefers_newest_across_formats(self) -> None:
        """``get_playblast_file`` returns the most recently modified format."""
        old_avi = os.path.join(self.shot_010, "playblast.avi").replace("\\", "/")
        new_mp4 = os.path.join(self.shot_010, "playblast.mp4").replace("\\", "/")

        with open(old_avi, "wb") as fh:
            fh.write(b"avi")
        os.utime(old_avi, (time.time() - 120, time.time() - 120))

        with open(new_mp4, "wb") as fh:
            fh.write(b"mp4")

        ctx = ItemContext(Tab.SHOT, "seq010", "sh010")
        with mock.patch(
            "openpypeline.core.util.prefs.get_pref",
            side_effect=lambda k, d=None: self.prefs_map.get(k, d),
        ):
            found = ops_info.get_playblast_file(ctx)
            exists = ops_info.has_playblast(ctx)

        self.assertEqual(found, new_mp4)
        self.assertTrue(exists)

    def test_get_playblast_file_detects_image_sequence_as_rv_mask(self) -> None:
        """Numbered image frames are returned as an RV ``#`` sequence pattern."""
        for idx in (1, 2, 3):
            frame = os.path.join(self.shot_020, f"playblast.{idx:04d}.exr")
            with open(frame, "wb") as fh:
                fh.write(b"exr")

        ctx = ItemContext(Tab.SHOT, "seq010", "sh020")
        with mock.patch(
            "openpypeline.core.util.prefs.get_pref",
            side_effect=lambda k, d=None: self.prefs_map.get(k, d),
        ):
            found = ops_info.get_playblast_file(ctx)

        expected_mask = os.path.join(self.shot_020, "playblast.####.exr").replace(
            "\\", "/"
        )
        self.assertEqual(found, expected_mask)

    def test_view_playblast_launches_resolved_playblast(self) -> None:
        """``ops_actions.view_playblast`` passes the discovered file to ``launch_review_player``."""
        pb_webm = os.path.join(self.shot_010, "playblast.webm").replace("\\", "/")
        with open(pb_webm, "wb") as fh:
            fh.write(b"webm")

        ctx = ItemContext(Tab.SHOT, "seq010", "sh010")
        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                side_effect=lambda k, d=None: self.prefs_map.get(k, d),
            ),
            mock.patch(
                "openpypeline.core.util.review_player.launch_review_player",
                return_value=True,
            ) as mock_launch,
        ):
            launched = ops_actions.view_playblast(ctx)

        self.assertTrue(launched)
        mock_launch.assert_called_once_with([pb_webm])

    def test_view_playblast_returns_false_when_no_playblast_exists(self) -> None:
        """``ops_actions.view_playblast`` returns ``False`` when no playblast is on disk."""
        ctx = ItemContext(Tab.SHOT, "seq010", "sh020")
        with (
            mock.patch(
                "openpypeline.core.util.prefs.get_pref",
                side_effect=lambda k, d=None: self.prefs_map.get(k, d),
            ),
            mock.patch(
                "openpypeline.core.util.review_player.launch_review_player"
            ) as mock_launch,
        ):
            launched = ops_actions.view_playblast(ctx)

        self.assertFalse(launched)
        mock_launch.assert_not_called()

    def test_collect_sequence_playblasts_orders_shots_and_reports_missing(self) -> None:
        """``collect_sequence_playblasts`` collects existing playblasts in shot order."""
        pb_010 = os.path.join(self.shot_010, "playblast.mp4").replace("\\", "/")
        pb_030 = os.path.join(self.shot_030, "playblast.mov").replace("\\", "/")
        with open(pb_010, "wb") as fh:
            fh.write(b"mp4")
        with open(pb_030, "wb") as fh:
            fh.write(b"mov")

        with mock.patch(
            "openpypeline.core.util.prefs.get_pref",
            side_effect=lambda k, d=None: self.prefs_map.get(k, d),
        ):
            playblasts, missing = ops_review_sequence.collect_sequence_playblasts(
                "seq010"
            )

        self.assertEqual(playblasts, [pb_010, pb_030])
        self.assertEqual(missing, ["sh020"])


if __name__ == "__main__":
    unittest.main()
