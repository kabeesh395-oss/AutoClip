"""A reviewed code change is required to unlock external publishing."""


def require_publication_enabled() -> None:
    raise PermissionError("External publishing is disabled. Review local previews only.")
