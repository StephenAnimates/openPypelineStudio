"""Token-based file naming formatter and extensible preset registry.

Resolves work-in-progress, published master, archived version, and playblast filenames from :class:`~openpypeline.core.models.ItemContext` coordinates, active project naming templates, and user preferences.

:File: naming.py
:License: Apache License 2.0 (Apache-2.0)
"""

import getpass
import json
import logging
import os
import re
import tempfile
from typing import Any

from openpypeline.core.models import ItemContext, Tab
from openpypeline.core.util import prefs

logger = logging.getLogger("openPypeline.naming")

#: Filename used for shared user- and studio-defined naming presets.
NAMING_PRESETS_FILENAME: str = "openpypeline_naming.json"

#: Keys of built-in presets that cannot be overwritten by JSON preset files.
BUILTIN_PRESET_KEYS: frozenset[str] = frozenset({"classic", "production"})

#: Cache state ``(filepath, mtime)`` for automatic JSON preset reloading.
_LOADED_PRESETS_STATE: tuple[str, float] = ("", -1.0)

#: Built-in naming convention presets. New presets can be added via
#: :func:`register_naming_preset`.
NAMING_PRESETS: dict[str, dict[str, str]] = {
    "classic": {
        "label": "Classic openPipeline",
        "shot_wip": "{prefix}_{wip}_{version:04d}",
        "shot_master": "{item}_shot",
        "asset_wip": "{prefix}_{wip}_{version:04d}",
        "asset_master": "{prefix_or_asset}",
        "playblast": "{prefix}_playblast",
    },
    "production": {
        "label": "Studio Production",
        "shot_wip": "{project}_{seq}_{shot}_{task}_v{version:02d}_{initials}",
        "shot_master": "{project}_{seq}_{shot}",
        "asset_wip": "{project}_{type}_{asset}_{task}_v{version:02d}_{initials}",
        "asset_master": "{project}_{type}_{asset}_MR",
        "playblast": "{project}_{seq}_{shot}_{task}_v{version:02d}_{initials}",
        "asset_playblast": "{project}_{type}_{asset}_{task}_v{version:02d}_{initials}",
    },
}


def register_naming_preset(
    key: str,
    label: str,
    templates: dict[str, str],
) -> None:
    """Register a custom naming convention preset in :data:`NAMING_PRESETS`.

    Allows studio TDs and external add-ons to add new selectable naming presets without modifying core framework modules.

    :param key: Unique lowercase preset identifier (for example, ``"episodic"``).
    :param label: Human-readable display label shown in Project Manager UIs.
    :param templates: Mapping containing ``shot_wip``, ``shot_master``, ``asset_wip``, ``asset_master``, and optional ``playblast`` / ``asset_playblast`` format strings.
    :raises ValueError: If ``key`` is empty or required template keys are missing.
    """
    normalized_key = key.strip().lower()
    if not normalized_key:
        raise ValueError("Naming preset key cannot be empty.")

    required = {"shot_wip", "shot_master", "asset_wip", "asset_master"}
    missing = required - set(templates.keys())
    if missing:
        raise ValueError(
            f"Naming preset '{normalized_key}' is missing required keys: {sorted(missing)}"
        )

    entry = {"label": label.strip() or normalized_key.title(), **templates}
    entry.setdefault("playblast", templates["shot_wip"])
    entry.setdefault("asset_playblast", templates["asset_wip"])
    NAMING_PRESETS[normalized_key] = entry


def get_naming_presets_file() -> str:
    """Return the normalized path to ``openpypeline_naming.json``, or ``""`` if unset.

    Resolves the shared configuration directory from the ``ops_projectFilePath`` user preference (the same directory holding ``openpypeline_projects.json``).

    :returns: Normalized path to ``openpypeline_naming.json``, or an empty string when ``ops_projectFilePath`` is not configured.
    """
    proj_path = prefs.get_pref("ops_projectFilePath", "")
    if not proj_path or str(proj_path).strip() in ("", "Not Set"):
        return ""
    return os.path.join(str(proj_path), NAMING_PRESETS_FILENAME).replace("\\", "/")


