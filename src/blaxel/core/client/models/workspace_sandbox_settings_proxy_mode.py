from enum import Enum


class WorkspaceSandboxSettingsProxyMode(str, Enum):
    DEFAULT = "default"
    FORCED = "forced"
    LOCKDOWN = "lockdown"
    OFF = "off"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "WorkspaceSandboxSettingsProxyMode | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
        return None
