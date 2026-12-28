from enum import Enum


class UpsertSecretIfNoneMatch(str, Enum):
    VALUE_0 = "*"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "UpsertSecretIfNoneMatch | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
        return None
