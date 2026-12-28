from hidden_support import member

from kilnhouse.access import guest_allowance, may_fire_kiln


def test_an_associate_fires_kilns_alone():
    assert may_fire_kiln(member())


def test_an_associate_brings_no_guests():
    assert guest_allowance(member()) == 0


def test_a_former_associate_does_not_fire_kilns():
    assert not may_fire_kiln(member(active=False))
