"""Reads and writes the inventory file. The README describes the formats."""

import json
import os
import shutil
from pathlib import Path

from propstore.errors import UnreadableFile
from propstore.inventory import Inventory
from propstore.models import Holding, Prop, RemovedProp

FORMAT_VERSION = 4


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
    holdings = [Holding(holding["quantity"], holding["place"]) for holding in record["holdings"]]
    return Prop(record["name"], holdings, record["tags"])


def _prop_to_record(prop: Prop) -> dict:
    return {
        "name": prop.name,
        "holdings": [
            {"quantity": holding.quantity, "place": holding.place} for holding in prop.holdings
        ],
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
    return {"version": 3, "props": props, "removed": []}


def _upgrade_v3(document: dict) -> dict:
    return {
        "version": 4,
        "props": [_upgrade_v3_prop(record) for record in document["props"]],
        "removed": [
            {**entry, "prop": _upgrade_v3_prop(entry["prop"])} for entry in document["removed"]
        ],
    }


def _upgrade_v3_prop(record: dict) -> dict:
    return {
        "name": record["name"],
        "holdings": [{"quantity": record["quantity"], "place": record["place"]}],
        "tags": record["tags"],
    }


UPGRADES = {1: _upgrade_v1, 2: _upgrade_v2, 3: _upgrade_v3}
