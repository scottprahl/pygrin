"""Check that every notebook in docs runs without errors."""

from pathlib import Path

import nbclient
import nbformat
import pytest

DOCS = Path(__file__).resolve().parent.parent / "docs"


@pytest.mark.parametrize("path", sorted(DOCS.glob("*.ipynb")), ids=lambda path: path.name)
def test_notebook_runs(path):
    """Execute a notebook from its own directory; any cell error fails the test."""
    notebook = nbformat.read(path, as_version=4)
    nbclient.NotebookClient(notebook, timeout=600, resources={"metadata": {"path": DOCS}}).execute()
