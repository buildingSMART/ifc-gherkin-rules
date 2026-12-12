import csv
import glob
import json
import os

import pytest

RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'features', 'resources')
TABLES = sorted(
    glob.glob(os.path.join(RESOURCES, '*', 'pset_definitions.csv'))
    + glob.glob(os.path.join(RESOURCES, '*', 'qto_definitions.csv'))
)


def make_obj(s):
    # As in features/steps/steps/propertysets_qtys_units.py
    if s:
        return json.loads(s.replace("'", '"'))
    else:
        return ''


@pytest.mark.parametrize('path', TABLES, ids=lambda p: os.path.relpath(p, RESOURCES))
def test_definitions_can_be_read(path):
    csv.field_size_limit(1 << 30)
    with open(path, newline='') as f:
        for row in csv.DictReader(f):
            for column in ('property_definitions', 'applicable_entities'):
                try:
                    make_obj(row[column])
                except json.JSONDecodeError as e:
                    pytest.fail(f"{row['Name']} {column}: {e}")
