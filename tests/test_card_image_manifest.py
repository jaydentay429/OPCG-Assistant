"""Card-image manifest: content MD5 prefix and the 95% replacement guard."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import scripts.build_card_image_manifest as manifest_mod  # noqa: E402
from scripts.build_card_image_manifest import (  # noqa: E402
    ManifestRejected,
    apply_missing_entries,
    below_keep_ratio,
    content_md5_prefix,
    filename_card_id,
    is_generated_webp_name,
    load_manifest,
    main,
    manifest_from_etag_listing,
    manifest_from_rclone,
    merge_missing_entries,
    parse_rclone_hashsum,
    write_manifest,
)

DEPLOY = ROOT / ".github" / "workflows" / "deploy.yml"

MANIFEST = ROOT / "frontend" / "src" / "generated" / "card-image-manifest.json"


def test_content_md5_prefix_is_first_eight_hex_chars():
    assert content_md5_prefix(b"") == "d41d8cd9"
    assert content_md5_prefix(b"opcg") == "bd4551ef"
    assert len(content_md5_prefix(b"opcg")) == 8


def test_below_keep_ratio_rejects_more_than_five_percent():
    assert below_keep_ratio(94, 100) is True
    assert below_keep_ratio(95, 100) is False
    assert below_keep_ratio(100, 100) is False
    assert below_keep_ratio(0, 0) is False


def test_write_keeps_previous_when_new_count_drops_more_than_five_percent(tmp_path: Path):
    path = tmp_path / "card-image-manifest.json"
    previous = {f"ID-{i:04d}": "abcd1234" for i in range(100)}
    write_manifest(path, previous)
    original = path.read_bytes()
    shrunk = {f"ID-{i:04d}": "abcd1234" for i in range(94)}
    try:
        write_manifest(path, shrunk)
    except ManifestRejected as exc:
        assert "more than 5%" in str(exc)
    else:
        raise AssertionError("expected ManifestRejected")
    assert path.read_bytes() == original


def test_write_allows_exactly_ninety_five_percent(tmp_path: Path):
    path = tmp_path / "card-image-manifest.json"
    previous = {f"ID-{i:04d}": "abcd1234" for i in range(100)}
    write_manifest(path, previous)
    kept = {f"ID-{i:04d}": "abcd1234" for i in range(95)}
    write_manifest(path, kept)
    assert len(load_manifest(path)) == 95


def test_write_rejects_empty_and_leaves_previous(tmp_path: Path):
    path = tmp_path / "card-image-manifest.json"
    previous = {"OP13-001": "870e05eb"}
    write_manifest(path, previous)
    original = path.read_bytes()
    try:
        write_manifest(path, {})
    except ManifestRejected as exc:
        assert "empty" in str(exc)
    else:
        raise AssertionError("expected ManifestRejected")
    assert path.read_bytes() == original


def test_write_refuses_unreadable_previous(tmp_path: Path):
    path = tmp_path / "card-image-manifest.json"
    path.write_text("{", encoding="utf-8")
    try:
        write_manifest(path, {"OP13-001": "870e05eb"})
    except ManifestRejected as exc:
        assert "unreadable" in str(exc)
    else:
        raise AssertionError("expected ManifestRejected")
    assert path.read_text(encoding="utf-8") == "{"


def test_first_write_does_not_need_a_previous_file(tmp_path: Path):
    path = tmp_path / "nested" / "card-image-manifest.json"
    write_manifest(path, {"EB05-048": "f7a50a1d"})
    assert load_manifest(path) == {"EB05-048": "f7a50a1d"}


def test_first_rclone_run_can_replace_the_committed_snapshot(tmp_path: Path):
    """No previous file, or a previous file that is the CDN snapshot, both write.

    A VPS run after the first deploy sees the seeded snapshot. New R2 files
    (the snapshot plus later uploads) must replace it. A drop of more than 5%
    still refuses.
    """
    path = tmp_path / "card-image-manifest.json"
    snapshot = load_manifest(MANIFEST)
    assert snapshot["OP13-001"] == "870e05eb"
    write_manifest(path, snapshot)
    extra = {"OP18-021-P1": "4567abcd", "OP16-098-P2": "89abcdef"}
    assert all(key not in snapshot for key in extra)
    fresh = dict(snapshot)
    fresh.update(extra)
    write_manifest(path, fresh)
    saved = load_manifest(path)
    assert saved["OP18-021-P1"] == "4567abcd"
    assert saved["OP16-098-P2"] == "89abcdef"
    assert saved["OP13-001"] == "870e05eb"
    assert len(saved) == len(snapshot) + len(extra)


def test_rclone_hashsum_uses_filename_and_prefers_png():
    text = "\n".join(
        [
            "870e05eb5391791e66ce8fb538a17b27 OP13-001.png",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa OP13-001.jpg",
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb OP13-001.w320.870e05eb.webp",
            "cccccccccccccccccccccccccccccccc OP13-001.w200.870e05eb.webp",
            "dddddddddddddddddddddddddddddddd OP13-001.870e05eb.webp",
            "f7a50a1dec01b54fec9493bb029fdb6a EB05-048.png",
            "deadbeefdeadbeefdeadbeefdeadbeef EB01-001-P2 2.png",
            "not-a-hash notes.txt",
        ]
    )
    parsed = parse_rclone_hashsum(text)
    assert parsed["OP13-001"] == "870e05eb"
    assert parsed["EB05-048"] == "f7a50a1d"
    assert "EB01-001-P2" not in parsed
    assert "OP13-001.W320.870E05EB" not in parsed
    assert "notes" not in parsed
    assert filename_card_id("OP13-001.w320.870e05eb.webp") == ""
    assert filename_card_id("OP13-001.870e05eb.webp") == ""
    assert filename_card_id("OP18-005.webp") == "OP18-005"
    assert is_generated_webp_name("OP13-001.w200.870e05eb.webp") is True
    assert is_generated_webp_name("OP18-005.webp") is False


def test_etag_listing_rejects_multipart(tmp_path: Path):
    path = tmp_path / "listing.json"
    path.write_text(
        json.dumps({"objects": {"OP13-001.png": "870e05eb5391791e66ce8fb538a17b27-2"}}),
        encoding="utf-8",
    )
    try:
        manifest_from_etag_listing(path)
    except ManifestRejected as exc:
        assert "single-part" in str(exc)
    else:
        raise AssertionError("expected ManifestRejected")


def test_committed_snapshot_matches_known_cdn_bytes():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert data["OP13-001"] == "870e05eb"
    assert data["EB05-048"] == "3609c45f"
    assert data["EB05-046"] == "aefd558d"
    assert data["EB05-016"] == "e22c4713"
    assert data["EB05-016-P1"] == "f0de3b59"
    assert data["OP18-016"] == "f8a0b4f1"
    assert data["OP18-025"] == "7b3339d7"
    assert data["OP18-044"] == "972a0578"
    assert data["OP18-069"] == "ddbfcdc4"
    assert data["OP18-010"] == "2d003704"
    assert data["OP18-032"] == "e40e9646"
    assert data["OP18-052"] == "5ba5ebfa"
    assert data["OP18-063"] == "9edd6b85"
    assert data["OP18-085"] == "7a8857b3"
    assert data["OP18-091"] == "d2c97273"
    assert data["OP18-111"] == "43ac6568"
    assert data["EB05-059"] == "29764ed8"
    assert data["EB05-008"] == "5fd1581b"
    assert data["EB05-040"] == "d88f4308"
    assert data["OP18-076"] == "f4749b71"
    assert data["OP18-089"] == "877a852c"
    assert data["P-160"] == "aee899d7"
    assert data["OP18-106"] == "d1808e60"
    assert data["EB05-049"] == "16be5f3f"
    # ST37 / ST38: official Japanese art (2026-12-11), same bytes as the
    # Japanese card list files.
    assert data["ST37-001"] == "e40b4edf"
    assert data["ST37-013"] == "a881e4e8"
    assert data["ST38-001"] == "0ec15202"
    assert data["ST38-017"] == "fdb17756"
    # EB06 previews: official Japanese preview art from the official X posts
    # (printed SAMPLE), replaced by the daily sync once the card list has it.
    assert data["EB06-001"] == "e73f4a58"
    assert data["EB06-044"] == "d5491a02"
    assert data["EB06-056"] == "9cbd34ec"
    assert data["EB06-018"] == "c691efae"
    assert data["EB06-028"] == "9cb9e77e"
    assert data["EB06-035"] == "95866086"
    assert data["P-122"] == "ae7671f9"
    assert data["P-163"] == "097126fe"
    assert data["EB06-004"] == "aed7e0ae"
    assert data["EB06-026"] == "ae75a18b"
    assert data["EB06-031"] == "de69ef12"
    assert data["EB06-043"] == "9cc93c11"
    assert data["EB06-057"] == "c9dbf629"
    assert data["EB06-005"] == "3323b3fd"
    assert data["EB06-014"] == "99c80872"
    assert data["EB06-002"] == "477a2db9"
    assert data["EB06-012"] == "1fa1b1c5"
    assert data["EB06-027"] == "5d9601c8"
    assert data["EB06-036"] == "c2d96ce0"
    assert data["EB06-047"] == "6d00d445"
    assert data["EB06-053"] == "b905358e"
    assert data["EB06-038"] == "75ac0235"
    assert data["EB06-011"] == "1e3b572a"
    assert len(data) == 5476
    for missing in ("OP18-021-P1", "OP16-098-P2"):
        assert missing not in data


def test_merge_missing_keeps_server_hashes_and_adds_repo_only_keys():
    base = {"OP13-001": "870e05eb", "OP18-025": "136e365c"}
    additions = {"OP13-001": "ffffffff", "OP18-044": "274c36d9"}
    merged = merge_missing_entries(base, additions)
    assert merged["OP13-001"] == "870e05eb"
    assert merged["OP18-025"] == "136e365c"
    assert merged["OP18-044"] == "274c36d9"
    assert set(merged) == {"OP13-001", "OP18-025", "OP18-044"}


def test_apply_missing_entries_writes_only_when_a_key_is_new(tmp_path: Path, capsys):
    server = tmp_path / "server.json"
    repo = tmp_path / "repo.json"
    write_manifest(server, {"OP13-001": "870e05eb", "OP18-025": "136e365c"})
    write_manifest(repo, {"OP13-001": "ffffffff", "OP18-044": "274c36d9"})
    added = apply_missing_entries(server, repo)
    assert added == ["OP18-044"]
    saved = load_manifest(server)
    assert saved["OP13-001"] == "870e05eb"
    assert saved["OP18-025"] == "136e365c"
    assert saved["OP18-044"] == "274c36d9"
    untouched = server.read_bytes()
    assert apply_missing_entries(server, repo) == []
    assert server.read_bytes() == untouched

    assert main(["--merge-missing-from", str(repo), "--output", str(server)]) == 0
    out = capsys.readouterr().out
    assert "added 0\n" in out
    assert server.read_bytes() == untouched

    fresh = tmp_path / "missing.json"
    assert main(["--merge-missing-from", str(repo), "--output", str(fresh)]) == 1
    assert main(["--merge-missing-from", str(repo), "--output", str(server), "--from-cdn"]) == 2


class _HashProc:
    def __init__(self, stdout: str, stderr: str = "", code: int = 0) -> None:
        self.stdout = io.StringIO(stdout)
        self.stderr = io.StringIO(stderr)
        self.returncode = None
        self._code = code

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self.returncode = self._code
        return self._code


def test_write_replace_failure_keeps_the_previous_file(tmp_path: Path, monkeypatch):
    path = tmp_path / "card-image-manifest.json"
    write_manifest(path, {"OP13-001": "870e05eb"})
    original = path.read_bytes()

    def boom(_src, _dst):
        raise OSError("replace failed")

    monkeypatch.setattr(manifest_mod.os, "replace", boom)
    try:
        write_manifest(path, {"OP13-001": "870e05eb", "OP13-002": "aaaaaaaa"})
    except OSError as exc:
        assert "replace failed" in str(exc)
    else:
        raise AssertionError("expected OSError")
    assert path.read_bytes() == original
    assert list(tmp_path.iterdir()) == [path]


def test_successful_write_leaves_no_temp_file(tmp_path: Path):
    path = tmp_path / "card-image-manifest.json"
    write_manifest(path, {"OP13-001": "870e05eb"})
    write_manifest(path, {"OP13-001": "870e05eb", "OP13-002": "aaaaaaaa"})
    assert load_manifest(path)["OP13-002"] == "aaaaaaaa"
    assert list(tmp_path.iterdir()) == [path]


def test_rclone_progress_counts_objects_and_hides_names():
    lines = "".join(f"{i:032x} OP{i:04d}.png\n" for i in range(500))
    lines += "deadbeefdeadbeefdeadbeefdeadbeef SECRETVALUE.png\n"
    seen: dict = {}

    def popen(cmd, **kwargs):
        seen["cmd"] = cmd
        assert kwargs.get("text") is True
        assert "shell" not in kwargs
        return _HashProc(lines)

    logs: list[str] = []

    class Clock:
        def __init__(self) -> None:
            self.n = 0

        def __call__(self) -> int:
            self.n += 1
            return 0 if self.n <= 2 else 40

    parsed = manifest_from_rclone(
        "opcg-r2:opcg-packs",
        popen=popen,
        log=logs.append,
        every=500,
        interval_s=30,
        clock=Clock(),
    )
    assert seen["cmd"] == ["rclone", "hashsum", "MD5", "--download", "opcg-r2:opcg-packs"]
    assert not any(part == "sync" or str(part).startswith("--delete") for part in seen["cmd"])
    assert parsed["OP0000"] == f"{0:032x}"[:8]
    assert parsed["SECRETVALUE"] == "deadbeef"
    assert "hashsum start" in logs
    assert any("objects=500" in line for line in logs)
    assert any("objects=2" in line or "objects=501" in line for line in logs)
    blob = "\n".join(logs)
    assert "SECRETVALUE" not in blob
    assert "opcg-r2" not in blob
    assert "OP0000" not in blob


def test_rclone_heartbeat_when_stdout_is_idle(monkeypatch):
    chunks = iter(["870e05eb5391791e66ce8fb538a17b27 OP13-001.png\n", ""])

    class Stream:
        def fileno(self) -> int:
            return 7

        def readline(self) -> str:
            return next(chunks)

        def read(self) -> str:
            return ""

    class Proc:
        def __init__(self) -> None:
            self.stdout = Stream()
            self.stderr = io.StringIO("")
            self.returncode = None

        def poll(self):
            return None

        def wait(self, timeout=None):
            self.returncode = 0
            return 0

    calls = {"n": 0}

    def fake_select(fds, _write, _exc, _timeout):
        calls["n"] += 1
        if calls["n"] == 1:
            return [], [], []
        return [fds[0]], [], []

    monkeypatch.setattr(manifest_mod.select, "select", fake_select)
    logs: list[str] = []
    parsed = manifest_from_rclone(
        "opcg-r2:opcg-packs",
        popen=lambda cmd, **kwargs: Proc(),
        log=logs.append,
        every=500,
        interval_s=30,
        clock=lambda: 5,
    )
    assert parsed["OP13-001"] == "870e05eb"
    assert "hashsum running objects=0 elapsed_s=0" in logs
    assert all("OP13-001" not in line and "opcg-r2" not in line for line in logs)


def test_deploy_workflow_merges_repo_only_manifest_entries():
    text = DEPLOY.read_text(encoding="utf-8")
    pull_at = text.index("Pull card image manifest from VPS")
    build_at = text.index("name: Build frontend")
    publish_at = text.index("Add repo-only card image manifest entries on the VPS")
    assert pull_at < build_at < publish_at
    pull = text[pull_at:build_at]
    assert "card-image-manifest.repo.json" in pull
    assert "--merge-missing-from" in pull
    assert "using the VPS card-image manifest plus repo-only entries for this build" in pull
    publish = text[publish_at:]
    assert "--merge-missing-from" in publish
    assert '[ "${added:-0}" != "0" ]' in publish
    assert "wrote ${added} repo-only manifest entries onto the VPS" in publish
    assert "left it unchanged" in publish
    assert "seeded the VPS manifest from the committed snapshot" in publish
    assert "leaving the existing VPS card-image manifest in place" not in text
    assert "--exclude 'frontend/src/generated/card-image-manifest.json'" in text
