import pytest
from measure import measure_layer, list_layers, describe_layers

SAMPLE = "sample_plan.dxf"  # small plan with known answers


def test_wall_length():
    # DUVAR layer in the sample plan is 44 m in total
    assert measure_layer(SAMPLE, "DUVAR") == pytest.approx(44.0)


def test_door_length():
    # KAPI layer has a single 1 m line
    assert measure_layer(SAMPLE, "KAPI") == pytest.approx(1.0)


def test_list_layers():
    # both layers should be found
    assert set(list_layers(SAMPLE)) == {"DUVAR", "KAPI"}


def test_describe_layers():
    # entity counts per layer must match the sample plan
    assert describe_layers(SAMPLE) == {
        "DUVAR": {"LWPOLYLINE": 1, "LINE": 1},
        "KAPI": {"LINE": 1},
    }
