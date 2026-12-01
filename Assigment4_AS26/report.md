# Assignment 4: Booking the Hall

**Course:** CSF302 | **Student:** Tandin Wangchuk | **Units:** 6 and 7 (dynamic programming, greedy algorithms)

## 1. Summary

The hall manager accepts the request that ends earliest, if it fits. I wanted to find out if this earns the most money. It does not. I wrote two greedy rules, a dynamic programming (DP) solution and a brute-force checker. I tested them and compared their revenue. The DP solution always matched brute force. The manager's rule did not.

Files: `booking.py` (Part A), `test_booking.py` (Part B, 10 tests, all passing), and this report.

## 2. Part A and B: What I Built and Tested

I wrote four functions. Each returns `(total_fee, chosen_indices)`.

| Function | Idea |
|---|---|
| `greedy_earliest_finish` | Sort by finish time. Accept each request that fits. |
| `greedy_highest_fee` | Sort by fee, highest first. Accept each request that fits. |
| `best_schedule` | DP. Sort by finish time, use `p(j)` and the recurrence below. Then trace back to find the chosen requests. |
| `brute_force` | Try every subset and keep the best valid one. Used only for checking. |

My tests covered these cases:

- The example in the assignment (greedy gives 7500, DP gives 10000).
- No requests, one request, all overlapping, none overlapping and back-to-back requests (ending at 12 and starting at 12 both fit).
- 1,000 random inputs of 0 to 10 requests: `best_schedule` always matched `brute_force` (the task asked for at least 500).
- 500 random inputs with equal fees: `greedy_earliest_finish` always gave the optimal total.
- Both counterexamples from Part C.
- A check that every answer from the greedy rules was a valid schedule with no overlaps.

All 10 tests passed.

## 3. Part C: Analysis

### 3.1 Counterexamples

Each request is `(start, finish, fee)`.

**Earliest finish fails.**
`[(0, 4, 100), (2, 10, 5000)]`

- Earliest finish takes `(0, 4, 100)` first, because it ends at 4. The second request starts at 2, so it no longer fits. Total: **100**.
- The best choice is `(2, 10, 5000)`. Total: **5000**.
- *Why it fails:* this rule only looks at the finish time. It never looks at the fee. A request that ends early can still be worth very little, and it can block a very valuable one.

**Highest fee fails.**
`[(0, 10, 100), (0, 5, 60), (5, 10, 60)]`

- Highest fee takes `(0, 10, 100)`. The other two overlap with it. Total: **100**.
- The best choice is the two short requests. Total: 60 + 60 = **120**.
- *Why it fails:* this rule only looks at the fee. It ignores how much time a request uses. One big request can use up time that two smaller ones could share and earn more together.

### 3.2 Why the DP recurrence is correct

First I sort the requests by finish time. Let `OPT(j)` be the best total fee using only the first `j` requests. Let `p(j)` be the number of requests (among the ones before `j`) that finish no later than request `j` starts.

**OPT(j) = max( OPT(j−1), fee_j + OPT(p(j)) )**

Look at request `j`. There are only two choices:

1. **We do not use request j.** Then the best we can do is the best answer for the first `j−1` requests, which is `OPT(j−1)`.
2. **We use request j.** Then every other chosen request must fit with `j`. Because the list is sorted by finish time, the requests that fit are exactly the first `p(j)` requests. So the rest of the schedule is the best schedule of those requests, which is `OPT(p(j))`. We add `fee_j`.

This is *optimal substructure*: the best answer for `j` is built from the best answers of smaller problems. If the rest of the schedule were not the best one, we could swap in a better one and earn more, which is a contradiction. Taking the larger of the two choices gives the true optimum. The base case is `OPT(0) = 0`.

To get the chosen requests, I start at `j = n`. If `fee_j + OPT(p(j)) > OPT(j−1)`, request `j` was used, so I record it and jump to `p(j)`. Otherwise I move to `j−1`.

### 3.3 Revenue ratio: greedy vs optimal

I ran 1,000 random inputs with 50 requests each (fixed seed 2026). Each request started between hour 0 and 24, lasted 1 to 8 hours, and had a random fee between 100 and 10,000. The ratio is *greedy revenue ÷ optimal revenue*. A ratio of 1.00 means the greedy rule was optimal.

**Table 1: Greedy revenue as a fraction of the optimum (1,000 inputs, 50 requests each)**

| Rule | Average ratio | Worst ratio | Inputs where it was not optimal |
|---|---|---|---|
| Earliest finish | 0.785 | 0.390 | 995 of 1,000 |
| Highest fee | 0.833 | 0.483 | 930 of 1,000 |

These numbers depend on how I made the random data. Fees in my data did not depend on how long the event was. Real halls may have different patterns.

### 3.4 Time complexity

Let n be the number of requests.

| Function | Time | Reason |
|---|---|---|
| `greedy_earliest_finish` | O(n log n) | Sorting. Then one pass, comparing with only the last accepted request. |
| `greedy_highest_fee` | O(n²) | Sorting is O(n log n), but each request is checked against all accepted requests, which can be up to n. |
| `best_schedule` | O(n log n) | Sorting, then a binary search for each `p(j)`, then one DP pass and a trace back. |
| `brute_force` | O(2ⁿ · n log n) | 2ⁿ subsets, and each one is sorted and checked. This is why it is only used for n ≤ 15. |

## 4. Part D: Critical Reflection

*I answered questions 1, 2 and 3.*

**1. Testing and correctness.**
Passing tests did not show that my greedy rules were correct. On 500 random inputs of 0 to 10 requests, earliest finish matched the optimum 267 times (53%), and highest fee matched it 454 times (91%). Highest fee looked almost perfect on small inputs, but it was only about 83% as good on average with 50 requests. Small random inputs often have no tricky overlap, so the rule passes by luck. Tests can show that a program is wrong, but they cannot show that it is right for every input. A proof, such as the one for DP in Section 3.2, is needed for that.

**2. Should the manager keep the simple rule?**
No, in my results. Earliest finish earned only 78.5% of the best revenue on average, so about 21% of possible income was lost. In the worst case it earned only 39%. It was not optimal in 995 of 1,000 inputs. The DP solution is not harder to run: it also takes O(n log n) time, and 50 requests run instantly. I would keep the simple rule only if every booking paid the same fee, because then it is optimal. These results come from random data, so the manager should also check them against real bookings.

**3. Why does greedy work with equal fees but fail with different fees?**
When fees are equal, the goal is just to fit as many events as possible. Finishing as early as possible leaves the most time for later events. If any other schedule picked a different first event, I could swap it for the earliest-finishing one without losing anything, because the earliest one ends first and cannot block more. Repeating this shows the greedy answer is as good as any other. When fees are different, there are two things to balance: how much time an event uses, and how much money it pays. Earliest finish only sees the time. So a cheap event ending early can block an expensive one, as in the counterexample in Section 3.1. The swap argument breaks, because the swapped event may pay less. DP fixes this by comparing the money for both choices at every step.

*(Reflection length: under 400 words.)*
