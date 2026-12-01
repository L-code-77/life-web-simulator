# -*- coding: utf-8 -*-
"""内容层回归测试：Schema、唯一性、引用完整性与分片完整性。"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from content.audit import collect_events, run_audit
from content.loader import load_content
from content.schema import EFFECT_KEYS

BACKEND = os.path.join(os.path.dirname(__file__), "..", "backend")
SYSTEMS = {"cultivation", "vampire", "beast", "mech", "spirit",
           "art", "magic", "psychic", "faith"}


@pytest.fixture(scope="module")
def data():
    return load_content(BACKEND)


@pytest.fixture(scope="module")
def report():
    return run_audit()


def test_content_has_no_schema_errors(report):
    assert report["errors"] == [], report["errors"][:5]


def test_event_volume(report):
    assert report["counts"]["main"] >= 900
    assert report["counts"]["stage"] == 5
    assert report["counts"]["fallback"] == 54


def test_event_ids_unique(data):
    groups = collect_events(data)
    ids = [event["id"] for group in groups.values() for event in group]
    assert len(ids) == len(set(ids))


def test_effect_keys_whitelisted(data):
    groups = collect_events(data)
    unknown = []
    for group in groups.values():
        for event in group:
            for choice in event.get("choices") or []:
                for key in (choice.get("effects") or {}):
                    if key not in EFFECT_KEYS:
                        unknown.append((event.get("id"), key))
    assert unknown == []


def test_chain_targets_exist(data):
    groups = collect_events(data)
    ids = {event["id"] for group in groups.values() for event in group}
    missing = []
    for event in groups["main"]:
        for choice in event.get("choices") or []:
            chain = choice.get("chain") or {}
            target = chain.get("next_event")
            if target and target not in ids:
                missing.append((event["id"], target))
    assert missing == []


def test_stage_events_complete(data):
    stage = data.get("stage_events") or {}
    assert set(stage) == {"3", "7", "12", "15", "18"}
    for age, event in stage.items():
        assert event.get("choices"), age
        assert event.get("title"), age


def test_system_fallbacks_complete(data):
    fallbacks = data.get("system_fallbacks") or {}
    assert set(fallbacks) == SYSTEMS
    for system_id, events in fallbacks.items():
        assert len(events) == 6, system_id
        for event in events:
            assert len(event.get("choices") or []) == 3, (system_id, event.get("id"))
            assert "{sys}" in event.get("id", ""), (system_id, event.get("id"))


def test_age_band_coverage(report):
    for band, count in report["stats"]["age_bands"].items():
        assert count >= 30, (band, count)


def test_warning_codes_are_known(report):
    allowed = {"title_duplicate", "desc_duplicate", "single_choice",
               "tags_missing", "weight_missing"}
    codes = {item["code"] for item in report["warnings"]}
    assert codes <= allowed
