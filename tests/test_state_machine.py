"""Project state machine: transitions, locks, recovery, and concurrency."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "yihang-idea-to-visual"
SCRIPTS = SKILL / "scripts"
SCHEMA = json.loads((SKILL / "schemas" / "project-state.schema.json").read_text(encoding="utf-8"))


def _load():
    spec = importlib.util.spec_from_file_location(
        "project_state_machine", SCRIPTS / "project_state_machine.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["project_state_machine"] = mod
    spec.loader.exec_module(mod)
    return mod


sm = _load()

ARTICLE_V1 = "第一段：锁定后的正文必须原样保留。\n\n第二段：版本升级不能覆盖旧快照。\n"
ARTICLE_V2 = "第一段：锁定后的正文必须原样保留。\n\n第二段：这是用户确认后的新版本。\n"


def _project(tmp_path: Path) -> Path:
    project = tmp_path / "demo-project"
    sm.init_project(project, project_name="demo-project")
    return project


def _to_article_review(project: Path, *, skip: bool = True) -> None:
    if skip:
        sm.transition_state(project, "article_review", thought_skipped=True)
    else:
        sm.transition_state(project, "thought_ready", confirmed=True)
        sm.transition_state(project, "article_review", confirmed=True)


def _lock_v1(project: Path) -> dict:
    _to_article_review(project)
    return sm.lock_article(project, ARTICLE_V1, confirmed=True, reason="lock v1")


def _ops(project: Path) -> list[dict]:
    path = project / "history" / "operations.jsonl"
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def test_init_state_matches_schema(tmp_path):
    project = _project(tmp_path)
    state = sm.get_current_state(project)
    Draft202012Validator(SCHEMA).validate(state)
    assert state["status"] == "thought_review"
    template = json.loads(
        (SKILL / "assets" / "templates" / "project-template" / "state.json").read_text(
            encoding="utf-8"
        )
    )
    Draft202012Validator(SCHEMA).validate(template)


def test_legal_forward_path(tmp_path):
    project = _project(tmp_path)
    sm.transition_state(project, "thought_ready", confirmed=True)
    sm.transition_state(project, "article_review", confirmed=True)
    sm.lock_article(project, ARTICLE_V1, confirmed=True)
    sm.transition_state(project, "title_review", confirmed=True)
    sm.lock_stage(project, "title", confirmed=True)
    sm.transition_state(project, "platform_selected", confirmed=True)
    sm.transition_state(project, "cover_preview", confirmed=True)
    sm.lock_stage(project, "cover", confirmed=True)
    sm.transition_state(project, "editorial_preview", confirmed=True)
    sm.lock_stage(project, "editorial", confirmed=True)
    sm.transition_state(project, "pages_generated", confirmed=True)
    sm.transition_state(project, "review", confirmed=True)
    sm.transition_state(project, "finalized", confirmed=True)
    state = sm.transition_state(project, "exported", confirmed=True)
    assert state["status"] == "exported"
    assert state["locks"]["article"] is True
    Draft202012Validator(SCHEMA).validate(state)


def test_title_locked_may_enter_cover_preview(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    sm.transition_state(project, "title_review", confirmed=True)
    sm.lock_stage(project, "title", confirmed=True)
    state = sm.transition_state(project, "cover_preview", confirmed=True)
    assert state["status"] == "cover_preview"


def test_thought_skip_is_the_only_unconfirmed_jump(tmp_path):
    project = _project(tmp_path)
    with pytest.raises(sm.StateMachineError, match="explicit skip"):
        sm.transition_state(project, "article_review")
    state = sm.transition_state(project, "article_review", thought_skipped=True)
    assert state["status"] == "article_review"
    assert state["thought_skipped"] is True


@pytest.mark.parametrize(
    "current,target",
    [
        ("article_locked", "cover_preview"),
        ("title_review", "cover_preview"),
        ("thought_review", "article_locked"),
        ("article_review", "title_review"),
        ("cover_preview", "editorial_preview"),
    ],
)
def test_illegal_transitions_rejected(tmp_path, current, target):
    ok, reason = sm.validate_transition(current, target, confirmed=True, thought_skipped=True)
    assert ok is False
    assert "illegal" in reason or "requires" in reason


def test_illegal_transition_does_not_mutate_state(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    before = (project / "state.json").read_text(encoding="utf-8")
    with pytest.raises(sm.StateMachineError, match="illegal transition"):
        sm.transition_state(project, "cover_preview", confirmed=True)
    after = (project / "state.json").read_text(encoding="utf-8")
    assert json.loads(before)["status"] == "article_locked"
    assert json.loads(after)["status"] == "article_locked"


def test_cover_lock_requires_confirmation(tmp_path):
    ok, reason = sm.validate_transition("cover_preview", "cover_locked", confirmed=False)
    assert ok is False
    assert "confirmation" in reason
    ok, _ = sm.validate_transition("cover_preview", "cover_locked", confirmed=True)
    assert ok is True


def test_article_lock_writes_hash_version_and_snapshot(tmp_path):
    project = _project(tmp_path)
    state = _lock_v1(project)
    article = (project / "content" / "final-article.md").read_text(encoding="utf-8")
    digest = sm.sha256_text(article)
    assert state["status"] == "article_locked"
    assert state["article_version"] == "article_v001"
    assert state["article_sha256"] == digest
    assert state["article_locked_at"]
    assert state["locks"]["article"] is True
    snap = project / "history" / "articles" / "article_v001.md"
    assert snap.read_text(encoding="utf-8") == article
    versions = json.loads((project / "history" / "versions.json").read_text(encoding="utf-8"))
    assert versions["versions"][-1]["sha256"] == digest
    Draft202012Validator(SCHEMA).validate(state)


def test_article_lock_requires_confirmation_and_blocks_generic_transition(tmp_path):
    project = _project(tmp_path)
    _to_article_review(project)
    with pytest.raises(sm.StateMachineError, match="confirmation"):
        sm.lock_article(project, ARTICLE_V1, confirmed=False)
    with pytest.raises(sm.StateMachineError, match="lock_article"):
        sm.transition_state(project, "article_locked", confirmed=True)


def test_locked_article_cannot_be_silently_overwritten(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    with pytest.raises(sm.StateMachineError, match="silently overwritten"):
        sm.lock_article(project, ARTICLE_V2, confirmed=True)
    text = (project / "content" / "final-article.md").read_text(encoding="utf-8")
    assert "旧快照" in text


def test_article_version_upgrade_keeps_old_snapshot(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    sm.transition_state(project, "title_review", confirmed=True)
    sm.lock_stage(project, "title", confirmed=True)
    revised = sm.begin_article_revision(
        project, reason="user changed paragraph 2", confirmed=True
    )
    assert revised["status"] == "article_review"
    assert revised["locks"]["article"] is False
    assert revised["locks"]["title"] is False
    assert "reconfirm" in revised["notes"]
    state = sm.lock_article(project, ARTICLE_V2, confirmed=True, reason="lock v2")
    assert state["article_version"] == "article_v002"
    v1 = (project / "history" / "articles" / "article_v001.md").read_text(encoding="utf-8")
    v2 = (project / "history" / "articles" / "article_v002.md").read_text(encoding="utf-8")
    assert "旧快照" in v1
    assert "新版本" in v2
    assert state["article_sha256"] == sm.sha256_text(v2)
    versions = json.loads((project / "history" / "versions.json").read_text(encoding="utf-8"))
    types = [item["type"] for item in versions["versions"]]
    assert types.count("article_locked") == 2
    assert "article_revision_started" in types


def test_repeat_lock_same_article_is_idempotent(tmp_path):
    project = _project(tmp_path)
    first = _lock_v1(project)
    second = sm.lock_article(project, ARTICLE_V1, confirmed=True)
    assert second["article_version"] == first["article_version"]
    assert second["article_sha256"] == first["article_sha256"]
    versions = json.loads((project / "history" / "versions.json").read_text(encoding="utf-8"))
    assert sum(1 for item in versions["versions"] if item["type"] == "article_locked") == 1


def test_repeat_transition_same_status_is_noop(tmp_path):
    project = _project(tmp_path)
    sm.transition_state(project, "thought_ready", confirmed=True)
    again = sm.transition_state(project, "thought_ready", confirmed=True)
    assert again["status"] == "thought_ready"
    ops = _ops(project)
    assert any(item["operation_type"] == "transition_noop" for item in ops)


def test_corrupt_state_json_is_detected_and_recovered(tmp_path):
    project = _project(tmp_path)
    sm.transition_state(project, "thought_ready", confirmed=True)
    (project / "state.json").write_text("{not-json", encoding="utf-8")
    with pytest.raises(sm.StateMachineError, match="invalid JSON"):
        sm.get_current_state(project)
    report = sm.recover_project(project)
    assert report["rewritten"] is True
    assert report["state"]["status"] == "thought_ready"
    recovered = sm.get_current_state(project)
    assert recovered["status"] == "thought_ready"


def test_recover_without_log_fails_on_corrupt_state(tmp_path):
    project = tmp_path / "broken"
    project.mkdir()
    (project / "state.json").write_text("{bad", encoding="utf-8")
    with pytest.raises(sm.StateMachineError, match="cannot recover"):
        sm.recover_project(project)


def test_recover_resume_when_pages_missing(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    sm.transition_state(project, "title_review", confirmed=True)
    sm.lock_stage(project, "title", confirmed=True)
    sm.transition_state(project, "cover_preview", confirmed=True)
    sm.lock_stage(project, "cover", confirmed=True)
    sm.transition_state(project, "editorial_preview", confirmed=True)
    sm.lock_stage(project, "editorial", confirmed=True)
    sm.transition_state(project, "pages_generated", confirmed=True)
    report = sm.recover_project(project)
    assert report["resume_from"] == "editorial_locked"
    assert any("no PNG" in item for item in report["issues"])
    assert sm.get_current_state(project)["status"] == "pages_generated"


def test_recover_detects_article_hash_mismatch(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    (project / "content" / "final-article.md").write_text("tampered\n", encoding="utf-8")
    report = sm.recover_project(project)
    assert report["ok"] is False
    assert any("hash" in item for item in report["issues"])


def test_concurrent_lock_conflict(tmp_path):
    project = _project(tmp_path)
    holder = subprocess.Popen(
        [
            sys.executable,
            "-c",
            (
                "import sys, time\n"
                "from pathlib import Path\n"
                "sys.path.insert(0, sys.argv[1])\n"
                "from project_state_machine import ProjectLock\n"
                "lock = ProjectLock(Path(sys.argv[2]), timeout_s=2)\n"
                "lock.acquire()\n"
                "print('LOCKED', flush=True)\n"
                "time.sleep(2.5)\n"
                "lock.release()\n"
            ),
            str(SCRIPTS),
            str(project),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        deadline = time.time() + 5
        line = ""
        while time.time() < deadline:
            if holder.stdout is None:
                break
            line = holder.stdout.readline()
            if "LOCKED" in line:
                break
            time.sleep(0.05)
        assert "LOCKED" in line
        with pytest.raises(sm.StateMachineError, match="lock busy|conflict"):
            sm.ProjectLock(project, timeout_s=0.3).acquire()
    finally:
        holder.wait(timeout=8)


def test_version_conflict_is_explicit(tmp_path):
    project = _project(tmp_path)
    state = sm.get_current_state(project)
    stale = state["updated_at"]
    state["updated_at"] = "2099-01-01T00:00:00Z"
    sm.atomic_write_json(project / "state.json", state)
    with pytest.raises(sm.StateMachineError, match="version conflict"):
        sm._write_state(project, sm.get_current_state(project), stale)


def test_operation_log_contains_required_fields(tmp_path):
    project = _project(tmp_path)
    sm.transition_state(project, "thought_ready", confirmed=True)
    with pytest.raises(sm.StateMachineError):
        sm.transition_state(project, "cover_preview", confirmed=True)
    ops = _ops(project)
    assert ops
    required = {
        "operation_id",
        "timestamp",
        "previous_state",
        "new_state",
        "operation_type",
        "success",
        "error_message",
    }
    for item in ops:
        assert required.issubset(item)
    assert any(item["success"] is True for item in ops)
    assert any(item["success"] is False and item["error_message"] for item in ops)


def test_unlock_title_returns_to_title_review(tmp_path):
    project = _project(tmp_path)
    _lock_v1(project)
    sm.transition_state(project, "title_review", confirmed=True)
    sm.lock_stage(project, "title", confirmed=True)
    state = sm.unlock_stage(
        project, "title", confirmed=True, reason="user wants another title"
    )
    assert state["status"] == "title_review"
    assert state["locks"]["title"] is False


def test_cli_help_and_illegal_transition(tmp_path):
    help_proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "project_state_machine.py"), "--help"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )
    assert help_proc.returncode == 0
    assert "usage:" in (help_proc.stdout + help_proc.stderr).lower()

    project = _project(tmp_path)
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "project_state_machine.py"),
            "--project",
            str(project),
            "transition",
            "--to",
            "cover_preview",
            "--confirm",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )
    assert proc.returncode == 1
    assert "illegal transition" in (proc.stderr + proc.stdout)
