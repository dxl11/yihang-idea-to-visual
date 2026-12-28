#!/usr/bin/env python3
"""Project state machine for yihang-idea-to-visual.

Enforces legal stage transitions, article hashing, atomic JSON writes,
project file locks, version history, and operation logs. Agent dialogue
still collects user confirmation; this module is the authority for
mutating project state files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

STATUSES: Tuple[str, ...] = (
    "thought_review",
    "thought_ready",
    "article_review",
    "article_locked",
    "title_review",
    "title_locked",
    "platform_selected",
    "cover_preview",
    "cover_locked",
    "editorial_preview",
    "editorial_locked",
    "pages_generated",
    "review",
    "finalized",
    "exported",
)

# Stay on the same status is always allowed (idempotent re-entry).
ALLOWED_TRANSITIONS: Dict[str, frozenset[str]] = {
    "thought_review": frozenset({"thought_review", "thought_ready", "article_review"}),
    "thought_ready": frozenset({"thought_ready", "article_review"}),
    "article_review": frozenset({"article_review", "article_locked"}),
    "article_locked": frozenset({"article_locked", "title_review"}),
    "title_review": frozenset({"title_review", "title_locked"}),
    "title_locked": frozenset(
        {"title_locked", "platform_selected", "cover_preview"}
    ),
    "platform_selected": frozenset({"platform_selected", "cover_preview"}),
    "cover_preview": frozenset({"cover_preview", "cover_locked"}),
    "cover_locked": frozenset({"cover_locked", "editorial_preview"}),
    "editorial_preview": frozenset({"editorial_preview", "editorial_locked"}),
    "editorial_locked": frozenset({"editorial_locked", "pages_generated"}),
    "pages_generated": frozenset({"pages_generated", "review"}),
    "review": frozenset({"review", "finalized"}),
    "finalized": frozenset({"finalized", "exported"}),
    "exported": frozenset({"exported", "review"}),
}

# Forward advances that must not happen without explicit user confirmation.
CONFIRM_REQUIRED = frozenset(
    {
        ("thought_review", "thought_ready"),
        ("thought_ready", "article_review"),
        ("article_review", "article_locked"),
        ("article_locked", "title_review"),
        ("title_review", "title_locked"),
        ("title_locked", "platform_selected"),
        ("title_locked", "cover_preview"),
        ("platform_selected", "cover_preview"),
        ("cover_preview", "cover_locked"),
        ("cover_locked", "editorial_preview"),
        ("editorial_preview", "editorial_locked"),
        ("editorial_locked", "pages_generated"),
        ("pages_generated", "review"),
        ("review", "finalized"),
        ("finalized", "exported"),
        ("exported", "review"),
    }
)

LOCK_FIELDS = ("thought", "article", "title", "cover", "editorial")
LOCK_TO_STATUS = {
    "thought": ("thought_review", "thought_ready"),
    "article": ("article_review", "article_locked"),
    "title": ("title_review", "title_locked"),
    "cover": ("cover_preview", "cover_locked"),
    "editorial": ("editorial_preview", "editorial_locked"),
}

SCHEMA_KEYS = frozenset(
    {
        "project_name",
        "skill_id",
        "status",
        "created_at",
        "updated_at",
        "thought_mode",
        "thought_skipped",
        "article_version",
        "title_version",
        "platform_id",
        "canvas",
        "locks",
        "notes",
        "article_sha256",
        "article_locked_at",
        "article_metadata",
        "last_operation_id",
        "resume_hint",
    }
)

REQUIRED_OPERATION_FIELDS = (
    "operation_id",
    "timestamp",
    "previous_state",
    "new_state",
    "operation_type",
    "success",
    "error_message",
)


class StateMachineError(Exception):
    """Raised when a state-machine operation fails."""


def _utc_now() -> str:
    """Return UTC ISO-8601 timestamp.

    Returns:
        Timestamp string ending with ``Z``.
    """
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def sha256_text(text: str) -> str:
    """Hash UTF-8 article text.

    Args:
        text: Article body.

    Returns:
        Hex digest of the UTF-8 encoding.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    """Hash a file as UTF-8 text, falling back to raw bytes.

    Args:
        path: File to hash.

    Returns:
        Hex digest.

    Raises:
        StateMachineError: If the file cannot be read.
    """
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise StateMachineError(f"cannot read {path}: {exc}") from exc
    try:
        return sha256_text(raw.decode("utf-8"))
    except UnicodeDecodeError:
        return hashlib.sha256(raw).hexdigest()


