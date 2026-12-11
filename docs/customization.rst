Customization
=============

OpenPypeline Studio (OPS) is designed to adapt to your studio's specific pipeline conventions, naming standards, and visual branding. This guide outlines how technical directors and production leads can customize project appearances, directory topologies, naming tokens, user rosters, and localization strings.

Custom Project Branding & Icons
-------------------------------

Project Icon (`openPypelineIcon.png`)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To customize the thumbnail image displayed for a project in the openPypeline Studio Project Selector and Project Manager:

1. Create a square graphic (e.g., your film's logo, game emblem, or mascot).
2. Name the file ``openPypelineIcon.png``.
3. Place the file directly in the **root folder** of that project (the directory containing ``.openpypeline/project.json``).

.. tip::

   **Icon Formatting Best Practices:**
   * **Dimensions:** 128x128, 256x256, or 512x512 pixels.
   * **Format:** PNG with a transparent background (alpha channel).
   * **Visual clarity:** Use bold silhouettes or high-contrast graphics that scale cleanly down to smaller UI thumbnail sizes.

UI Banner Customization
~~~~~~~~~~~~~~~~~~~~~~~

The default banner graphic shown in openPypeline headers is stored in ``openpypeline/resources/images/ops_banner.png``. Studios can replace or theme this banner to feature studio or production branding across artist workstations.

Custom Directory Topologies
---------------------------

Every studio organizes creative data differently. While openPypeline provides sensible production defaults, all directory locations can be customized per project in the **Project Manager** or directly inside ``.openpypeline/project.json``.

Configurable Folder Roles
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table:: Pipeline Folder Settings
   :widths: 25 30 45
   :header-rows: 1

   * - Setting
     - Default Relative Path
     - Production Purpose
   * - **Asset Library**
     - ``scenes/:term:`Assets <Asset>```
     - Root directory for all asset types (characters, props, sets).
   * - **Shot Scenes**
     - ``scenes``
     - Root directory for film sequences and shot files.
   * - **Textures**
     - ``sourceimages``
     - Textures, PBR bitmap sets, and paint files.
   * - **Scripts**
     - ``scripts``
     - Project-specific Python/MEL scripts and automation.
   * - **Renders**
     - ``images/renders``
     - Rendered sequence frames, playblasts, and slap comps.
   * - **Particles / Cache**
     - ``particles``
     - Geometry caches, Alembic point clouds, and simulations.
   * - **Archive**
     - ``archive``
     - Non-destructive backups of superseded Master files.
   * - **Deleted Items**
     - ``deleted``
     - Safe quarantine for removed :term:`Assets <Asset>` and :term:`Shots <Shot>`.

.. important::

   All folder paths in ``.openpypeline/project.json`` are stored as **strictly relative paths** from the project root. This ensures that when project folders are synchronized across artists (via Google Drive, Dropbox, Perforce, or SVN), paths resolve seamlessly on both macOS and Windows.

Customizing Department Components
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

:term:`Components <Component>` divide complex :term:`Assets <Asset>` and :term:`Shots <Shot>` into parallel department tasks. While the standard pipeline includes components like ``model``, ``rig``, and ``surface``, you can define any custom department names:

* **3D Animation:** ``layout``, ``blocking``, ``anim``, ``cleanup``
* **Creature Effects:** ``groom``, ``hair``, ``cloth``, ``muscles``
* **Look Development:** ``texture``, ``shading``, ``light``
* **Simulation & FX:** ``fx``, ``pyro``, ``fluids``, ``crowds``

.. _custom-naming-conventions:

Custom Naming Conventions & Tokens
----------------------------------

openPypeline Studio supports per-project token-based file naming via :mod:`openpypeline.core.util.naming`. Studios, solo artists, and student-based projects can choose built-in naming presets when creating a project, customize templates per project, or share custom presets across a team using ``openpypeline_naming.json``.

WIP and Master Naming Terms
~~~~~~~~~~~~~~~~~~~~~~~~~~~

In the Project Settings dialog (or via ``ProjectConfig``):

* **WIP Name Token:** Defaults to ``wip`` (e.g., ``hero_model_wip_0004.ma``). You can customize this to ``work``, ``dev``, ``edit``, or your studio's preferred term.
* **Master Name Token:** Defaults to ``master`` (e.g., ``hero_model.ma``). You can customize this to ``publish``, ``approved``, or ``release``.

Allowed Formats
~~~~~~~~~~~~~~~

By default, openPypeline offers standard production formats (``.ma``, ``.mb``, ``.usd``, ``.usda``, ``.abc``, ``.hip``, ``.spp``, ``.nk``). The active format is configured per project and automatically validated upon file saving.

Built-in Naming Presets
~~~~~~~~~~~~~~~~~~~~~~~

.. list-table:: Built-in Naming Convention Presets
   :widths: 20 35 45
   :header-rows: 1

   * - Preset Key
     - Display Label
     - Example Filenames
   * - ``classic`` *(Default)*
     - Classic openPipeline
     - ``shot01_wip_0001.ma``, ``shot01_shot.ma``, ``hermies_asset.ma``, ``shot01_playblast.mp4``
   * - ``production``
     - Studio Production
     - ``MP2601_sq01_shot01_ANIM_v01_ABA.ma``, ``MP2601_sq01_shot01.ma``, ``MP2601_character_hermies_MR.ma``
   * - ``custom``
     - Custom Templates
     - User-defined template strings stored directly in ``.openpypeline/project.json``

.. note::

   Empty optional tokens (such as ``{seq}`` in a project without sequences, or ``{task}`` when working at the shot or asset root) automatically collapse adjacent underscores so filenames never contain ``__``.

.. image:: _static/images/create_project_naming.png
   :alt: Create New Project dialog showing Project Code, Naming Preset, and live preview
   :align: center


Supported Template Tokens
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table:: Available File Naming Tokens
   :widths: 22 48 30
   :header-rows: 1

   * - Token
     - Description
     - Example Value
   * - ``{project}``
     - Uppercase project code set in Project Manager (falls back to the first 6 alphanumeric characters of the project name)
     - ``MP2601``
   * - ``{seq}``
     - Sequence name (``level1`` on the Shot tab)
     - ``sq01``
   * - ``{shot}``
     - Shot name (``level2`` on the Shot tab)
     - ``shot01``
   * - ``{type}``
     - Asset category/type (``level1`` on the Asset tab)
     - ``character``
   * - ``{asset}``
     - Asset name (``level2`` on the Asset tab)
     - ``hermies``
   * - ``{component}``
     - Full component or department name (``level3``)
     - ``animation``
   * - ``{task}``
     - 4-character uppercase abbreviation of ``{component}``
     - ``ANIM``
   * - ``{item}``
     - Deepest populated hierarchy name (``level3`` -> ``level2`` -> ``level1``)
     - ``shot01``
   * - ``{prefix}``
     - ``{parent}_{item}`` at depth 3, or ``{item}`` at depth 2
     - ``shot01_animation``
   * - ``{prefix_or_asset}``
     - ``{parent}_{item}`` at depth 3, or ``{item}_asset`` at depth 2
     - ``hermies_asset``
   * - ``{wip}`` / ``{master}``
     - Project WIP or master token from project settings
     - ``wip`` / ``master``
   * - ``{version}``
     - Integer version number (supports Python format specifiers such as ``v{version:02d}`` or ``{version:04d}``)
     - ``v01`` / ``0001``
   * - ``{initials}``
     - 2–4 character uppercase artist initials from **Global Settings** (or OS login)
     - ``ABA``

Using the Visual Naming Preset Builder
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To configure your initials and create reusable naming presets without editing JSON manually:

1. Open **Settings > Preferences...** in openPypeline Studio.
2. Under **Naming & Identity**:
   * Enter your 2–4 character **Artist Initials** (saved to ``ops_artistInitials``).
   * Click **Manage Naming Presets...** to open the Preset Builder dialog.
3. Click **New Preset...**, enter an identifier (such as ``episodic``), click token buttons to assemble your **Shot WIP**, **Shot Master**, **Asset WIP**, **Asset Master**, and **Playblast** templates, verify the live preview, and click **Save Preset**.

.. image:: _static/images/naming_preset_builder.png
   :alt: Naming Preset Builder dialog showing live filename previews
   :align: center


Sharing Presets via ``openpypeline_naming.json``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Presets saved in the **Preset Builder** are written atomically to ``openpypeline_naming.json`` inside your configured **Project Registry** directory (alongside ``openpypeline_projects.json`` and ``openpypeline_users.json``). openPypeline Studio monitors the file's modification timestamp and reloads presets automatically whenever new projects are created:

.. code-block:: json

   {
       "episodic": {
           "label": "Episodic Series",
           "shot_wip": "{project}_{seq}_{shot}_{task}_v{version:03d}_{initials}",
           "shot_master": "{project}_{seq}_{shot}_{task}_master",
           "asset_wip": "{project}_{type}_{asset}_{task}_v{version:03d}_{initials}",
           "asset_master": "{project}_{type}_{asset}_MR",
           "playblast": "{project}_{seq}_{shot}_{task}_v{version:03d}_{initials}",
           "asset_playblast": "{project}_{type}_{asset}_{task}_v{version:03d}_{initials}"
       }
   }

Pipeline developers can also register presets programmatically at startup via :func:`~openpypeline.core.util.naming.register_naming_preset`.

WIP and Master Naming Terms
~~~~~~~~~~~~~~~~~~~~~~~~~~~

In the Project Settings dialog (or via ``ProjectConfig``), you can customize the folder and token names used when templates reference ``{wip}`` or ``{master}``:

* **WIP Name Token:** Defaults to ``wip`` (for example, ``hero_model_wip_0004.ma`` under the *Classic openPipeline* preset). You can customize this to ``work``, ``dev``, ``edit``, or your studio's preferred term.
* **Master Name Token:** Defaults to ``master`` (for example, ``hero_model_master.ma`` when including ``{master}`` in a custom template). You can customize this to ``publish``, ``approved``, or ``release``.

.. note::

   File naming conventions are fully customizable per project. While the *Classic openPipeline* preset uses ``{wip}`` in WIP filenames and omits ``{master}`` from published filenames (producing ``hero_model.ma``), you can select the *Studio Production* preset or define any token order using **Custom Templates** or ``openpypeline_naming.json``.

Allowed Formats
~~~~~~~~~~~~~~~

By default, openPypeline offers standard production formats (``.ma``, ``.mb``, ``.usd``, ``.usda``, ``.abc``, ``.hip``, ``.spp``, ``.nk``). The active format is configured per project and automatically validated upon file saving.

Custom User Rosters & Team Management
-------------------------------------

OpenPypeline Studio supports both single-artist workstations and shared studio or classroom environments. While solo artists can configure their initials directly in **Global Settings** without maintaining a user list, studios and instructors managing shared machines or multi-artist productions can maintain a centralized artist roster and assign specific team members to each project.

Global User Roster (`openpypeline_users.json`)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


The global user list is stored alongside your project registry in ``openpypeline_users.json``. It defines the roster of artists available for assignment across all projects:

.. code-block:: json

   {
     "users": [
       "Stephen Studyvin",
       "Jane Lead",
       "Alex Animator",
       "Sam TD"
     ]
   }

Per-Project User Assignment
~~~~~~~~~~~~~~~~~~~~~~~~~~~

When creating or editing a project in the Project Manager, you can filter which artists from the global list are assigned to that specific production. The :term:`Project manifest` (``.openpypeline/project.json``) records only the participating team members, ensuring that user dropdowns in the UI remain uncluttered.

Localization & String Customization
-----------------------------------

All user-interface text, button labels, error alerts, and dialog titles are centralized in language dictionaries under ``openpypeline/resources/lang/``.

Customizing English Nomenclature
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If your studio prefers alternative terms (such as calling *WIPs* "Working Files" or *Masters* "Publishes"), you can customize values in ``openpypeline/resources/lang/en.json``:

.. code-block:: json

   {
     "btn_newProject": "Create New Project...",
     "btn_joinProject": "Join Existing Project...",
     "lbl_workshop": "Working File (WIP)",
     "lbl_master": "Production Master"
   }

Adding New Languages
~~~~~~~~~~~~~~~~~~~~

To localize openPypeline Studio for international teams (e.g., Spanish, French, Japanese):
1. Duplicate ``openpypeline/resources/lang/en.json``.
2. Name the new file with its two-letter language code (e.g., ``es.json``, ``fr.json``, ``ja.json``).
3. Translate the string values.
4. Set the preferred language code in ``~/.openpypeline/user_prefs.json``:

   .. code-block:: json

      {
        "ops_language": "es"
      }

See Also
--------

* :doc:`configuration`: Detailed technical specifications for :term:`Project manifests <Project manifest>` and user preferences.
* :doc:`production_workflows/index`: Detailed production guidelines for WIPs, Masters, and advisory locking.
* :doc:`perforce_setup`: Setting up cloud version control for distributed remote teams.
