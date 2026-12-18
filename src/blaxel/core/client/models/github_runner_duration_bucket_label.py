from enum import Enum


class GithubRunnerDurationBucketLabel(str, Enum):
    VALUE_0 = "0-1m"
    VALUE_1 = "1-5m"
    VALUE_2 = "5-10m"
    VALUE_3 = "10-20m"
    VALUE_4 = "20-30m"
    VALUE_5 = "30m+"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "GithubRunnerDurationBucketLabel | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
        return None
