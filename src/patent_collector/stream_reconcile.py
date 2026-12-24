"""Ordered comparisons and independent collection-manifest verification."""
import json
from itertools import zip_longest
from .revision_recovery import verify_revision, verify_file


def stream(db, query, params=()):
    cursor = db.execute(query, params)
    while batch := cursor.fetchmany(256):
        yield from batch


def assert_equal(source, target):
    sentinel = object()
    for left, right in zip_longest(source, target, fillvalue=sentinel):
        if left != right:
            raise ValueError('Mirror row mismatch')


def missing_ordered(source, target):
    """Both inputs ordered by the unique three-column asset key."""
    target = iter(target)
    right = next(target, None)
    for left in source:
        if right is not None and right[:3] < left[:3]:
            raise ValueError('Unexpected mirror asset')
        if right is not None and right[:3] == left[:3]:
            if json.loads(right[3]) != json.loads(left[3]):
                raise ValueError('Mirror asset conflict')
            right = next(target, None)
        else:
            yield left
    if right is not None:
        raise ValueError('Unexpected mirror asset')


def verify_manifest(root, journal, year, digest, payload, assets):
    entry = journal.execute('SELECT payload FROM recovery_asset_manifest WHERE year=? AND digest=?', (year,digest)).fetchone()
    if entry is None:
        raise ValueError('Recovery manifest unavailable')
    expected = json.loads(entry[0])
    if not isinstance(expected, list):
        raise ValueError('Invalid recovery manifest')
    assets = list(assets)
    if len(expected) != len(assets):
        raise ValueError('Manifest asset count mismatch')
    for ordinal, (row, item) in enumerate(zip(assets, expected)):
        if row[2] != ordinal or json.loads(row[3]) != item:
            raise ValueError('Manifest asset mismatch')
        if item.get('status') == 'PRESENT':
            h = item.get('sha256')
            verify_file(root, f'recovery/assets/{h}', h)
    verify_revision(root,digest,payload,assets)
