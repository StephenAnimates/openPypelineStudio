The Mastering Workflow
======================

The mastering workflow is a non-destructive publishing process that separates daily creative iteration from approved production files. As outlined in :doc:`daily_iterations`, artists iterate inside numbered **WIP** files and publish a **Master** once a milestone is ready for downstream departments:

* **Asset Masters** (such as ``hermies_asset.ma`` or ``MP2601_character_hermies_MR.ma``) publish clean, self-contained characters, props, and environments so shot departments can reference them safely.
* **Shot Masters** (such as ``shot01_shot.ma`` or ``MP2601_sq01_shot01.ma``) publish approved layout, animation, or lighting stages for downstream caching, rendering, and compositing.

.. important::

   **The Golden Rule:** Never open or hand-edit a **Master** file directly. All creative development occurs in **WIP** files. When a :term:`WIP` is stable and approved, publish a new :term:`Master` from it.

When you click :guilabel:`Save Master...` in the **Currently Open** tab, openPypeline Studio executes a coordinated sequence:

1. **Saves an Incremented WIP:** Records a new numbered :term:`WIP` file from your active scene so your unedited working state is preserved.
2. **Archives the Previous Master:** Copies any existing Master file into the item's ``version/`` directory so every historical publish remains recoverable.
3. **Runs Scene Cleanup:** Executes any configured cleanup toggles and custom Python or MEL commands on the scene being published.
4. **Writes the :term:`Master` & Resumes Work:** Saves the updated :term:`Master` file at the item root and, by default, reopens your newly incremented :term:`WIP` so subsequent edits never contaminate the published Master.

Why Masters Use Static Filenames
--------------------------------

While :term:`WIP` iterations are numbered (for example, ``hermies_rig_wip_0001.ma`` or ``MP2601_character_hermies_RIG_v01_ABA.ma``), published Master files intentionally use a **static, unversioned filename** at the item root.

This is a core design principle of openPypeline Studio:

* **Insulated Artist Iteration:** Artists are free to test, experiment, and save dozens of daily :term:`WIP` versions without affecting other team members.
* **Seamless Downstream Updates:** Downstream scenes (such as rigs referencing models, or :term:`shots <Shot>` referencing rigs) link to the static Master file. Whenever a new Master is published, that file is replaced in place—and every shot referencing it automatically receives the latest upstream model or rig upon opening without manual repathing.

.. note::

   Master filenames follow the :term:`Active project`'s naming convention—for example, ``hermies_asset.ma`` and ``shot01_shot.ma`` under the *Classic openPipeline* preset, or ``MP2601_character_hermies_MR.ma`` and ``MP2601_sq01_shot01.ma`` under the *Studio Production* preset. See :doc:`../customization` to configure presets or custom templates.

The Save Master Switchboard
---------------------------

The **Save Master** dialog exposes several publishing options:

* **Import References:**

  - *For Asset Masters:* Importing references bakes referenced components (such as a model inside a rig) directly into the file so :term:`shots <Shot>` receive a single self-contained asset. Unloaded references prompt you to keep or remove them.
  - *For Shot Masters:* :term:`Shot` files generally **keep references live** so animated :term:`shots <Shot>` continuously receive updates from upstream asset Masters. Only import references when freezing a shot for final caching or rendering.

* **Delete Display Layers:** Automatically removes temporary artist display layers, leaving a clean Outliner hierarchy for rigging, lighting, and rendering.
* **Custom Master Command:** A custom Python or MEL command executed immediately before saving the Master.
* **Comment:** A publication note recorded in the item's history log and passed to version control.
* **Post-Master Action:** Choose whether to return to the incremented WIP (recommended) or open the Master file directly.

Non-Destructive Cleanup Scripts
-------------------------------

In animation pipelines, artists often need to retain construction history, input graphs, and un-frozen transforms in their working :term:`WIP` scenes for easy adjustments, while downstream departments require clean geometry with frozen transforms and zero history. Custom Master commands apply those cleanup steps strictly to the published Master without altering the artist's working WIP:

.. list-table:: Non-Destructive Mastering State Flow
   :widths: 22 43 35
   :header-rows: 1

   * - Stage
     - Scene File
     - Scene State
   * - **1. Pre-Publish**
     - Active WIP (e.g., ``v01``)
     - Retains construction history, pivot tweaks, and un-frozen transforms.
   * - **2. Archive**
     - ``version/`` archive copy
     - Preserves the previous Master snapshot before overwriting.
   * - **3. Master Publish**
     - Static Master (e.g., ``_MR.ma``)
     - Custom command freezes transforms and deletes history for downstream referencing.
   * - **4. Resume Work**
     - Incremented WIP (e.g., ``v02``)
     - Reopened automatically with full construction history intact.

Automating Scene Cleanup Before Mastering
-----------------------------------------

To run a cleanup script automatically every time an asset is mastered—and optionally expose that same cleanup as a manual Maya shelf button—save the function in a shared script module and reference it in the **Save Master** dialog.

1. Save the Helper Script
~~~~~~~~~~~~~~~~~~~~~~~~~

Create a Python file named ``master_cleanup.py`` inside your project's ``scripts/`` folder (or in your local Maya ``scripts/`` directory):

.. code-block:: python

   # master_cleanup.py — freeze transforms and delete history on polygon meshes
   import maya.cmds as cmds


   def clean_model_for_master():
       """Freeze transforms and clear construction history on all polygon meshes."""
       meshes = cmds.ls(type="mesh", long=True) or []
       transforms = list(
           {cmds.listRelatives(m, parent=True, fullPath=True)[0] for m in meshes}
       )
       if transforms:
           cmds.makeIdentity(
               transforms, apply=True, translate=True, rotate=True, scale=True
           )
           cmds.delete(transforms, constructionHistory=True)

2. Configure the Save Master Custom Command
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

1. Open your working :term:`WIP` scene in Maya and click :guilabel:`Save Master...` in the **Currently Open** tab.
2. In the :guilabel:`Custom Command` field, enter the call to your cleanup function:

   .. code-block:: text

      python("import master_cleanup; master_cleanup.clean_model_for_master()")

3. Complete the publish. openPypeline Studio runs the cleanup exclusively on the published Master, while your newly incremented :term:`WIP` retains its construction history intact.

Optional: Add as a Maya Shelf Button
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Artists can also add this exact cleanup routine to a custom Maya shelf to test or clean a mesh manually before publishing:

1. Open Maya's **Script Editor** (**Windows > General Editors > Script Editor**) and switch to a **Python** tab.
2. Paste the following snippet and highlight the text:

   .. code-block:: python

      import master_cleanup
      master_cleanup.clean_model_for_master()

3. Middle-mouse drag the highlighted code directly onto your active Maya shelf and choose **Python** when prompted.
4. *(Optional)* Right-click the new shelf icon and choose **Edit** to assign a custom label (such as ``Clean``) or icon.