def atomic_write_text(path: Path, text: str) -> None:
    """Write text by creating a temp file and replacing the destination.

    Args:
        path: Destination path.
        text: File contents.

    Raises:
        StateMachineError: On I/O failure.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        tmp.replace(path)
    except OSError as exc:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise StateMachineError(f"atomic write failed for {path}: {exc}") from exc


def atomic_write_json(path: Path, data: Any) -> None:
    """Write JSON atomically.

    Args:
        path: Destination path.
        data: JSON-serializable object.

    Raises:
        StateMachineError: On serialization or I/O failure.
    """
    try:
        payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    except (TypeError, ValueError) as exc:
        raise StateMachineError(f"cannot serialize JSON for {path}: {exc}") from exc
    atomic_write_text(path, payload)


def load_json(path: Path) -> Any:
    """Load a JSON document.

    Args:
        path: JSON file path.

    Returns:
        Parsed JSON value.

    Raises:
        StateMachineError: If the file is missing, unreadable, or invalid.
    """
    if not path.is_file():
        raise StateMachineError(f"missing file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StateMachineError(f"invalid JSON {path}: {exc}") from exc


def default_locks() -> Dict[str, bool]:
    """Return all stage locks in the unlocked state.

    Returns:
        Lock dictionary with every known stage set to ``False``.
    """
    return {name: False for name in LOCK_FIELDS}


def _normalize_newlines(text: str) -> str:
    """Normalize newlines and ensure a trailing newline.

    Args:
        text: Raw article text.

    Returns:
        Text using LF newlines and a single trailing newline.
    """
    unified = text.replace("\r\n", "\n").replace("\r", "\n")
    if not unified.endswith("\n"):
        unified += "\n"
    return unified


class ProjectLock:
    """Exclusive project-level file lock.

    Attributes:
        project_dir: Project root directory.
        timeout_s: Seconds to wait before declaring a conflict.
    """

    def __init__(self, project_dir: Path, *, timeout_s: float = 8.0) -> None:
        """Create a lock helper.

        Args:
            project_dir: Project root.
            timeout_s: Acquire timeout in seconds.
        """
        self.project_dir = project_dir
        self.timeout_s = timeout_s
        self.lock_path = project_dir / ".project.lock"
        self._fh: Optional[Any] = None

    def acquire(self) -> None:
        """Acquire the exclusive lock.

        Raises:
            StateMachineError: If the lock cannot be acquired before timeout.
        """
        self.project_dir.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + max(self.timeout_s, 0.0)
        last_err: Optional[Exception] = None
        while True:
            try:
                self._fh = open(self.lock_path, "a+b")
                self._fh.seek(0, os.SEEK_END)
                if self._fh.tell() < 1:
                    self._fh.write(b"0")
                    self._fh.flush()
                self._fh.seek(0)
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(self._fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                self._fh.seek(0)
                self._fh.truncate()
                self._fh.write(f"{os.getpid()} {_utc_now()}\n".encode("utf-8"))
                self._fh.flush()
                return
            except OSError as exc:
                last_err = exc
                self._close_handle()
                if time.monotonic() >= deadline:
                    break
                time.sleep(0.05)
        raise StateMachineError(
            f"project lock busy or conflict: {self.lock_path} ({last_err})"
        )

    def _close_handle(self) -> None:
        """Close the lock file handle if it is open."""
        if self._fh is None:
            return
        try:
            self._fh.close()
        except OSError:
            pass
        self._fh = None

    def release(self) -> None:
        """Release the lock if held."""
        if self._fh is None:
            return
        try:
            self._fh.seek(0)
            if os.name == "nt":
                import msvcrt

                try:
                    msvcrt.locking(self._fh.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
            else:
                import fcntl

                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
        finally:
            self._close_handle()

    def __enter__(self) -> "ProjectLock":
        self.acquire()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.release()


@contextmanager
def project_lock(project_dir: Path, *, timeout_s: float = 8.0) -> Iterator[ProjectLock]:
    """Hold the project lock for a critical section.

    Args:
        project_dir: Project root.
        timeout_s: Acquire timeout in seconds.

    Yields:
        The acquired ``ProjectLock``.

    Raises:
        StateMachineError: If the lock cannot be acquired.
    """
    lock = ProjectLock(project_dir, timeout_s=timeout_s)
    lock.acquire()
    try:
        yield lock
    finally:
        lock.release()


def history_dir(project_dir: Path) -> Path:
    """Return the project history directory.

    Args:
        project_dir: Project root.

    Returns:
        ``history/`` path.
    """
    return project_dir / "history"


def operations_path(project_dir: Path) -> Path:
    """Return the operations log path.

    Args:
        project_dir: Project root.

    Returns:
        ``history/operations.jsonl`` path.
    """
    return history_dir(project_dir) / "operations.jsonl"


def versions_path(project_dir: Path) -> Path:
    """Return the versions index path.

    Args:
        project_dir: Project root.

    Returns:
        ``history/versions.json`` path.
    """
    return history_dir(project_dir) / "versions.json"


def append_operation(project_dir: Path, record: Dict[str, Any]) -> None:
    """Append one operation record to the JSONL log.

    Args:
        project_dir: Project root.
        record: Operation fields. Missing required keys are filled with ``None``.

    Raises:
        StateMachineError: On write failure.
    """
    path = operations_path(project_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {key: record.get(key) for key in REQUIRED_OPERATION_FIELDS}
    for key, value in record.items():
        if key not in payload:
            payload[key] = value
    line = json.dumps(payload, ensure_ascii=False) + "\n"
    try:
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line)
            handle.flush()
            os.fsync(handle.fileno())
    except OSError as exc:
        raise StateMachineError(f"cannot append operation log: {exc}") from exc


def load_versions(project_dir: Path) -> Dict[str, Any]:
    """Load ``versions.json`` or return an empty index.

    Args:
        project_dir: Project root.

    Returns:
        Versions document.

    Raises:
        StateMachineError: If the file exists but is invalid.
    """
    path = versions_path(project_dir)
    if not path.is_file():
        return {"skill_id": "yihang-idea-to-visual", "versions": []}
    data = load_json(path)
    if not isinstance(data, dict):
        raise StateMachineError("versions.json must be an object")
    data.setdefault("skill_id", "yihang-idea-to-visual")
    data.setdefault("versions", [])
    return data


def append_version(project_dir: Path, entry: Dict[str, Any]) -> None:
    """Append a version entry and keep prior history.

    Args:
        project_dir: Project root.
        entry: Version record to append.

    Raises:
        StateMachineError: If the versions file cannot be updated.
    """
    data = load_versions(project_dir)
    versions = data.get("versions")
    if not isinstance(versions, list):
        raise StateMachineError("versions.json versions must be a list")
    versions.append(entry)
    atomic_write_json(versions_path(project_dir), data)


def validate_state_structure(state: Dict[str, Any]) -> None:
    """Validate required state fields, status enum, and known keys.

    Args:
        state: Parsed ``state.json`` object.

    Raises:
        StateMachineError: If the structure is invalid.
    """
    if not isinstance(state, dict):
        raise StateMachineError("state.json must be an object")
    for key in ("project_name", "skill_id", "status", "updated_at"):
        if key not in state:
            raise StateMachineError(f"state.json missing {key}")
    if state.get("skill_id") != "yihang-idea-to-visual":
        raise StateMachineError(f"unexpected skill_id: {state.get('skill_id')!r}")
    status = state.get("status")
    if status not in STATUSES:
        raise StateMachineError(f"unknown status: {status!r}")
    extra = set(state) - SCHEMA_KEYS
    if extra:
        raise StateMachineError(f"state.json has unknown fields: {sorted(extra)}")
    locks = state.get("locks")
    if locks is not None:
        if not isinstance(locks, dict):
            raise StateMachineError("locks must be an object")
        unknown_locks = set(locks) - set(LOCK_FIELDS)
        if unknown_locks:
            raise StateMachineError(f"unknown lock fields: {sorted(unknown_locks)}")


def get_current_state(project_dir: Path) -> Dict[str, Any]:
    """Read and validate the current project state.

    Args:
        project_dir: Project root containing ``state.json``.

    Returns:
        Validated state dictionary.

    Raises:
        StateMachineError: If state is missing or invalid.
    """
    state = load_json(project_dir / "state.json")
    if not isinstance(state, dict):
        raise StateMachineError("state.json must be an object")
    validate_state_structure(state)
    return state


def validate_transition(
    current: str,
    target: str,
    *,
    confirmed: bool = False,
    thought_skipped: bool = False,
) -> Tuple[bool, str]:
    """Check whether a status change is legal.

    Args:
        current: Current status.
        target: Desired status.
        confirmed: Whether the user confirmed a gated advance.
        thought_skipped: True when the user explicitly skips Thought Reviewer.

    Returns:
        ``(ok, reason)`` where ``ok`` is True only for a legal transition.
    """
    if current not in STATUSES:
        return False, f"unknown current status {current!r}"
    if target not in STATUSES:
        return False, f"unknown target status {target!r}"
    if target not in ALLOWED_TRANSITIONS[current]:
        return False, f"illegal transition {current} -> {target}"
    if current == "thought_review" and target == "article_review" and not thought_skipped:
        return False, "thought_review -> article_review requires explicit skip"
    if (current, target) in CONFIRM_REQUIRED and current != target and not confirmed:
        return False, f"{current} -> {target} requires user confirmation"
    return True, "ok"


def _touch_state(state: Dict[str, Any], *, operation_id: str) -> None:
    """Update timestamps and ensure a complete lock map.

    Args:
        state: Mutable state dictionary.
        operation_id: Current operation identifier.
    """
    state["updated_at"] = _utc_now()
    state["last_operation_id"] = operation_id
    locks = state.get("locks")
    if not isinstance(locks, dict):
        state["locks"] = default_locks()
        return
    for name in LOCK_FIELDS:
        locks.setdefault(name, False)


def _write_state(
    project_dir: Path,
    state: Dict[str, Any],
    expected_updated_at: Optional[str],
) -> None:
    """Write state.json after an optimistic concurrency check.

    Args:
        project_dir: Project root.
        state: State to persist.
        expected_updated_at: ``updated_at`` observed before mutation.

    Raises:
        StateMachineError: On version conflict or invalid state.
    """
    path = project_dir / "state.json"
    if expected_updated_at is not None and path.is_file():
        disk = load_json(path)
        if isinstance(disk, dict) and disk.get("updated_at") != expected_updated_at:
            raise StateMachineError(
                "version conflict: state.json updated_at changed "
                f"(expected {expected_updated_at!r}, got {disk.get('updated_at')!r})"
            )
    validate_state_structure(state)
    atomic_write_json(path, state)


def _log(
    project_dir: Path,
    *,
    operation_id: str,
    operation_type: str,
    previous_state: Optional[str],
    new_state: Optional[str],
    success: bool,
    error_message: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> None:
    """Write one operation log record.

    Args:
        project_dir: Project root.
        operation_id: Unique operation id.
        operation_type: Operation name.
        previous_state: Status before the operation.
        new_state: Status after the operation.
        success: Whether the operation succeeded.
        error_message: Failure message when ``success`` is False.
        extra: Optional extra fields.
    """
    record: Dict[str, Any] = {
        "operation_id": operation_id,
        "timestamp": _utc_now(),
        "previous_state": previous_state,
        "new_state": new_state,
        "operation_type": operation_type,
        "success": success,
        "error_message": error_message,
    }
    if extra:
        record["extra"] = extra
    append_operation(project_dir, record)


def _apply_status_locks(state: Dict[str, Any]) -> None:
    """Derive lock flags from the current status.

    Args:
        state: Mutable state dictionary.
    """
    status = state["status"]
    locks = state.setdefault("locks", default_locks())
    if status == "thought_ready":
        locks["thought"] = True
    if status in {
        "article_locked",
        "title_review",
        "title_locked",
        "platform_selected",
        "cover_preview",
        "cover_locked",
        "editorial_preview",
        "editorial_locked",
        "pages_generated",
        "review",
        "finalized",
        "exported",
    }:
        locks["article"] = True
    if status in {
        "title_locked",
        "platform_selected",
        "cover_preview",
        "cover_locked",
        "editorial_preview",
        "editorial_locked",
        "pages_generated",
        "review",
        "finalized",
        "exported",
    }:
        locks["title"] = True
    if status in {
        "cover_locked",
        "editorial_preview",
        "editorial_locked",
        "pages_generated",
        "review",
        "finalized",
        "exported",
    }:
        locks["cover"] = True
    if status in {
        "editorial_locked",
        "pages_generated",
        "review",
        "finalized",
        "exported",
    }:
        locks["editorial"] = True
    if status in {"thought_review", "article_review"}:
        if status == "thought_review":
            locks["thought"] = False
        locks["article"] = False
        locks["title"] = False
        locks["cover"] = False
        locks["editorial"] = False


def _require_locked_article(project_dir: Path, state: Dict[str, Any]) -> None:
    """Ensure the locked article file matches the stored hash.

    Args:
        project_dir: Project root.
        state: Current state.

    Raises:
        StateMachineError: If the article is missing or the hash mismatches.
    """
    article = project_dir / "content" / "final-article.md"
    if not article.is_file():
        raise StateMachineError("locked article missing: content/final-article.md")
    digest = sha256_file(article)
    stored = state.get("article_sha256")
    if stored and stored != digest:
        raise StateMachineError(
            "locked article hash mismatch; refuse to advance until recovered"
        )


def transition_state(
    project_dir: Path,
    target: str,
    *,
    confirmed: bool = False,
    thought_skipped: bool = False,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Apply a validated status transition.

    Args:
        project_dir: Project root.
        target: Target status.
        confirmed: User confirmation flag.
        thought_skipped: Explicit Thought Reviewer skip.
        notes: Optional notes to store on the state.

    Returns:
        Updated state dictionary.

    Raises:
        StateMachineError: Illegal transition, conflict, or I/O failure.
    """
    operation_id = uuid.uuid4().hex
    previous: Optional[str] = None
    with project_lock(project_dir):
        try:
            state = get_current_state(project_dir)
            previous = str(state["status"])
            expected = state.get("updated_at")
            skipped = thought_skipped or bool(state.get("thought_skipped"))
            ok, reason = validate_transition(
                previous,
                target,
                confirmed=confirmed,
                thought_skipped=skipped,
            )
            if not ok:
                raise StateMachineError(reason)
            if target == "article_locked" and previous != "article_locked":
                raise StateMachineError(
                    "article_locked must be reached via lock_article()"
                )
            if previous == target:
                _log(
                    project_dir,
                    operation_id=operation_id,
                    operation_type="transition_noop",
                    previous_state=previous,
                    new_state=target,
                    success=True,
                )
                return state
            if previous == "article_locked":
                _require_locked_article(project_dir, state)
            state["status"] = target
            if thought_skipped or (
                previous == "thought_review" and target == "article_review"
            ):
                state["thought_skipped"] = True
            if notes is not None:
                state["notes"] = notes
            if target == "article_review":
                state["resume_hint"] = None
            _apply_status_locks(state)
            _touch_state(state, operation_id=operation_id)
            _write_state(
                project_dir, state, expected if isinstance(expected, str) else None
            )
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="transition",
                previous_state=previous,
                new_state=target,
                success=True,
            )
            return state
        except StateMachineError as exc:
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="transition",
                previous_state=previous,
                new_state=target,
                success=False,
                error_message=str(exc),
            )
            raise