def read_custom_naming_presets() -> dict[str, dict[str, str]]:
    """Read user-defined naming presets from ``openpypeline_naming.json``.

    Supports both a top-level dictionary mapping preset keys to template dictionaries and a wrapped ``{"presets": {...}}`` JSON object.

    :returns: Dictionary of valid custom preset definitions.
    :raises ValueError: If the JSON file is malformed or has an invalid root type.
    """
    presets_file = get_naming_presets_file()
    if not presets_file or not os.path.isfile(presets_file):
        return {}

    try:
        with open(presets_file, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Could not read naming presets file '{presets_file}': {error}"
        ) from error

    if not isinstance(raw, dict):
        raise ValueError(
            f"Naming presets file must contain a JSON object: '{presets_file}'"
        )

    entries = raw.get("presets", raw) if "presets" in raw and isinstance(raw["presets"], dict) else raw
    loaded: dict[str, dict[str, str]] = {}
    for key, spec in entries.items():
        if not isinstance(key, str) or not isinstance(spec, dict):
            continue
        norm_key = key.strip().lower()
        if not norm_key or norm_key in BUILTIN_PRESET_KEYS or norm_key == "custom":
            continue
        clean_spec = {
            str(k): str(v) for k, v in spec.items() if isinstance(v, str)
        }
        loaded[norm_key] = clean_spec
    return loaded


def load_custom_naming_presets(force: bool = False) -> dict[str, dict[str, str]]:
    """Synchronize :data:`NAMING_PRESETS` with ``openpypeline_naming.json``.

    Tracks the file path and modification timestamp so repeated calls during filename formatting incur no extra disk I/O unless the file changes or
    ``ops_projectFilePath`` switches.

    :param force: When ``True``, bypasses the ``mtime`` cache and reloads from disk.
    :returns: Dictionary of custom presets currently loaded from JSON.
    """
    global _LOADED_PRESETS_STATE

    presets_file = get_naming_presets_file()
    current_mtime = (
        os.path.getmtime(presets_file)
        if presets_file and os.path.isfile(presets_file)
        else -1.0
    )

    if not force and _LOADED_PRESETS_STATE == (presets_file, current_mtime):
        return {
            k: v for k, v in NAMING_PRESETS.items() if k not in BUILTIN_PRESET_KEYS
        }

    # Remove previously JSON-loaded presets before re-registering current entries
    for existing_key in list(NAMING_PRESETS.keys()):
        if existing_key not in BUILTIN_PRESET_KEYS:
            del NAMING_PRESETS[existing_key]

    loaded: dict[str, dict[str, str]] = {}
    if current_mtime >= 0.0:
        try:
            raw_presets = read_custom_naming_presets()
            for key, spec in raw_presets.items():
                try:
                    register_naming_preset(
                        key=key,
                        label=spec.get("label", key.title()),
                        templates=spec,
                    )
                    loaded[key] = NAMING_PRESETS[key]
                except ValueError as error:
                    logger.warning(
                        "Skipping invalid naming preset '%s' in %s: %s",
                        key,
                        presets_file,
                        error,
                    )
        except ValueError as error:
            logger.error("%s", error)

    _LOADED_PRESETS_STATE = (presets_file, current_mtime)
    return loaded


