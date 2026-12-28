import pytest

from tendril.models import Address
from tendril.zones import zone_for


@pytest.mark.parametrize(
    ("address", "zone"),
    [
        (Address("GB", "LS1 4AP"), "home"),
        (Address("GB", "ze1 0aa"), "islands"),
        (Address("GB", "IM1 1AA"), "islands"),
        (Address("FR", "69002"), "abroad"),
    ],
)
def test_zone_for(address, zone):
    assert zone_for(address) == zone