def lock_article(
    project_dir: Path,
    article_text: str,
    *,
    confirmed: bool,
    reason: str = "user confirmed article lock",
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Lock the article, writing snapshot, hash, version, and ``article_locked``.

    Args:
        project_dir: Project root.
        article_text: Article body to lock.
        confirmed: Must be True.
        reason: Why this version exists.
        metadata: Optional article metadata.

    Returns:
        Updated state dictionary.

    Raises:
        StateMachineError: If confirmation is missing, the stage is illegal,
            the article is empty, or a locked article would be overwritten.
    """
    if not confirmed:
        raise StateMachineError("article lock requires user confirmation")
    if not str(article_text).strip():
        raise StateMachineError("cannot lock an empty article")
    operation_id = uuid.uuid4().hex
    normalized = _normalize_newlines(article_text)
    digest = sha256_text(normalized)
    previous: Optional[str] = None
    with project_lock(project_dir):
        try:
            state = get_current_state(project_dir)
            previous = str(state["status"])
            expected = state.get("updated_at")
            final_path = project_dir / "content" / "final-article.md"
            if previous == "article_locked" and final_path.is_file():
                existing = _normalize_newlines(final_path.read_text(encoding="utf-8"))
                if sha256_text(existing) == digest and state.get("article_sha256") == digest:
                    _log(
                        project_dir,
                        operation_id=operation_id,
                        operation_type="lock_article_noop",
                        previous_state=previous,
                        new_state="article_locked",
                        success=True,
                    )
                    return state
                raise StateMachineError(
                    "locked article cannot be silently overwritten; create a new version"
                )
            if previous != "article_review":
                raise StateMachineError(
                    f"article lock only allowed from article_review, got {previous}"
                )
            ok, msg = validate_transition(previous, "article_locked", confirmed=True)
            if not ok:
                raise StateMachineError(msg)

            versions = load_versions(project_dir)
            locked_count = sum(
                1
                for item in versions.get("versions") or []
                if str(item.get("type")) == "article_locked"
            )
            version_id = f"article_v{locked_count + 1:03d}"
            snap_dir = history_dir(project_dir) / "articles"
            snap_dir.mkdir(parents=True, exist_ok=True)
            snap_path = snap_dir / f"{version_id}.md"
            atomic_write_text(snap_path, normalized)
            final_path.parent.mkdir(parents=True, exist_ok=True)
            atomic_write_text(final_path, normalized)
            now = _utc_now()
            state["status"] = "article_locked"
            state["article_version"] = version_id
            state["article_sha256"] = digest
            state["article_locked_at"] = now
            state["article_metadata"] = dict(metadata or {})
            state["article_metadata"]["reason"] = reason
            state["resume_hint"] = None
            _apply_status_locks(state)
            _touch_state(state, operation_id=operation_id)
            _write_state(
                project_dir, state, expected if isinstance(expected, str) else None
            )
            append_version(
                project_dir,
                {
                    "id": version_id,
                    "type": "article_locked",
                    "created_at": now,
                    "path": f"history/articles/{version_id}.md",
                    "sha256": digest,
                    "reason": reason,
                },
            )
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="lock_article",
                previous_state=previous,
                new_state="article_locked",
                success=True,
                extra={"article_version": version_id, "sha256": digest},
            )
            return state
        except (StateMachineError, OSError) as exc:
            wrapped = (
                exc
                if isinstance(exc, StateMachineError)
                else StateMachineError(str(exc))
            )
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="lock_article",
                previous_state=previous,
                new_state="article_locked",
                success=False,
                error_message=str(wrapped),
            )
            if isinstance(exc, StateMachineError):
                raise
            raise wrapped from exc


def begin_article_revision(
    project_dir: Path,
    *,
    reason: str,
    confirmed: bool,
) -> Dict[str, Any]:
    """Unlock downstream constraints and return to ``article_review``.

    Args:
        project_dir: Project root.
        reason: Why the locked article is being revised.
        confirmed: User confirmation.

    Returns:
        Updated state dictionary.

    Raises:
        StateMachineError: If confirmation or reason is missing, or the
            article is not currently locked.
    """
    if not confirmed:
        raise StateMachineError("article revision requires user confirmation")
    if not reason.strip():
        raise StateMachineError("revision reason is required")
    operation_id = uuid.uuid4().hex
    previous: Optional[str] = None
    with project_lock(project_dir):
        try:
            state = get_current_state(project_dir)
            previous = str(state["status"])
            expected = state.get("updated_at")
            if previous == "article_review":
                _log(
                    project_dir,
                    operation_id=operation_id,
                    operation_type="begin_article_revision_noop",
                    previous_state=previous,
                    new_state="article_review",
                    success=True,
                )
                return state
            if not (state.get("locks") or {}).get("article") and previous != "article_locked":
                raise StateMachineError("article is not locked")
            state["status"] = "article_review"
            state["title_version"] = None
            note = (
                f"Article revision started: {reason}. "
                "Title, cover, and editorial must be reconfirmed after re-lock."
            )
            state["notes"] = note
            state["resume_hint"] = (
                "re-lock article, then regenerate title/cover/editorial"
            )
            _apply_status_locks(state)
            _touch_state(state, operation_id=operation_id)
            _write_state(
                project_dir, state, expected if isinstance(expected, str) else None
            )
            append_version(
                project_dir,
                {
                    "id": f"revision_{operation_id[:8]}",
                    "type": "article_revision_started",
                    "created_at": _utc_now(),
                    "from_version": state.get("article_version"),
                    "reason": reason,
                },
            )
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="begin_article_revision",
                previous_state=previous,
                new_state="article_review",
                success=True,
                extra={"reason": reason, "from_version": state.get("article_version")},
            )
            return state
        except StateMachineError as exc:
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="begin_article_revision",
                previous_state=previous,
                new_state="article_review",
                success=False,
                error_message=str(exc),
            )
            raise


def lock_stage(
    project_dir: Path,
    stage: str,
    *,
    confirmed: bool,
    article_text: Optional[str] = None,
    reason: str = "user confirmed lock",
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Lock a named stage.

    Args:
        project_dir: Project root.
        stage: ``thought``, ``article``, ``title``, ``cover``, or ``editorial``.
        confirmed: User confirmation flag.
        article_text: Required when ``stage`` is ``article``.
        reason: Reason stored when locking the article.
        metadata: Optional article metadata.

    Returns:
        Updated state dictionary.

    Raises:
        StateMachineError: Unknown stage, missing confirmation, or illegal lock.
    """
    if stage not in LOCK_TO_STATUS:
        raise StateMachineError(f"unknown lock stage: {stage}")
    if not confirmed:
        raise StateMachineError(f"{stage} lock requires user confirmation")
    if stage == "article":
        if article_text is None:
            raise StateMachineError("lock_stage('article') requires article_text")
        return lock_article(
            project_dir,
            article_text,
            confirmed=True,
            reason=reason,
            metadata=metadata,
        )
    preview, locked = LOCK_TO_STATUS[stage]
    state = get_current_state(project_dir)
    if state["status"] == locked:
        return state
    if stage == "thought":
        if state["status"] != "thought_review":
            raise StateMachineError(
                f"cannot lock thought from status {state['status']}"
            )
        return transition_state(project_dir, "thought_ready", confirmed=True)
    if state["status"] != preview:
        raise StateMachineError(f"cannot lock {stage} from status {state['status']}")
    return transition_state(project_dir, locked, confirmed=True)


def unlock_stage(
    project_dir: Path,
    stage: str,
    *,
    confirmed: bool,
    reason: str,
) -> Dict[str, Any]:
    """Unlock a stage so the user can revise it.

    Args:
        project_dir: Project root.
        stage: ``thought``, ``article``, ``title``, ``cover``, or ``editorial``.
        confirmed: User confirmation flag.
        reason: Why the stage is being unlocked.

    Returns:
        Updated state dictionary.

    Raises:
        StateMachineError: Missing confirmation, unknown stage, or illegal rewind.
    """
    if not confirmed:
        raise StateMachineError("unlock requires user confirmation")
    if not reason.strip():
        raise StateMachineError("unlock reason is required")
    if stage == "article":
        return begin_article_revision(project_dir, reason=reason, confirmed=True)
    mapping = {
        "thought": "thought_review",
        "title": "title_review",
        "cover": "cover_preview",
        "editorial": "editorial_preview",
    }
    if stage not in mapping:
        raise StateMachineError(f"unknown unlock stage: {stage}")
    target = mapping[stage]
    operation_id = uuid.uuid4().hex
    previous: Optional[str] = None
    with project_lock(project_dir):
        try:
            state = get_current_state(project_dir)
            previous = str(state["status"])
            expected = state.get("updated_at")
            allowed_from = {
                "thought": {"thought_ready", "thought_review"},
                "title": {"title_locked", "platform_selected", "cover_preview", "title_review"},
                "cover": {"cover_locked", "editorial_preview", "cover_preview"},
                "editorial": {
                    "editorial_locked",
                    "pages_generated",
                    "review",
                    "editorial_preview",
                },
            }
            if previous == target:
                _log(
                    project_dir,
                    operation_id=operation_id,
                    operation_type="unlock_stage_noop",
                    previous_state=previous,
                    new_state=target,
                    success=True,
                    extra={"stage": stage, "reason": reason},
                )
                return state
            if previous not in allowed_from[stage]:
                raise StateMachineError(f"cannot unlock {stage} from {previous}")
            state["status"] = target
            locks = state.setdefault("locks", default_locks())
            locks[stage] = False
            if stage == "thought":
                locks["thought"] = False
            if stage == "title":
                locks["title"] = False
                locks["cover"] = False
                locks["editorial"] = False
            if stage == "cover":
                locks["cover"] = False
                locks["editorial"] = False
            if stage == "editorial":
                locks["editorial"] = False
            state["notes"] = f"Unlocked {stage}: {reason}"
            _touch_state(state, operation_id=operation_id)
            _write_state(
                project_dir, state, expected if isinstance(expected, str) else None
            )
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="unlock_stage",
                previous_state=previous,
                new_state=target,
                success=True,
                extra={"stage": stage, "reason": reason},
            )
            return state
        except StateMachineError as exc:
            _log(
                project_dir,
                operation_id=operation_id,
                operation_type="unlock_stage",
                previous_state=previous,
                new_state=target,
                success=False,
                error_message=str(exc),
            )
            raise


