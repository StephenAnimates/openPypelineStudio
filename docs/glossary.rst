Glossary
========

.. glossary::
   :sorted:

   Active project
      The project currently selected in openPypeline Studio. Its name and folder locations are saved in the local user preferences.

   Add-on
      An optional Python tool listed in the **Tools** menu. An add-on provides a ``run()`` function that starts the tool when selected.

   Asset
      A single :term:`Entity` in a project that is added to a :term:`Shot` such as a character, prop, set, or vehicle.

   Asset Type
      A top-level category used to organize assets, such as characters, props, sets, or vehicles.

   Component
      A department or task area within an asset, such as modeling, rigging, shading, or grooming. Components let artists work on different parts of an asset in parallel.

   DCC
      Short for Digital Content Creation application. This means a creative software application such as Maya, Houdini, Nuke, Substance 3D Painter, ZBrush, or Unity.

   Entity
      A generic production item—currently either an :term:`Asset` or :term:`Shot`—that is registered in an openPypeline project and has a corresponding folder on disk.

   Host adapter
      The integration that connects openPypeline to a specific creative application. It handles application-specific actions such as opening, saving, referencing, and exporting scenes.

   ItemContext
      An internal description of where an asset or shot appears in the project hierarchy. It records the selected tab and up to three hierarchy levels so file, naming, and workflow operations use the same location.

   Master
      An approved production scene published from a :term:`WIP` for review, scene referencing, or downstream work. Continue creative development from the latest WIP instead of editing a Master directly.

   Maya project/workspace
      The directory Maya treats as its current project. openPypeline Studio normally uses the same directory as the openPypeline project root.

   Naming preset
      A named collection of filename templates used to generate :term:`WIP`, :term:`Master`, and playblast filenames. Presets can be built-in or custom and are configured for each project.

   openPypeline project
      A project managed by openPypeline Studio. It has a :term:`Project Manifest <Project manifest>` and a set of pipeline folders. By default, its root is the current Maya workspace, but it can be set to another directory.

   openPypeline Studio
      The application used to manage project folders, scene versions, assets, shots, publishing, and review workflows across supported creative applications.

   OpsEngine
      The central component that detects the active creative application and loads its matching integration.

   Playblast
      A recorded movie or image-sequence preview of a scene. openPypeline stores playblasts in the selected item folder and opens them in a configured review player or the operating system's default player.

   Project Manifest
      The configuration file for an openPypeline project. It defines the project’s folder structure, naming tokens, and other production settings. The main manifest is ``.openpypeline/project.json`` at the project root; ``.openpypeline/project.local.json`` is an optional local override.

   Project registry
      The local ``openpypeline_projects.json`` file that lists projects registered with openPypeline Studio. Its location is configured during Maya setup.

   Review Player
      An external application configured to open playblasts. OpenPypeline supports Open RV and Autodesk RV, or uses the operating system's default media player.

   Sequence
      A series of connected shots, sometimes also known as a scene.

   Shot
      A continuous series of frames without interruption. Usually this is a single file placed in a sequence (scene) where assets are animated, lit, or rendered. This can also be identified by its framing and size, such as wide, medium, or close-up shot, or by the camera angle, such as low or high, as well as movement, such as a pan, tilt, or dolly.

   WIP
       Work in Progress (WIP) is a project file artists update during production. WIP files are versioned, and an approved WIP can be published as a :term:`Master`.

   Advisory file-use notice
      A warning that a scene appears to be in use or has changed on disk. It is not a distributed lock, so artists still need to coordinate edits and check synchronization.
