Installation and Setup
======================

This page is the starting point for installing and setting up openPypeline Studio (OPS). The intended structure is to document common installation for the shared core, including headless use, separately from setup inside a specific host application. The headless installation workflow is planned, but its requirements and steps have not yet been defined.

General / Headless Installation (Planned)
-----------------------------------------

A host-neutral installation path for using OPS without a DCC application is planned. Once its requirements and workflow are established, this section will contain the general installation instructions. Until then, use the host-specific guide for the supported application.

Current Host Status
-------------------

.. note::

   Maya is currently the only host with a confirmed and tested installation. Houdini, Nuke, and headless installation workflows are not yet confirmed.

* **Maya — supported:** See :doc:`/integrations/maya` for the tested requirements and installation, project setup, and launch instructions.
* **Houdini — in development:** Integration work is underway; installation instructions will be published when a supported workflow is ready. See :doc:`/integrations/houdini` for current integration details.
* **Nuke — in development:** Integration work is underway; installation instructions will be published when a supported workflow is ready. See :doc:`/integrations/nuke` for current integration details.

For the full support and capability matrix, see :doc:`/integrations/index`.

Consistent Host Guides
----------------------

Each supported host will have its own setup guide linked from this page. These guides will follow a consistent pattern for tested application and runtime versions, host-specific prerequisites and configuration, creating or joining a project, and launching OPS. Common and headless installation instructions will be documented separately from these host-specific steps. Instructions will be published as each host's integration and workflows are validated; see :doc:`/integrations/index` for the support criteria.

For workflow and production guidance, see :doc:`/production_workflows/index`. For a feature overview, see the `README <https://github.com/StephenAnimates/OpenPipeline/blob/master/README.md>`_.

.. toctree::
   :maxdepth: 2
   :caption: Host-Specific Setup

   maya
