Start Using openPypeline Studio
================================

Once openPypeline Studio is installed and your initial project is configured, you do not need to run the setup script again. 

Daily Launch Shortcut
---------------------

Launch the main openPypeline Studio user interface at any time by running:

.. code-block:: python

   from openpypeline.app.maya import loader
   loader.openPypeline()

.. tip::

   **To Create a Maya Shelf Button:**
   1. Select the Maya shelf where you want the button to appear (the Custom shelf is a good choice).
   2. Open the **Script Editor** window (:menuselection:`Windows` > :menuselection:`General Editors` > :menuselection:`Script Editor`).
   3. Select the Python snippet in Maya's Script Editor.
   4. :kbd:`MMB` (Middle Mouse Button) + Drag the code to the shelf. On macOS you can hold down the :kbd:`Option` key while dragging to create a new shelf button.
   5. You will be prompted to **Save script to shelf as type**, click the :guilabel:`Python` button.
   5. In the **Shelf Button Editor**, enter a name for the button and click :guilabel:`Accept`.

   Alternatively, a shelf button can be created from the **Shelf Editor**.
   1. Select the code in the **Script Editor** window and copy it.
   2. Create a new shelf button by clicking the gear icon on the left side of the shelf and selecting :menuselection:`Shelf Editor`.
   3. In the **Shelf Editor**, in the **Shelves** tab, on the right side, click the :menuselection:`New Item` button, and:
      A. In the :guilabel:`Rename Field`, change the name to **openPypeline Studio**. Optionally, change the icon by clicking the :guilabel:`Folder` button to the right of Icon Name and selecting the **openPypeline Studio** icon which is located in the images folder of the openPypeline Studio installation folder in the Maya script folder. You can create a tooltip by entering **Start up openPypeline Studio** in the :guilabel:`Tooltip` field. The tooltip will appear when the user hovers over the button.
      B. Click the **Command** tab.
      C. Click the :menuselection:`Python` radio button at the top to the right of :guilabel:`Language`.
      D. In the field below (the empty space), paste the code from the Script Editor into it.

.. figure:: /_static/images/maya_shelf_editor.png
   :alt: The Maya Shelf Editor window showing the button creation dialog with the Python code pasted into the command field.
   :width: 300px
   :align: center

   The Maya Shelf Editor window showing the button creation dialog with the Python code pasted into the command field.

.. rubric:: Next Steps

Now that your project environment is running, you can begin production work. See the following guides for more information:

* **Learn Production Workflows:** Explore :doc:`/production_workflows/index` for a complete walkthrough of daily WIP iteration, non-destructive Master publishing, and parallel component workflows.
* **Explore Host Integrations:** See :doc:`/integrations/index` for application-specific guides covering Maya, Houdini, Nuke, Adobe Substance 3D Painter, Maxon ZBrush, and Unity.
* **Pipeline Administration:** If you are a technical director or project lead, see :doc:`/configuration` and :doc:`/customization` to tailor naming tokens, directory structures, and user rosters.