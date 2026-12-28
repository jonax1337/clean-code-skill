"""Site files: reading them and getting typed values out of them."""

import os
import re
from collections.abc import Mapping
from pathlib import Path

COMMENT = re.compile(r"(^|\s)#.*")
SECTION = re.compile(r"\[(?P<name>.+)\]")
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
    return Config(path, IniParser(env).read(path))


class IniParser:
    def __init__(self, env: Mapping[str, str]) -> None:
        self._env = env

    def read(self, path: Path) -> Sections:
        sections = self._read_extended(path, ())
        return {
            section: {key: self._expand(path, section, key, value) for key, value in values.items()}
            for section, values in sections.items()
        }

    def _read_extended(self, path: Path, extended_by: tuple[Path, ...]) -> Sections:
        if path.resolve() in extended_by:
            raise ConfigError(f"{path}: extends itself")
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as error:
            raise ConfigError(f"{path}: cannot be read: {error.strerror}") from error
        sections = self._parse(path, text)
        base = sections.get("site", {}).pop("extends", None)
        if base is None:
            return sections
        merged = self._read_extended(path.parent / base, (*extended_by, path.resolve()))
        for name, values in sections.items():
            merged.setdefault(name, {}).update(values)
        return merged

    def _parse(self, path: Path, text: str) -> Sections:
        sections: Sections = {}
        current: dict[str, str] | None = None
        key = None
        for number, raw in enumerate(text.splitlines(), start=1):
            line = COMMENT.sub("", raw).rstrip()
            if not line:
                continue
            if line[0].isspace() and current is not None and key is not None:
                current[key] = f"{current[key]}\n{line.strip()}".strip()
                continue
            header = SECTION.fullmatch(line.strip())
            if header:
                current, key = sections.setdefault(header["name"], {}), None
                continue
            if current is None:
                raise ConfigError(f"{path}:{number}: expected a [section] first, got {line.strip()!r}")
            name, separator, value = line.partition("=")
            key = name.strip()
            if not separator or not key:
                raise ConfigError(f"{path}:{number}: expected `key = value`, got {line.strip()!r}")
            current[key] = value.strip()
        return sections

    def _expand(self, path: Path, section: str, key: str, value: str) -> str:
        def variable(match: re.Match[str]) -> str:
            try:
                return self._env[match[1]]
            except KeyError:
                raise value_error(path, section, key, f"environment variable {match[1]} is not set") from None

        return VARIABLE.sub(variable, value)
