import random
from booking import (greedy_earliest_finish, greedy_highest_fee,
                     best_schedule, brute_force, _compatible)

EXAMPLE = [(9, 12, 3000), (10, 16, 8000), (13, 17, 4000), (12, 14, 2500), (16, 18, 2000)]


def random_requests(rng, n, equal_fee=False):
    reqs = []
    for _ in range(n):
        s = rng.randint(0, 24)
        f = s + rng.randint(1, 8)
        fee = 1000 if equal_fee else rng.randint(100, 10000)
        reqs.append((s, f, fee))
    return reqs


def check_valid(requests, result):
    total, chosen = result
    assert _compatible(requests, chosen)
    assert total == sum(requests[i][2] for i in chosen)


def test_example_from_brief():
    assert greedy_earliest_finish(EXAMPLE) == (7500, [0, 3, 4])
    assert best_schedule(EXAMPLE) == (10000, [1, 4])


def test_dp_matches_brute_force_on_random_inputs():
    rng = random.Random(4)
    for _ in range(1000):
        reqs = random_requests(rng, rng.randint(0, 10))
        dp = best_schedule(reqs)
        assert dp[0] == brute_force(reqs)[0]
        check_valid(reqs, dp)


def test_no_requests():
    for f in (greedy_earliest_finish, greedy_highest_fee, best_schedule, brute_force):
        assert f([]) == (0, [])


def test_one_request():
    for f in (greedy_earliest_finish, greedy_highest_fee, best_schedule, brute_force):
        assert f([(1, 3, 500)]) == (500, [0])


def test_all_overlapping():
    reqs = [(0, 10, 100), (1, 9, 300), (2, 8, 200)]
    assert best_schedule(reqs) == (300, [1])
    assert greedy_highest_fee(reqs) == (300, [1])
    assert brute_force(reqs) == (300, [1])


def test_none_overlapping():
    reqs = [(0, 1, 10), (2, 3, 20), (4, 5, 30)]
    for f in (greedy_earliest_finish, greedy_highest_fee, best_schedule, brute_force):
        assert f(reqs) == (60, [0, 1, 2])


def test_back_to_back():
    reqs = [(9, 12, 100), (12, 14, 200), (14, 16, 300)]
    for f in (greedy_earliest_finish, greedy_highest_fee, best_schedule, brute_force):
        assert f(reqs) == (600, [0, 1, 2])


def test_greedy_earliest_finish_optimal_when_fees_equal():
    rng = random.Random(7)
    for _ in range(500):
        reqs = random_requests(rng, rng.randint(0, 10), equal_fee=True)
        assert greedy_earliest_finish(reqs)[0] == best_schedule(reqs)[0]


def test_greedy_rules_fail_on_counterexamples():
    a = [(0, 4, 100), (2, 10, 5000)]
    assert greedy_earliest_finish(a)[0] < best_schedule(a)[0]
    b = [(0, 10, 100), (0, 5, 60), (5, 10, 60)]
    assert greedy_highest_fee(b)[0] < best_schedule(b)[0]


def test_greedy_results_are_always_valid():
    rng = random.Random(11)
    for _ in range(300):
        reqs = random_requests(rng, rng.randint(0, 12))
        check_valid(reqs, greedy_earliest_finish(reqs))
        check_valid(reqs, greedy_highest_fee(reqs))