def recover_project(project_dir: Path) -> Dict[str, Any]:
    """Diagnose a project and restore a readable state when possible.

    Args:
        project_dir: Project root.

    Returns:
        Recovery report with ``ok``, ``state``, ``resume_from``, and ``issues``.

    Raises:
        StateMachineError: If no valid state can be recovered.
    """
    issues: List[str] = []
    state_path = project_dir / "state.json"
    state: Optional[Dict[str, Any]] = None
    if state_path.is_file():
        try:
            raw = load_json(state_path)
            if isinstance(raw, dict):
                validate_state_structure(raw)
                state = raw
            else:
                issues.append("state.json is not an object")
        except StateMachineError as exc:
            issues.append(str(exc))
    else:
        issues.append("state.json missing")

    rewritten = False
    if state is None:
        last_ok = _last_successful_state(project_dir)
        if last_ok is None:
            raise StateMachineError(
                "cannot recover: state.json unreadable and no successful operation log"
            )
        state = {
            "project_name": project_dir.name,
            "skill_id": "yihang-idea-to-visual",
            "status": last_ok,
            "updated_at": _utc_now(),
            "locks": default_locks(),
            "notes": "Recovered from operations.jsonl after corrupt or missing state.json",
            "resume_hint": f"continue from {last_ok}",
        }
        _apply_status_locks(state)
        with project_lock(project_dir):
            atomic_write_json(state_path, state)
        rewritten = True
        issues.append(f"rewrote state.json at status {last_ok}")

    resume = str(state["status"])
    pages_dir = project_dir / "output"
    if state["status"] in {"pages_generated", "review", "finalized", "exported"}:
        pngs = list(pages_dir.rglob("*.png")) if pages_dir.exists() else []
        if not pngs:
            resume = "editorial_locked"
            issues.append(
                "status expects pages but no PNG found; resume from editorial_locked"
            )

    cover_dirs = (
        project_dir / "previews" / "cover",
        project_dir / "output" / "cover",
    )
    if state["status"] in {"cover_locked", "editorial_preview"}:
        cover_pngs: List[Path] = []
        for folder in cover_dirs:
            if folder.exists():
                cover_pngs.extend(folder.glob("*.png"))
        if state["status"] == "cover_locked" and not cover_pngs:
            issues.append("cover_locked but no cover PNG; continue cover generation")
            resume = "cover_preview" if resume == "cover_locked" else resume

    article = project_dir / "content" / "final-article.md"
    hash_ok = True
    if (state.get("locks") or {}).get("article"):
        if not article.is_file():
            issues.append("article locked but final-article.md missing")
            hash_ok = False
        elif state.get("article_sha256"):
            digest = sha256_file(article)
            if digest != state["article_sha256"]:
                issues.append("final-article.md hash does not match article_sha256")
                hash_ok = False

    return {
        "ok": bool(state) and hash_ok,
        "state": state,
        "resume_from": resume,
        "issues": issues,
        "rewritten": rewritten,
        "recovered_at": _utc_now(),
    }


