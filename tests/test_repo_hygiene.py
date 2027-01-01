from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_makefile_python_diff_filter_matches_dot_py_suffix():
    """The Makefile filter must not require a literal backslash before .py."""
    makefile = (ROOT / "Makefile").read_text()

    assert "grep -E '\\.py$$'" in makefile
    assert "grep -E '\\\\.py$$'" not in makefile


def test_lint_workflow_python_diff_filter_matches_dot_py_suffix():
    """The GitHub Actions diff filter must match changed Python files."""
    workflow = (ROOT / ".github" / "workflows" / "lint.yml").read_text()

    assert workflow.count("--diff-filter=ACMRTUXB") == 2
    assert "grep -E '\\.py$'" in workflow
    assert "grep -E '\\\\.py$'" not in workflow


def test_image_workflow_attests_before_latest_moves():
    """`latest` must never name an image without signed build provenance."""
    workflow = (ROOT / ".github" / "workflows" / "image.yml").read_text()

    assert "latest=false" in workflow  # the build itself must not push `latest`
    pushed = workflow.index("uses: docker/build-push-action@")
    attested = workflow.index("uses: actions/attest-build-provenance@")
    moved = workflow.index('imagetools create --tag "$IMAGE:latest" "$IMAGE@$DIGEST"')
    assert pushed < attested < moved
    assert "push-to-registry: true" in workflow[attested:moved]