def save_custom_naming_presets(presets: dict[str, dict[str, str]]) -> bool:
    """Atomically write custom naming presets to ``openpypeline_naming.json``.

    Validates each preset before writing via a temporary file and atomic replace, then refreshes :data:`NAMING_PRESETS` in memory.

    :param presets: Mapping of preset keys to template dictionaries.
    :returns: ``True`` if the file was saved successfully, ``False`` otherwise.
    """
    presets_file = get_naming_presets_file()
    if not presets_file:
        logger.error("Project configuration folder is unset; cannot save naming presets.")
        return False

    sanitized: dict[str, dict[str, str]] = {}
    for key, spec in presets.items():
        norm_key = str(key).strip().lower()
        if not norm_key or norm_key in BUILTIN_PRESET_KEYS or norm_key == "custom":
            continue
        required = {"shot_wip", "shot_master", "asset_wip", "asset_master"}
        if not required.issubset(spec.keys()):
            raise ValueError(
                f"Preset '{norm_key}' is missing required template keys."
            )
        sanitized[norm_key] = {
            "label": str(spec.get("label", norm_key.title())).strip() or norm_key.title(),
            "shot_wip": str(spec["shot_wip"]).strip(),
            "shot_master": str(spec["shot_master"]).strip(),
            "asset_wip": str(spec["asset_wip"]).strip(),
            "asset_master": str(spec["asset_master"]).strip(),
            "playblast": str(spec.get("playblast") or spec["shot_wip"]).strip(),
            "asset_playblast": str(
                spec.get("asset_playblast") or spec["asset_wip"]
            ).strip(),
        }

    temporary_path = None
    try:
        os.makedirs(os.path.dirname(presets_file), exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=os.path.dirname(presets_file),
            prefix=".naming.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            temporary_path = tmp_file.name
            json.dump(sanitized, tmp_file, indent=4)
            tmp_file.write("\n")
        os.replace(temporary_path, presets_file)
    except (OSError, TypeError) as error:
        if temporary_path and os.path.exists(temporary_path):
            try:
                os.remove(temporary_path)
            except OSError:
                pass
        logger.error("Failed to save naming presets at %s: %s", presets_file, error)
        return False

    load_custom_naming_presets(force=True)
    return True


def get_available_presets() -> list[tuple[str, str]]:
    """Return ``(key, label)`` pairs for all registered presets plus ``custom``.

    Automatically loads any user-defined presets from ``openpypeline_naming.json`` before building the list.

    :returns: Ordered list of ``(preset_key, display_label)`` tuples.
    """
    load_custom_naming_presets()
    items = [(k, v.get("label", k.title())) for k, v in NAMING_PRESETS.items()]
    items.append(("custom", "Custom Templates"))
    return items



def get_artist_initials() -> str:
    """Return 2–3 uppercase artist initials from preferences or OS username.

    Reads ``ops_artistInitials`` from user preferences, falling back to the first three alphabetic characters of the current OS login name.

    :returns: Uppercase initials string (for example, ``"ABA"``).
    """
    configured = str(prefs.get_pref("ops_artistInitials", "") or "").strip()
    if configured:
        cleaned = re.sub(r"[^A-Za-z0-9]", "", configured).upper()
        if cleaned:
            return cleaned[:4]

    try:
        username = getpass.getuser()
    except Exception:
        username = "OPS"
    alpha = re.sub(r"[^A-Za-z0-9]", "", username).upper()
    return (alpha[:3] or "OPS")


def _abbreviate_task(task_name: str) -> str:
    """Convert a component or department name into a 4-letter uppercase code."""
    cleaned = re.sub(r"[^A-Za-z0-9]", "", task_name).upper()
    return cleaned[:4]


def _collapse_separators(stem: str) -> str:
    """Remove empty token gaps (``__``) and leading/trailing underscores."""
    collapsed = re.sub(r"_+", "_", stem)
    return collapsed.strip("_")


def build_token_values(
    context: ItemContext,
    version: int = 1,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the token dictionary for ``context`` from active preferences.

    :param context: Target :class:`~openpypeline.core.models.ItemContext`.
    :param version: Integer version number for versioned filenames.
    :param overrides: Optional explicit token overrides (for example, ``project_code`` or ``initials`` when rendering live UI previews).
    :returns: Dictionary mapping token names to formatted values.
    """
    data = overrides or {}
    raw_proj_code = str(
        data.get("project_code", prefs.get_pref("ops_project_code", "")) or ""
    ).strip()
    if not raw_proj_code:
        proj_name = str(prefs.get_pref("ops_currProjectName", "") or "").strip()
        raw_proj_code = re.sub(r"[^A-Za-z0-9]", "", proj_name).upper()[:6]

    is_shot = context.tab == Tab.SHOT
    seq = context.level1 if is_shot else ""
    shot = context.level2 if is_shot else ""
    asset_type = context.level1 if not is_shot else ""
    asset = context.level2 if not is_shot else ""
    component = context.level3 or ""
    task = _abbreviate_task(component) if component else ""

    item = context.item_name
    prefix = (
        f"{context.parent_name}_{context.item_name}"
        if context.level3
        else context.item_name
    )
    prefix_or_asset = (
        f"{context.parent_name}_{context.item_name}"
        if context.level3
        else f"{context.item_name}_asset"
    )

    tokens: dict[str, Any] = {
        "project": raw_proj_code.upper(),
        "seq": seq,
        "shot": shot,
        "type": asset_type,
        "asset": asset,
        "component": component,
        "task": task,
        "item": item,
        "prefix": prefix,
        "prefix_or_asset": prefix_or_asset,
        "wip": str(data.get("wip", prefs.get_pref("ops_wip", "wip")) or "wip"),
        "master": str(
            data.get("master", prefs.get_pref("ops_masterName", "master")) or "master"
        ),
        "version": int(version),
        "initials": str(data.get("initials", get_artist_initials()) or "OPS"),
    }
    return tokens


def resolve_template(
    context: ItemContext,
    target: str,
    overrides: dict[str, Any] | None = None,
) -> str:
    """Resolve the active filename template string for ``context`` and ``target``.

    :param context: Target :class:`~openpypeline.core.models.ItemContext`.
    :param target: One of ``"workshop"``, ``"version"``, ``"master"``, or ``"playblast"``.
    :param overrides: Optional preference overrides for UI previews or tests.
    :returns: Template format string containing ``{token}`` placeholders.
    """
    load_custom_naming_presets()
    data = overrides or {}
    preset_key = str(
        data.get("naming_preset", prefs.get_pref("ops_naming_preset", "classic"))
        or "classic"
    ).lower()
    preset = NAMING_PRESETS.get(preset_key, NAMING_PRESETS["classic"])
    is_shot = context.tab == Tab.SHOT

    if target in ("workshop", "version"):
        pref_key = "ops_shot_wip_template" if is_shot else "ops_asset_wip_template"
        preset_field = "shot_wip" if is_shot else "asset_wip"
        custom = str(data.get(pref_key, prefs.get_pref(pref_key, "")) or "").strip()
        base = custom if (preset_key == "custom" and custom) else (custom or preset[preset_field])
        if target == "version" and preset_key == "classic" and not custom:
            return "{prefix}_version_{version:04d}"
        return base

    if target == "master":
        pref_key = (
            "ops_shot_master_template" if is_shot else "ops_asset_master_template"
        )
        preset_field = "shot_master" if is_shot else "asset_master"
        custom = str(data.get(pref_key, prefs.get_pref(pref_key, "")) or "").strip()
        return custom if (preset_key == "custom" and custom) else (custom or preset[preset_field])

    if target == "playblast":
        custom = str(
            data.get(
                "ops_playblast_template",
                prefs.get_pref("ops_playblast_template", ""),
            )
            or ""
        ).strip()
        if custom:
            return custom
        pb_key = "playblast" if is_shot else "asset_playblast"
        return preset.get(pb_key, preset["playblast"])

    raise ValueError(f"Unsupported naming target: {target!r}")


def format_filename_stem(
    context: ItemContext,
    target: str,
    version: int = 1,
    overrides: dict[str, Any] | None = None,
) -> str:
    """Format a filename stem (without extension) for ``context`` and ``target``.

    :param context: Target :class:`~openpypeline.core.models.ItemContext`.
    :param target: One of ``"workshop"``, ``"version"``, ``"master"``, or ``"playblast"``.
    :param version: Integer version number used for versioned targets.
    :param overrides: Optional token or template overrides.
    :returns: Sanitized filename stem with empty token separators collapsed.
    """
    template = resolve_template(context, target, overrides=overrides)
    tokens = build_token_values(context, version=version, overrides=overrides)
    try:
        rendered = template.format(**tokens)
    except KeyError as error:
        raise ValueError(
            f"Unknown token {error} in naming template '{template}'."
        ) from error
    return _collapse_separators(rendered)