def _last_successful_state(project_dir: Path) -> Optional[str]:
    """Read the last successful ``new_state`` from the operation log.

    Args:
        project_dir: Project root.

    Returns:
        Status string, or ``None`` if no successful record exists.
    """
    path = operations_path(project_dir)
    if not path.is_file():
        return None
    last: Optional[str] = None
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("success") and rec.get("new_state") in STATUSES:
                last = str(rec["new_state"])
    except (OSError, json.JSONDecodeError):
        return last
    return last


def init_project(project_dir: Path, project_name: Optional[str] = None) -> Dict[str, Any]:
    """Create a new project state if ``state.json`` does not exist.

    Args:
        project_dir: Project root to create.
        project_name: Optional display name; defaults to the folder name.

    Returns:
        Existing or newly created state.

    Raises:
        StateMachineError: If an existing state is invalid.
    """
    state_path = project_dir / "state.json"
    if state_path.is_file():
        return get_current_state(project_dir)
    now = _utc_now()
    state = {
        "project_name": project_name or project_dir.name,
        "skill_id": "yihang-idea-to-visual",
        "status": "thought_review",
        "created_at": now,
        "updated_at": now,
        "thought_mode": "standard",
        "thought_skipped": False,
        "article_version": None,
        "title_version": None,
        "platform_id": None,
        "canvas": None,
        "locks": default_locks(),
        "notes": "Created by project_state_machine.init_project",
    }
    with project_lock(project_dir):
        if state_path.is_file():
            return get_current_state(project_dir)
        for rel in (
            "source",
            "thought",
            "content",
            "design",
            "previews/cover",
            "previews/editorial",
            "pages",
            "output/cover",
            "output/pages",
            "history",
            "history/articles",
        ):
            (project_dir / rel).mkdir(parents=True, exist_ok=True)
        atomic_write_json(state_path, state)
        if not versions_path(project_dir).is_file():
            atomic_write_json(
                versions_path(project_dir),
                {"skill_id": "yihang-idea-to-visual", "versions": []},
            )
        _log(
            project_dir,
            operation_id=uuid.uuid4().hex,
            operation_type="init_project",
            previous_state=None,
            new_state="thought_review",
            success=True,
        )
    return state


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser.

    Returns:
        Configured ``ArgumentParser``.
    """
    parser = argparse.ArgumentParser(
        description="Yihang Idea to Visual project state machine"
    )
    parser.add_argument("--project", type=Path, required=True)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("get")
    sub.add_parser("init")
    p_tr = sub.add_parser("transition")
    p_tr.add_argument("--to", required=True)
    p_tr.add_argument("--confirm", action="store_true")
    p_tr.add_argument("--skip-thought", action="store_true")
    p_lock = sub.add_parser("lock-article")
    p_lock.add_argument("--article", type=Path, required=True)
    p_lock.add_argument("--confirm", action="store_true")
    p_lock.add_argument("--reason", default="user confirmed article lock")
    p_stage = sub.add_parser("lock-stage")
    p_stage.add_argument("--stage", required=True)
    p_stage.add_argument("--confirm", action="store_true")
    p_unlock = sub.add_parser("unlock-stage")
    p_unlock.add_argument("--stage", required=True)
    p_unlock.add_argument("--confirm", action="store_true")
    p_unlock.add_argument("--reason", required=True)
    p_rev = sub.add_parser("revise-article")
    p_rev.add_argument("--confirm", action="store_true")
    p_rev.add_argument("--reason", required=True)
    sub.add_parser("recover")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point.

    Args:
        argv: Optional argument vector. Defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code. ``0`` on success, ``1`` on failure.
    """
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "get":
            result: Any = get_current_state(args.project)
        elif args.cmd == "init":
            result = init_project(args.project)
        elif args.cmd == "transition":
            result = transition_state(
                args.project,
                args.to,
                confirmed=args.confirm,
                thought_skipped=args.skip_thought,
            )
        elif args.cmd == "lock-article":
            text = args.article.read_text(encoding="utf-8")
            result = lock_article(
                args.project, text, confirmed=args.confirm, reason=args.reason
            )
        elif args.cmd == "lock-stage":
            result = lock_stage(args.project, args.stage, confirmed=args.confirm)
        elif args.cmd == "unlock-stage":
            result = unlock_stage(
                args.project,
                args.stage,
                confirmed=args.confirm,
                reason=args.reason,
            )
        elif args.cmd == "revise-article":
            result = begin_article_revision(
                args.project, reason=args.reason, confirmed=args.confirm
            )
        elif args.cmd == "recover":
            result = recover_project(args.project)
        else:
            raise StateMachineError(f"unknown command {args.cmd}")
    except (StateMachineError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
