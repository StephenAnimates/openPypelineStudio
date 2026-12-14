Daily Iterations (WIPs)
=======================

Day-to-day production work in openPypeline Studio revolves around saving incremental **Work-in-Progress (WIP)** iterations for **:term:`assets <Asset>`** and **:term:`shots <Shot>`**, capturing visual previews for dailies review, and publishing approved **Masters** downstream. While shot layout and animation can begin using proxy or early blockout geometry before an asset is finished, initial progress on characters, props, and environments must be published as a **Master** before those :term:`assets <Asset>` can be referenced into :term:`shots <Shot>`.

Once an asset or shot is opened from the **Asset Browser** or **Shot Browser**, the **Currently Open** tab provides your primary iteration, preview, and publishing controls.

.. image:: ../_static/images/main_ui.png
   :alt: openPypeline Studio Currently Open tab showing active shot details and actions
   :align: center

.. note::

   Example filenames on this page reflect the *Classic openPipeline* naming preset (such as ``hermies_rig_wip_0001.ma``) and the *Studio Production* preset (such as ``MP2601_character_hermies_RIG_v01_ABA.ma``). File naming conventions can be configured per project using built-in presets or custom token templates—see :ref:`Custom Naming Conventions & Tokens <custom-naming-conventions>` in :doc:`../customization`.

Asset Workflow: Iterating & Mastering for Shots
-----------------------------------------------

Assets (characters, props, environments, and vehicles) are developed independently in the **Asset Browser** and published as clean, self-contained **Master** files so downstream shot departments can reference them safely.

.. image:: ../_static/images/main_ui_assets.png
   :alt: openPypeline Studio Asset Browser tab showing asset types, assets, and components
   :align: center

1. **Open or Create an Asset Component:** Select an asset type, asset, and department component (such as ``model``, ``rig``, or ``surface``) in the **Asset Browser** and open the latest :term:`WIP` (or create a new one).
2. **Save Incremental WIPs:** Click :guilabel:`Save WIP...` in the **Currently Open** tab to save the next numbered iteration (for example, ``hermies_rig_wip_0001.ma`` -> ``hermies_rig_wip_0002.ma``, or ``MP2601_character_hermies_RIG_v01_ABA.ma`` -> ``v02``). Enter a concise artist comment describing your changes for the item's history log.
3. **Capture Viewport Thumbnails:** Click :guilabel:`Take Snapshot` to capture a viewport preview image (``preview.jpg``). Viewport snapshots are primarily used on :term:`assets <Asset>` (and initial shot staging) so leads and animators can visually identify models and rigs in the **Preview** panel across all browser tabs.
4. **Master the Asset for Shots:** When an asset reaches a milestone ready for layout or animation, click :guilabel:`Master...` (or publish the component master). openPypeline Studio archives the previous master and writes the clean production master (such as ``hermies_rig.ma`` or ``MP2601_character_hermies_MR.ma``) that shots reference.

Shot Workflow: Assembling Assets & Animating
--------------------------------------------

Once initial asset masters exist, sequence and shot work begins in the **Shot Browser** (such as ``layout``, ``anim``, ``fx``, or ``light``).

.. image:: ../_static/images/main_ui_shots.png
   :alt: openPypeline Studio Shot Browser tab showing sequences, shots, and components
   :align: center

1. **Start a Shot & Reference Mastered Assets:** Open or create a shot component in the **Shot Browser**. Use the **Asset Browser**'s :guilabel:`Reference` action to bring published character, prop, and environment masters into the shot scene. When an asset is updated and re-mastered later in production, shots referencing that master receive the updated rig or model automatically.
2. **Iterate Shot WIPs:** As blocking, animation, or lighting progresses, click :guilabel:`Save WIP...` to record numbered iterations (for example, ``shot01_anim_wip_0001.ma`` or ``MP2601_sq01_shot01_ANIM_v01_ABA.ma``) with production notes.
3. **Record Viewport Playblasts:** While static snapshots work well for :term:`assets <Asset>` and initial shot staging, animated shots rely on **playblasts** (also referred to as *flipbooks* or *viewport previews* in other DCCs) for motion and timing dailies.

Playblasts and Dailies Review
-----------------------------

OpenPypeline Studio records and reviews viewport playblasts in whatever movie container or image sequence format your host DCC is configured to output, and supports launching **Open RV** or **Autodesk RV** directly from the UI.

Recording Playblasts
~~~~~~~~~~~~~~~~~~~~

1. Open the animated shot (or turntable asset) you want to capture in your DCC.
2. Configure your preferred format and codec in your host's playblast settings (in Maya, **Windows > Playblast > Option Box** supports ``avfoundation`` ``.mp4``/``.mov``, ``avi``, ``webm``, and numbered ``image`` sequences).
3. In the **Currently Open** tab of openPypeline Studio, click :guilabel:`Rec Playblast`.

OpenPypeline Studio saves the playblast inside the item's folder using the :term:`Active project`'s naming convention (for example, ``shot01_anim_playblast.mp4`` or ``MP2601_sq01_shot01_ANIM_v02_ABA.mp4``) and automatically detects the newest recording across formats and operating systems.

Viewing Playblasts in Open RV / RV
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **Single Item Review:** Click :guilabel:`View Playblast` in the **Currently Open** tab, **Asset Browser**, or **Shot Browser** to launch the selected item's latest playblast.
* **Player Resolution:** When a **Review Player** executable is configured in **Global Settings**, openPypeline Studio launches Open RV or Autodesk RV directly (passing movie files or ``#``-padded image sequence masks such as ``MP2601_sq01_shot01_ANIM_v02_ABA.####.exr``). When left blank, it falls back to your operating system's default media player.

:term:`Sequence` Dailies Review
~~~~~~~~~~~~~~~~~~~~~~~

To review an entire sequence in editorial order inside a single Open RV session:

1. *(Optional)* Select the target sequence in the **Shot Browser** tab.
2. Open **Tools > Core Add-ons > Sequence Dailies Review**.
3. If no sequence is selected and multiple sequences exist in the project, choose the sequence from the prompt.

OpenPypeline Studio gathers the latest playblast for every shot in the sequence (skipping shots without a playblast) and loads all clips together into Open RV for continuous playback, wipe comparisons, and frame-by-frame review.

Reviving Earlier Versions
-------------------------

If creative direction changes or you need to inspect an earlier iteration on either an asset or a shot, click :guilabel:`Revive...`:

1. A version browser opens displaying all numbered WIP files alongside their saved artist comments and timestamps.
2. Select an earlier version to inspect or restore.
3. openPypeline Studio saves the revived file as the *latest* incremented WIP, ensuring older versions remain non-destructively preserved in history.
