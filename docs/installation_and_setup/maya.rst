Maya Installation and Setup
============================

This guide covers installing the current openPypeline Studio (OPS) Maya integration and creating an initial project. For tested Maya and Python versions, see the requirements in the `README <https://github.com/StephenAnimates/OpenPipeline/blob/master/README.md#-requirements>`_. For the current Maya integration status, see :doc:`/integrations/maya`.

OpenPypeline Studio is a locally installed framework for managing creative production projects and workflows. While designed for teams, it can also be used by a single artist on a single computer.

The Maya integration can publish advisory file-use notices in a project folder and warn when a scene appears to be in use or has changed on disk. These notices are **not distributed locks**: sync clients may update files asynchronously, and conflicting edits or overwrites can still occur. Teams should coordinate edits and verify sync status before relying on another artist's changes.

.. toctree::
   :maxdepth: 2

   downloading_and_installing_openPypeline_studio
   maya_project_setup
   run_OPS_setup_script
   create_join_ops_project_maya
   join_an_existing_ops_project
   start_using_ops
