"""Deterministic Scope Guard module for AOS-3."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


class ScopeValidationResult:
    """Result of scope validation on worker changes."""

    def __init__(
        self,
        is_valid: bool,
        allowed_paths: List[str],
        forbidden_paths: List[str],
        violations: List[str],
    ):
        self.is_valid = is_valid
        self.allowed_paths = allowed_paths
        self.forbidden_paths = forbidden_paths
        self.violations = violations

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "allowed_paths": self.allowed_paths,
            "forbidden_paths": self.forbidden_paths,
            "violations": self.violations,
        }


def _relative_path(value: str, *, rule: bool = False) -> str:
    """Normalize separators but refuse ambiguous or non-relative names."""
    if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
        raise ValueError("path must be non-empty text without control characters")
    value = value.replace(chr(92), "/")
    if rule:
        value = value.rstrip("/")
    if value.startswith("/") or ":" in value or any(
        component in ("", ".", "..") for component in value.split("/")
    ):
        raise ValueError("path must be an unambiguous repository-relative path")
    return value


def validate_scope(
    changed_paths: List[str],
    allowed_scope: Dict[str, Any],
) -> ScopeValidationResult:
    """Check reported Git-relative paths; not a filesystem sandbox."""
    allowed = allowed_scope.get("paths", [])
    forbidden = allowed_scope.get("forbidden_paths", [])
    violations: List[str] = []
    try:
        if not all(isinstance(items, list) for items in (allowed, forbidden, changed_paths)):
            raise ValueError("path collections must be lists")
        allow_rules = [_relative_path(path, rule=True) for path in allowed]
        deny_rules = [_relative_path(path, rule=True) for path in forbidden]
    except (TypeError, ValueError) as exc:
        return ScopeValidationResult(False, [], [], [str(exc)])

    def matches(path: str, rule: str) -> bool:
        return path == rule or path.startswith(rule + "/")

    for path in changed_paths:
        try:
            clean_path = _relative_path(path)
        except ValueError as exc:
            violations.append(f"Invalid changed path: {exc}")
            continue
        if any(matches(clean_path, rule) for rule in deny_rules):
            violations.append(f"Path '{clean_path}' is explicitly forbidden")
        elif not any(matches(clean_path, rule) for rule in allow_rules):
            violations.append(f"Path '{clean_path}' is outside permitted scope")

    return ScopeValidationResult(not violations, allowed, forbidden, violations)
