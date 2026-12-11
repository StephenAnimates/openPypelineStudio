"""
Sphinx configuration for openPypeline Studio documentation.

To regenerate the API reference pages, build the HTML documentation locally
with warnings treated as errors, and preview it on ``http://localhost:8000``::

    rm -f docs/openpypeline*.rst && sphinx-apidoc -f -o docs/ openpypeline/ && sphinx-build -b html -W --keep-going docs/ docs/_build/html
    python3 -m http.server 8000 --directory docs/_build/html
"""


from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "tests"))

project = "openPypeline Studio"
copyright = "2026, openPypeline Contributors"
author = "openPypeline Contributors"
release = "2.0.0-beta"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "myst_parser",
]

# Enable copy button on code blocks if installed
try:
    import sphinx_copybutton  # noqa: F401
    extensions.append("sphinx_copybutton")
except ImportError:
    pass

# DCC SDKs and Qt are provided by host applications, not the docs build environment.
autodoc_mock_imports = [
    "maya",
    "nuke",
    "hou",
    "bpy",
    "unreal",
    "PySide6",
    "PySide2",
]
autodoc_member_order = "bysource"
autodoc_typehints = "description"

# Napoleon docstring configuration
napoleon_google_docstring = True
napoleon_numpy_docstring = False
napoleon_include_init_with_doc = True

# Intersphinx mapping for Python stdlib cross-references
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}
intersphinx_timeout = 10

# MyST Markdown parser options
myst_heading_anchors = 3
myst_enable_extensions = [
    "colon_fence",
]

root_doc = "index"
templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "venv", "env"]
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

html_theme = "sphinx_rtd_theme"
html_title = f"{project} {release}"
html_logo = "_static/logo.svg"
html_favicon = "_static/logo.svg"
html_static_path = ["_static"]
html_context = {
    "docs_repo_url": "https://github.com/StephenAnimates/OpenPipeline",
    "docs_repo_branch": "master",
    "display_vcs_links": False,
}
html_css_files = ["custom.css"]
html_js_files = [
    'kbd_tooltips.js',
    'image-lightbox.js',
    'theme_toggle.js',
    'glossary_tooltips.js',
]

html_theme_options = {
    "logo_only": False,
    "navigation_depth": 4,
    "collapse_navigation": False,
    "style_external_links": True,
}

tippy_anchor_parent_selector = "div.rst-content"
tippy_tip_selector = "figure, table, img, p, aside, div.admonition, div.literal-block-wrapper, dd"
tippy_add_class = "has-tippy"
