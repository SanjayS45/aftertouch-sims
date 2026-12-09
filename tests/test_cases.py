import pytest

from aftertouch_sims.cases import CASES
from aftertouch_sims.film import simulate


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.key)
def test_the_simulation_gives_the_expected_verdict(case):
    _, grades, _ = simulate(case, film=False)
    assert all(g.success for g in grades) == case.passes


def test_physical_failures_have_one_clear_cause():
    by_key = {c.key: c for c in CASES}
    for g in simulate(by_key["fail-drops-short"], film=False)[1]:
        assert g.missed and not g.displaced and not g.wrongly_binned
    for g in simulate(by_key["fail-knocks-neighbour"], film=False)[1]:
        assert g.displaced and not g.missed and not g.wrongly_binned


def test_ignoring_one_factor_cannot_pass_a_group():
    by_key = {c.key: c for c in CASES}
    for key in ("fail-memoryless-direct", "fail-instruction-blind-order", "fail-noop-restraint"):
        assert sum(g.success for g in simulate(by_key[key], film=False)[1]) < 4
