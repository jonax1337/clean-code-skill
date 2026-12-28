"""Site files: reading them and getting typed values out of them."""

import os
import re
from collections.abc import Mapping
from configparser import ConfigParser, MissingSectionHeaderError, ParsingError
from pathlib import Path

VARIABLE = re.compile(r"\$\{(\w+)\}")
DURATION = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?")
BOOLEANS = {"yes": True, "true": True, "on": True, "no": False, "false": False, "off": False}

Sections = dict[str, dict[str, str]]


class ConfigError(Exception):
    """A site file that cannot be used, with a message for the person who edits it."""


class Config:
    def __init__(self, path: Path, sections: Sections) -> None:
        self.path = path
        self._sections = sections

    def sections(self) -> list[str]:
        return list(self._sections)

    def items(self, section: str) -> list[tuple[str, str]]:
        return list(self._sections.get(section, {}).items())

    def get(self, section: str, key: str, default: str | None = None) -> str:
        value = self._sections.get(section, {}).get(key, default)
        if value is None:
            raise self.error(section, key, "is missing")
        return value

    def get_int(self, section: str, key: str) -> int:
        value = self.get(section, key)
        try:
            return int(value)
        except ValueError:
            raise self.error(section, key, f"expected a whole number, got {value!r}") from None

    def get_bool(self, section: str, key: str, default: str) -> bool:
        value = self.get(section, key, default)
        if value.lower() not in BOOLEANS:
            raise self.error(section, key, f"expected yes or no, got {value!r}")
        return BOOLEANS[value.lower()]

    def get_list(self, section: str, key: str) -> list[str]:
        return [item.strip() for item in self.get(section, key, "").split(",") if item.strip()]

    def get_duration(self, section: str, key: str) -> int:
        """A duration such as `1h30m`, in seconds."""
        value = self.get(section, key)
        match = DURATION.fullmatch(value)
        if not value or match is None:
            raise self.error(section, key, f"expected a duration such as 12m, got {value!r}")
        hours, minutes, seconds = (int(part or 0) for part in match.groups())
        return hours * 3600 + minutes * 60 + seconds

    def error(self, section: str, key: str, problem: str) -> ConfigError:
        return value_error(self.path, section, key, problem)


def value_error(path: Path, section: str, key: str, problem: str) -> ConfigError:
    return ConfigError(f"{path}: [{section}] {key}: {problem}")


def load(path: Path, env: Mapping[str, str] = os.environ) -> Config:
    parser = _read_extended(path, ())
    sections = {
        section: {key: _expand(path, section, key, value, env) for key, value in parser.items(section)}
        for section in parser.sections()
    }
    return Config(path, sections)


def _read_extended(path: Path, extended_by: tuple[Path, ...]) -> ConfigParser:
    if path.resolve() in extended_by:
        raise ConfigError(f"{path}: extends itself")
    own = _read_file(path)
    base = own.get("site", "extends", fallback=None)
    if base is None:
        return own
    own.remove_option("site", "extends")
    merged = _read_extended(path.parent / base, (*extended_by, path.resolve()))
    merged.read_dict(own)
    return merged


def _read_file(path: Path) -> ConfigParser:
    parser = _site_file_parser()
    try:
        with path.open(encoding="utf-8") as file:
            parser.read_file(file)
    except OSError as error:
        raise ConfigError(f"{path}: cannot be read: {error.strerror}") from error
    except MissingSectionHeaderError as error:
        raise ConfigError(f"{path}:{error.lineno}: expected a [section] first") from error
    except ParsingError as error:
        number, _ = error.errors[0]
        raise ConfigError(f"{path}:{number}: expected `key = value`") from error
    return parser


def _site_file_parser() -> ConfigParser:
    """A parser for the format in the README, which is narrower than what configparser reads by default."""
    parser = ConfigParser(
        delimiters=("=",),  # start times such as 06:30 are keys
        comment_prefixes=("#",),
        inline_comment_prefixes=("#",),
        strict=False,  # the last of two equal keys wins
        interpolation=None,  # percentages and strftime patterns are plain text
    )
    parser.optionxform = str  # contact names are printed as written
    return parser


def _expand(path: Path, section: str, key: str, value: str, env: Mapping[str, str]) -> str:
    def variable(match: re.Match[str]) -> str:
        try:
            return env[match[1]]
        except KeyError:
            raise value_error(path, section, key, f"environment variable {match[1]} is not set") from None

    return VARIABLE.sub(variable, value)
