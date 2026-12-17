from enum import Enum


class WorkspaceStatus(str, Enum):
    ACCOUNT_BINDED = "account_binded"
    ACCOUNT_CONFIGURED = "account_configured"
    CREATED = "created"
    ERROR = "error"
    READY = "ready"
    WORKSPACE_CONFIGURED = "workspace_configured"

    def __str__(self) -> str:
        return str(self.value)

    @classmethod
    def _missing_(cls, value: object) -> "WorkspaceStatus | None":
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
