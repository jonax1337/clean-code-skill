import pytest
from hidden_support import SITE, settings_of, write

from waterline.settings import load_settings

BASE = """\
[site]
extends = company/all.ini
[gateway]
token = ${SHARED_TOKEN}
log_file = shared-%d.csv
"""
COMPANY = "[gateway]\nurl = https://company.example\nlog_file = company.csv\n[limits]\nmax_run = 45m\n"
CHILD = """\
[site]
name = Child
extends = ../shared/base.ini
[zone Ferns]
valve = 3
run_time = 10m
"""


def chain(tmp_path, child=CHILD):
    write(tmp_path / "shared" / "company" / "all.ini", COMPANY)
    write(tmp_path / "shared" / "base.ini", BASE)
    return write(tmp_path / "sites" / "child.ini", child)


def test_a_chain_is_followed_relative_to_each_file_and_the_nearest_wins(tmp_path):
    settings = load_settings(chain(tmp_path), {"SHARED_TOKEN": "t"})

    assert settings.gateway.url == "https://company.example"
    assert settings.gateway.log_file == "shared-%d.csv"
    assert settings.max_run_s == 2700


def test_an_overridden_variable_does_not_need_to_be_set(tmp_path):
    path = chain(tmp_path, CHILD + "[gateway]\ntoken = ${OWN_TOKEN}\n")

    assert load_settings(path, {"OWN_TOKEN": "own"}).gateway.token == "own"


@pytest.mark.parametrize("token", ["a%b%(c)s", "a #b", "a=b;c", "${OTHER}", "$1\\1"])
def test_a_variable_is_inserted_character_for_character(tmp_path, token):
    text = SITE.replace("token = abc", "token = x-${TOKEN}")

    assert settings_of(tmp_path, text, {"TOKEN": token}).gateway.token == f"x-{token}"


def test_a_lone_dollar_sign_is_plain_text(tmp_path):
    text = SITE.replace("token = abc", "token = a$b$HOME$")

    assert settings_of(tmp_path, text, {"HOME": "no"}).gateway.token == "a$b$HOME$"
