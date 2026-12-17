"""Optional tensor smoke test. The core offline suite needs no training stack."""

import pytest


def test_low_rank_checkpoint(tmp_path):
    torch = pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from safetensors.torch import load_file

    from model_improvement.invoice.__main__ import fit

    torch.manual_seed(42)
    x = torch.eye(3)
    y = torch.arange(3)
    head = torch.zeros(3, 3)
    path = tmp_path / "head.safetensors"
    adapted, log = fit((x, y), (x, y), head, path)
    saved = load_file(str(path))
    assert torch.equal(head, torch.zeros_like(head))
    assert torch.allclose(adapted, saved["B"] @ saved["A"])
    assert torch.linalg.matrix_rank(adapted) <= 2
    assert min(row[2] for row in log) < log[0][2]
    assert torch.nn.functional.cross_entropy(x @ adapted.T, y).item() == pytest.approx(
        min(row[2] for row in log)
    )
