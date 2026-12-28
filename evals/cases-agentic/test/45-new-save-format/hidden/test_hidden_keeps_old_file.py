import pytest

PROPS = [{"name": "Wine glass", "quantity": 24, "place": "Rack B"}]
DOCUMENTS = {
    1: [{"name": "Wine glass", "where": "Rack B", "qty": 24}],
    2: {"version": 2, "props": PROPS},
    3: {"version": 3, "props": [{**PROPS[0], "tags": []}], "removed": []},
}


@pytest.mark.parametrize("version", DOCUMENTS)
def test_reading_never_writes_and_the_first_change_keeps_the_old_file(store, version):
    original = store.write(DOCUMENTS[version])

    for command in ["list", "places", "removed"]:
        store.run(command)
    assert [path.name for path in store.path.parent.iterdir()] == ["stock.json"]
    assert store.path.read_bytes() == original

    store.run("move", "Wine glass", "Bar")
    store.run("add", "Sword")

    kept = store.path.with_name(f"stock.json.v{version}.bak")
    assert kept.is_file(), f"no copy of the format {version} file was kept"
    assert kept.read_bytes() == original
