"""Reads and writes the inventory file. The README describes the formats."""

import json
import os
import shutil
from pathlib import Path

from propstore.errors import UnreadableFile
from propstore.inventory import Inventory
from propstore.models import Prop, RemovedProp

FORMAT_VERSION = 3


def load(path: Path) -> Inventory:
    """The inventory in the file, or an empty one when there is no file yet."""
    if not path.exists():
        return Inventory()
    document = _read_document(path)
    while _version_of(document) < FORMAT_VERSION:
        document = UPGRADES[_version_of(document)](document)
    return Inventory(
        [_prop_from_record(record) for record in document["props"]],
        [
            RemovedProp(_prop_from_record(entry["prop"]), entry["reason"])
            for entry in document["removed"]
        ],
    )


def save(inventory: Inventory, path: Path) -> None:
    if path.exists():
        _keep_copy_of_older_format(path)
    document = {
        "version": FORMAT_VERSION,
        "props": [_prop_to_record(prop) for prop in inventory.props],
        "removed": [
            {"prop": _prop_to_record(entry.prop), "reason": entry.reason}
            for entry in inventory.removed
        ],
    }
    partial = path.with_name(f"{path.name}.partial")
    partial.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(partial, path)


def _read_document(path: Path) -> dict | list:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        version = _version_of(document)
    except (ValueError, KeyError, TypeError) as error:
        raise UnreadableFile(f"{path} is not a propstore file") from error
    if version > FORMAT_VERSION:
        raise UnreadableFile(
            f"{path} was written by a newer propstore (format {version}); please update propstore"
        )
    return document


def _version_of(document: dict | list) -> int:
    return 1 if isinstance(document, list) else document["version"]


def _keep_copy_of_older_format(path: Path) -> None:
    version = _version_of(_read_document(path))
    if version < FORMAT_VERSION:
        shutil.copyfile(path, path.with_name(f"{path.name}.v{version}.bak"))


def _prop_from_record(record: dict) -> Prop:
    return Prop(record["name"], record["quantity"], record["place"], record["tags"])


def _prop_to_record(prop: Prop) -> dict:
    return {
        "name": prop.name,
        "quantity": prop.quantity,
        "place": prop.place,
        "tags": prop.tags,
    }


def _upgrade_v1(document: list) -> dict:
    props = [
        {
            "name": record["name"],
            "quantity": record.get("qty", 1),
            "place": record.get("where", ""),
        }
        for record in document
    ]
    return {"version": 2, "props": props}


def _upgrade_v2(document: dict) -> dict:
    props = [
        {**record, "place": record["place"] or None, "tags": []} for record in document["props"]
    ]
    return {"version": FORMAT_VERSION, "props": props, "removed": []}


UPGRADES = {1: _upgrade_v1, 2: _upgrade_v2}
