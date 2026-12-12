from pathlib import Path

from scripts.check_public_tree import check_public_tree


def test_current_tracked_tree_is_publication_safe() -> None:
    assert check_public_tree(Path(__file__).resolve().parents[1]) == []


def test_local_logs_and_private_repository_link_are_rejected(tmp_path: Path) -> None:
    onboarding = tmp_path / "docs" / "onboarding"
    onboarding.mkdir(parents=True)
    (onboarding / "README.md").write_text(
        "https://github.com/" + "Hackerismydream/" + "myna",
        encoding="utf-8",
    )

    findings = check_public_tree(
        tmp_path,
        tracked_paths=["report.md", "HISTORY.md", "docs/onboarding/README.md"],
    )

    assert "forbidden path: report.md" in findings
    assert "forbidden path: HISTORY.md" in findings
    assert any("private repository reference" in finding for finding in findings)


def test_project_guidance_and_reviewed_documentation_are_publishable(tmp_path: Path) -> None:
    paths = [
        "AGENTS.md",
        ".github/workflows/ci.yml",
        "docs/roadmap.md",
        "docs/assets/demo.png",
        "docs/evaluation/swe-bench-lite.md",
    ]
    assert check_public_tree(tmp_path, tracked_paths=paths) == []
    assert check_public_tree(tmp_path, tracked_paths=["docs/evaluation/raw/trial.json"]) == [
        "forbidden benchmark artifact path: docs/evaluation/raw/trial.json"
    ]


def test_secret_bearing_file_extensions_are_rejected(tmp_path: Path) -> None:
    key = tmp_path / "tests" / "fixtures" / "live.pem"
    key.parent.mkdir(parents=True)
    key.write_text("not a real key", encoding="utf-8")

    assert check_public_tree(tmp_path, tracked_paths=["tests/fixtures/live.pem"]) == [
        "forbidden secret-bearing file: tests/fixtures/live.pem"
    ]


def test_raw_benchmark_results_and_real_environment_tests_are_rejected(tmp_path: Path) -> None:
    result = tmp_path / "benchmarks" / "new_pack" / "results" / "raw-run.json"
    result.parent.mkdir(parents=True)
    result.write_text("{}", encoding="utf-8")
    real_test = tmp_path / "tests" / "integration" / "test_private_real_provider.py"
    real_test.parent.mkdir(parents=True)
    real_test.write_text("", encoding="utf-8")

    assert check_public_tree(
        tmp_path,
        tracked_paths=[
            "benchmarks/new_pack/results/raw-run.json",
            "tests/integration/test_private_real_provider.py",
        ],
    ) == [
        "forbidden benchmark artifact path: benchmarks/new_pack/results/raw-run.json",
        "forbidden real-environment test path: tests/integration/test_private_real_provider.py",
    ]
