from enum import Enum


class VolumeTemplateSourceFileExtract(str, Enum):
    TAR = "tar"
    TAR_ZST = "tar.zst"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "VolumeTemplateSourceFileExtract | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
        return None
