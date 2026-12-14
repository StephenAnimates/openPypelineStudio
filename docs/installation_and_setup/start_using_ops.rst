Start Using openPypeline Studio
================================

Once :program:`openPypeline Studio` is installed and your initial project is configured, you do not need to run the setup script again.

Launching Daily Production Workflows
------------------------------------

Launch the main :program:`openPypeline Studio` user interface at any time by running the following code snippet, which imports Maya's openPypeline loader and calls ``openPypeline()`` to open the main interface.

.. code-block:: python

   from openpypeline.app.maya import loader
   loader.openPypeline()

Create a Maya Shelf Button
--------------------------

There are two ways to create a :dfn:`Maya Shelf` button in Maya that will launch :program:`openPypeline Studio`. The first method is to drag and drop the Python snippet from the :guilabel:`Script Editor` to the shelf. The second method is to create a new shelf button in the :guilabel:`Shelf Editor`.

To Create a Maya Shelf Button
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

   1. Select the Maya shelf where you want the button to appear (the Custom shelf is a good choice).
   2. Open the :guilabel:`Script Editor` window (:menuselection:`Windows` > :menuselection:`General Editors` > :menuselection:`Script Editor`).
   3. In the Script Editor, choose :menuselection:`Tabs` > :menuselection:`New Tab`. In the :guilabel:`Source Type` window, choose :guilabel:`Python`.
   4. Copy the launch code from above and paste it into the new Python tab.
   5. Select the launch code in the Script Editor.
   6. :kbd:`MMB` + drag the selected code to the shelf you chose in step 1. On macOS, hold down :kbd:`Option` while dragging to create a new shelf button.
   7. Maya will prompt you to **Save script to shelf as type**. Click the :guilabel:`Python` button.
   8. Right-click the new shelf button and choose :guilabel:`Edit` to open the :guilabel:`Shelf Editor`.
   9. Choose the :guilabel:`Shelves` tab and select the shelf where you created the button. Which is **Custom** if you followed the steps above.
   10. In the :guilabel:`Rename Field`, enter ``openPypeline Studio``.
   11. Optionally, to add a tooltip, enter ``Start up openPypeline Studio`` in the :guilabel:`Tooltip` field. The tooltip appears when a user hovers over the shelf button.
   12. Click :guilabel:`Save All Shelves` to save the new shelf button.

To create a shelf button from the Maya Shelf Editor
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

   1. Open the :guilabel:`Script Editor` window (:menuselection:`Windows` > :menuselection:`General Editors` > :menuselection:`Script Editor`).
   2. In the Script Editor, choose :menuselection:`Tabs` > :menuselection:`New Tab`. In the :guilabel:`Source Type` window, choose :guilabel:`Python`.
   3. Copy the launch code from above and paste it into the new Python tab.
   4. Open the :guilabel:`Shelf Editor` by clicking the gear icon to the left of the Maya shelf and choosing :guilabel:`Shelf Editor`.
   5. In the Shelf Editor, click the :guilabel:`Shelves` tab and select the shelf where you want the button to appear. Click :guilabel:`New Item`.

      * In the :guilabel:`Rename Field`, enter :guilabel:`openPypeline Studio`.
      * To assign an icon, click the :guilabel:`Folder` button beside the :guilabel:`Icon Name` field. In the file browser, navigate to the ``images`` folder in the openPypeline Studio installation directory and select the openPypeline Studio icon.
      * To add a tooltip, enter ``Start up openPypeline Studio`` in the :guilabel:`Tooltip` field. The tooltip appears when a user hovers over the shelf button.
      * Click the :guilabel:`Command` tab.
      * Select the :guilabel:`Python` radio button beside :guilabel:`Language`.
      * Paste the launch code into the command field below the language options.
      * Click :guilabel:`Save All Shelves` to save the new shelf button.

.. figure:: /_static/images/maya_shelf_editor.png
   :alt: The Maya Shelf Editor window showing the button creation dialog with the Python code pasted into the command field.
   :width: 300px
   :align: right

   The :guilabel:`Shelf Editor` window showing the button creation dialog with the Python code pasted into the command field.

Troubleshooting Common Launch Issues
------------------------------------

1. ModuleNotFoundError: the package is not on Maya’s Python path.
2. If the Setup dialog does not appear, confirm that setup completed for the current Maya installation.
3. If the wrong project opens, verify the :term:`Active project` or re-run project selection.
4. If the openPypeline Studio UI does not appear, confirm Maya is using the supported Python/PySide environment.

.. rubric:: Next Steps

Now that your project environment is running, you can begin production work. See the following guides for more information:

* **Learn Production Workflows:** Explore :doc:`/production_workflows/index` for a complete walkthrough of daily :term:`WIP` iteration, non-destructive :term:`Master` publishing, and parallel component workflows.
* **Explore Host Integrations:** See :doc:`/integrations/index` for application-specific guides covering Maya, Houdini, Nuke, Adobe Substance 3D Painter, Maxon ZBrush, and Unity.
* **Pipeline Administration:** If you are a technical director or project lead, see :doc:`/configuration` and :doc:`/customization` to tailor naming tokens, directory structures, and user rosters.