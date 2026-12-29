"""Regression tests for layer membership when importing raw CSV edges."""

import numpy as np
import pandas as pd
import pytest

from mlnlib.preparation import RawCSVtoMLN


def load_raw(tmp_path, files, symmetrize=False):
    paths = []
    for index, rows in enumerate(files):
        path = tmp_path / f"edges-{index}.csv"
        path.write_text("source,target,layer\n" + rows)
        paths.append(str(path))

    network = RawCSVtoMLN(
        edge_conf={"input_folder_prefix": "", "files": paths, "sep": ",", "colmap": ""},
        layer_conf={"symmetrize_all": symmetrize, "symmetrize": []},
    )
    network.nodes = pd.DataFrame({"label": [10, 20, 30], "id": [0, 1, 2]})
    network.layers = pd.DataFrame({
        "layer": [0, 1], "binary": [1, 2], "label_long": ["first", "second"]
    })
    network.init_edges()
    network.read_all_edges()
    return network.A


@pytest.mark.parametrize("files", [
    ["10,20,0\n10,20,0\n"],
    ["10,20,0\n", "10,20,0\n"],
])
def test_repeated_membership_counts_once(tmp_path, files):
    matrix = load_raw(tmp_path, files)
    assert matrix.nnz == 1
    assert matrix[0, 1] == 1


def test_repeated_edges_preserve_other_layers_and_direction(tmp_path):
    matrix = load_raw(tmp_path, [
        "10,20,0\n10,20,1\n20,10,1\n",
        "10,20,0\n20,30,0\n",
    ])
    assert matrix.dtype == np.uint64
    np.testing.assert_array_equal(matrix.toarray(), [[0, 3, 0], [2, 0, 1], [0, 0, 0]])


def test_symmetrize_keeps_endpoints_and_real_loops(tmp_path):
    matrix = load_raw(tmp_path, ["10,20,0\n20,10,0\n30,10,1\n30,30,1\n"], symmetrize=True)
    np.testing.assert_array_equal(matrix.toarray(), [[0, 1, 2], [1, 0, 0], [2, 0, 2]])
