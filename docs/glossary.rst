Glossary
========

.. glossary::
   :sorted:

   Active project
      The project currently selected for the running openPypeline Studio session. Its name and resolved folder paths are stored in the local user preferences.

   Add-on
      A standard Python module discovered by the **Tools** menu loader. An add-on exposes a zero-argument ``run()`` function and may define ``ADDON_NAME``, ``ADDON_ENABLED``, and ``ADDON_TOOLTIP`` metadata.

   Asset
      A distinct production entity, such as a character, prop, set, or vehicle.

   Asset Type
      A top-level category used to organize assets, such as characters, props, sets, or vehicles.

   Component
      A functional subdivision of an asset, such as modeling, rigging, shading, or grooming. Components let specialists work on different parts of an asset in parallel.

   DCC
      Short for Digital Content Creation application. openPypeline uses host integrations for applications such as Maya, Houdini, Nuke, Substance 3D Painter, ZBrush, and Unity.

   Host adapter
      The host-specific file and scene integration loaded by :class:`~openpypeline.ops_engine.OpsEngine`. It contains DCC API calls such as opening, saving, referencing, and exporting scenes while core pipeline logic remains host-agnostic.

   ItemContext
      A typed context object that identifies an asset or shot hierarchy location using a tab and up to three levels. It provides a consistent interface for core file, naming, and workflow operations.

   Master
      An approved production scene published from a WIP for review, scene referencing, or downstream work. Continue creative development in a WIP rather than editing a Master directly.

   Maya project/workspace
      The directory Maya treats as its current project. openPypeline Studio normally uses this directory as the project root as well.

   Naming preset
      A named set of file naming templates and tokens used to generate WIP, Master, and playblast filenames. Presets can be built-in or custom and are configured per project.

   openPypeline project
      A project configured by openPypeline Studio with a :term:`Project Manifest <Project manifest>` and pipeline folders. By default, its root is the current Maya workspace; it can be set to a different directory.

   openPypeline Studio
      The host-neutral pipeline framework and application UI for managing project structure, scene versioning, assets, shots, publishing, and review workflows.

   OpsEngine
      The central dispatcher that detects the active host application and loads the matching host file adapter.

   Playblast
      A recorded movie or image-sequence preview of a viewport or scene state. openPypeline stores playblasts in the selected item folder and can launch them in a configured review player or the operating system's default player.

   Project Manifest
      The file that stores project configuration in an openPypeline project and defines the project’s directory topology, naming tokens, and other production settings. The manifest is stored in the ``.openpypeline`` folder at the project root. ``.openpypeline/project.json`` is the main manifest file, and ``.openpypeline/project.local.json`` is an optional local override.

   Project registry
      The local ``openpypeline_projects.json`` file containing the list of projects registered with openPypeline Studio. Its location is configured during Maya setup.

   Review Player
      A configured external application used to open playblasts. OpenPypeline supports Open RV and Autodesk RV, or falls back to the operating system's default media player.

   Sequence
      A logical grouping of shots, such as ``sq01``.

   Shot
      A unit within a sequence where assets are animated, lit, or rendered.

   WIP (Work in Progress)
      The working scene file artists iterate on daily. WIP files are versioned; an approved WIP can be published as a Master.

   Advisory file-use notice
      A warning that a scene appears to be in use or has changed on disk. It is not a distributed lock, so teams still need to coordinate edits and verify synchronization.
