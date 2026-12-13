"""
Outcomes stay small: the absence step reports an entity type with a count, and
expected_behave_output() serialises only the first items of a long list.
"""
import json
import os
import sys
from types import SimpleNamespace

import ifcopenshell
import pytest

REPOSITORY = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for path in (REPOSITORY, os.path.join(REPOSITORY, "features", "steps")):
    if path not in sys.path:
        sys.path.insert(0, path)

from main import run, ExecutionMode  # noqa: E402
from validation_handling import expected_behave_output  # noqa: E402
from validation_results import OutcomeSeverity, ValidationOutcome  # noqa: E402
from utils.ifc import count_per_entity_type  # noqa: E402


def behave_context(**userdata):
    return SimpleNamespace(config=SimpleNamespace(userdata=userdata), step=SimpleNamespace(name="the step text"))


@pytest.fixture(scope="module")
def points():
    model = ifcopenshell.file(schema="IFC4X3_ADD2")
    return [model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, float(i))) for i in range(60)]


@pytest.fixture(autouse=True)
def default_limit(monkeypatch):
    monkeypatch.delenv("OUTCOME_MAX_LIST_ITEMS", raising=False)


def test_observed_list_of_60_instances_keeps_50_and_the_total(points):
    observed = expected_behave_output(behave_context(), points, is_observed=True)
    assert observed == {"value": [f"IfcCartesianPoint(#{i})" for i in range(1, 51)], "total": 60}


def test_expected_list_of_60_instances_keeps_50_and_the_total(points):
    expected = expected_behave_output(behave_context(), tuple(points))
    assert expected == {"oneOf": [f"IfcCartesianPoint(#{i})" for i in range(1, 51)], "total": 60}


def test_list_within_the_limit_is_unchanged(points):
    observed = expected_behave_output(behave_context(), points[:50], is_observed=True)
    assert observed == {"value": [f"IfcCartesianPoint(#{i})" for i in range(1, 51)]}
    assert expected_behave_output(behave_context(), ["Body", "Axis"]) == {"oneOf": ["Body", "Axis"]}


def test_limit_comes_from_userdata_or_the_environment(points, monkeypatch):
    assert expected_behave_output(behave_context(max_items_per_outcome="3"), points, is_observed=True) == {
        "value": ["IfcCartesianPoint(#1)", "IfcCartesianPoint(#2)", "IfcCartesianPoint(#3)"], "total": 60}
    assert len(expected_behave_output(behave_context(max_items_per_outcome="0"), points, is_observed=True)["value"]) == 60
    monkeypatch.setenv("OUTCOME_MAX_LIST_ITEMS", "2")
    assert expected_behave_output(behave_context(), points, is_observed=True) == {
        "value": ["IfcCartesianPoint(#1)", "IfcCartesianPoint(#2)"], "total": 60}
    # an explicit definition wins over the environment
    assert expected_behave_output(behave_context(max_items_per_outcome="1"), points, is_observed=True)["value"] == [
        "IfcCartesianPoint(#1)"]


def test_long_set_keeps_the_first_sorted_items_and_the_total():
    names = frozenset(f"Pset_{i:03d}" for i in range(80))
    assert expected_behave_output(behave_context(), names) == {"oneOf": [f"Pset_{i:03d}" for i in range(50)], "total": 80}
    assert expected_behave_output(behave_context(), set(names), is_observed=True) == {
        "value": [f"Pset_{i:03d}" for i in range(50)], "total": 80}
    assert sorted(expected_behave_output(behave_context(), frozenset({"a", "b"}))) == ["a", "b"]  # short: as before


def test_outcomes_with_a_total_can_be_deduplicated_and_serialised(points):
    def outcome():
        return ValidationOutcome(
            severity=OutcomeSeverity.ERROR, feature="XYZ000 - Example",
            observed=expected_behave_output(behave_context(), points, is_observed=True),
            expected=expected_behave_output(behave_context(), points),
        )

    different = ValidationOutcome(
        severity=OutcomeSeverity.ERROR, feature="XYZ000 - Example",
        observed=expected_behave_output(behave_context(), points[:59], is_observed=True))
    # environment.py after_feature() deduplicates failed outcomes with set()
    assert len({outcome(), outcome(), different}) == 2
    stored = json.loads(json.dumps(outcome().to_dict(validation_task_public_id=1)))
    assert stored["observed"]["total"] == 60 and len(stored["observed"]["value"]) == 50
    assert stored["expected"]["total"] == 60 and len(stored["expected"]["oneOf"]) == 50


def test_count_per_entity_type(points):
    model = ifcopenshell.file(schema="IFC4")
    walls = [model.create_entity("IfcWall") for _ in range(2)]
    standard_case = [model.create_entity("IfcWallStandardCase") for _ in range(3)]
    assert count_per_entity_type(points, "IfcCartesianPoint") == [("IfcCartesianPoint", 60)]
    assert count_per_entity_type(walls + standard_case, "IfcWall") == [("IfcWallStandardCase", 3), ("IfcWall", 2)]
    assert count_per_entity_type((), "IfcRoof") == [("IfcRoof", 0)]
    # one outcome per type; they pass through the serialiser and stay hashable
    context = behave_context()
    outcomes = {ValidationOutcome(severity=OutcomeSeverity.ERROR, observed=expected_behave_output(
        context, ValidationOutcome(severity=OutcomeSeverity.ERROR, observed={"entity": name, "count": count}).observed,
        is_observed=True)) for name, count in count_per_entity_type(walls + standard_case, "IfcWall")}
    assert sorted(json.dumps(o.to_dict()["observed"], sort_keys=True) for o in outcomes) == [
        '{"count": 2, "entity": "IfcWall"}', '{"count": 3, "entity": "IfcWallStandardCase"}']


def test_ifc431_reports_entity_type_and_count_instead_of_instances():
    filename = os.path.join(REPOSITORY, "test", "files", "IFC", "ifc431", "fail-ifc431-sixty_face_bounds_in_abv.ifc")
    results = list(run(filename, execution_mode=ExecutionMode.TESTING))
    warnings = [r for r in results if r.get("severity") == "WARNING"]
    assert sorted((w["observed"]["entity"], w["observed"]["count"]) for w in warnings) == [
        ("IfcFaceOuterBound", 60), ("IfcPolyLoop", 60)]
    assert all(set(w["observed"]) == {"entity", "count"} and w["instance_id"] is None for w in warnings)
