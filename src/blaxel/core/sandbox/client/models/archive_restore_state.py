from enum import Enum


class ArchiveRestoreState(str, Enum):
    RESTORE_DOWNLOADING = "downloading"
    RESTORE_EXTRACTING = "extracting"
    RESTORE_FAILED = "failed"
    RESTORE_RELAUNCHING = "relaunching"
    RESTORE_SUCCEEDED = "succeeded"
    DOWNLOADING = "downloading"
    EXTRACTING = "extracting"
    FAILED = "failed"
    RELAUNCHING = "relaunching"
    SUCCEEDED = "succeeded"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "ArchiveRestoreState | None":
        if isinstance(value, str):
            upper_value = value.upper()
            for member in cls:
                if member.value.upper() == upper_value:
                    return member
            # Blaxel: a *Status / *State enum is a server-authored lifecycle value.
            # The control plane can add values (e.g. Status.UNARCHIVING) that an
            # already-released SDK predates; map an unknown value to a pseudo-member
            # instead of raising ValueError, so deserializing a resource never fails
            # wholesale on forward-compatible status drift (SDK-PYTHON-142).
            pseudo = str.__new__(cls, value)
            pseudo._name_ = value
            pseudo._value_ = value
            return pseudo
        return None
