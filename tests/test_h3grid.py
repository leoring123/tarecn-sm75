from tarecn.h3grid import snap_frames, snap_size


def test_size_already_aligned():
    assert snap_size(480, 864) == (480, 864)


def test_size_rounds_down_to_32():
    assert snap_size(854, 480) == (832, 480)
    assert snap_size(479, 863) == (448, 832)


def test_size_minimum():
    assert snap_size(10, 10) == (160, 160)


def test_frames_valid_values_unchanged():
    for n in (39, 56, 73, 90, 107):
        assert snap_frames(n) == n


def test_frames_round_up_to_grid():
    assert snap_frames(80) == 90
    assert snap_frames(1) == 5
    assert snap_frames(22) == 22
