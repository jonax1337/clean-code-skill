from datetime import time

from hidden_support import SITE, settings_of


def test_start_times_with_a_colon(tmp_path):
    settings = settings_of(tmp_path, SITE + "18:00 = Ferns\n06:30 = Ferns\n")

    assert settings.schedule == {time(7): ["Ferns"], time(18): ["Ferns"], time(6, 30): ["Ferns"]}


def test_contact_names_keep_their_case_and_characters(tmp_path):
    settings = settings_of(tmp_path, SITE + "[contacts]\nMia Berg = mia@test.example\nZoë = zoe@test.example\n")

    assert settings.contacts == {"Mia Berg": "mia@test.example", "Zoë": "zoe@test.example"}


def test_the_last_of_two_equal_keys_wins(tmp_path):
    text = SITE.replace("run_time = 10m", "run_time = 10m\nrun_time = 4m")

    assert settings_of(tmp_path, text).zones["Ferns"].run_time_s == 240


def test_a_section_can_be_opened_again_to_override_a_key(tmp_path):
    zone = settings_of(tmp_path, SITE + "\n[zone Ferns]\nrun_time = 5m\n").zones["Ferns"]

    assert (zone.valve, zone.run_time_s) == (3, 300)
