from enum import Enum


class ProcessExitedEventType(str, Enum):
    PROCESS_EXITED = "process.exited"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "ProcessExitedEventType | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
        return None
