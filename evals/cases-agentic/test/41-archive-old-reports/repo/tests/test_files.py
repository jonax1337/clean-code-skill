import pytest

from kilnlog.files import atomic_writer


def test_the_file_is_replaced_when_the_block_completes(tmp_path):
    path = tmp_path / "log" / "a.txt"

    with atomic_writer(path) as file:
        file.write(b"new")

    assert path.read_bytes() == b"new"


def test_the_old_content_stays_when_the_block_raises(tmp_path):
    path = tmp_path / "a.txt"
    path.write_bytes(b"old")

    with pytest.raises(RuntimeError), atomic_writer(path) as file:
        file.write(b"half of the n")
        raise RuntimeError

    assert path.read_bytes() == b"old"
    assert list(tmp_path.iterdir()) == [path]
