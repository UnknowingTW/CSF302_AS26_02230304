# Lab 02 Report

**Course:** CSF302 | **Student:** Tandin Wangchuk | **Topic:** Step counts of algorithms

In this lab I wrote three programs in Python and counted the steps each one took. The code files are `q1_prime.py`, `q2_mergesort.py` and `q3_matrix.py`. Each program saves its own graph as a PNG file.

---

## Q1: Prime Number Testing

### Aim
To test if a number `n` is prime with two methods and compare how many divisions each one needs.

### Method
- **Naive method:** I divided `n` by every number from 2 to n−1. I stopped early if I found a divisor.
- **Optimised method:** I divided `n` only by the numbers from 2 up to √n. I also stopped early on a divisor.
- I counted one step for each division.
- I used 12 numbers. They included the large prime 1,000,003 and 100,140,049, which is 10,007², the square of a prime. The program also lets the user type their own numbers.
- As the optional part, I wrote the Sieve of Eratosthenes.

### Results

| n | Result | Naive steps | Optimised steps |
|---:|:---|---:|---:|
| 2 | prime | 0 | 0 |
| 29 | prime | 27 | 4 |
| 97 | prime | 95 | 8 |
| 1,009 | prime | 1,007 | 30 |
| 7,919 | prime | 7,917 | 87 |
| 65,537 | prime | 65,535 | 255 |
| 999,999 | composite | 2 | 2 |
| 1,000,001 | composite | 100 | 100 |
| 1,000,003 | prime | 1,000,001 | 999 |
| 10,000,019 | prime | 10,000,017 | 3,161 |
| 100,000,007 | prime | 100,000,005 | 9,999 |
| 100,140,049 | composite | 10,006 | 10,006 |

Both methods gave the same answer for every number.

![Q1 plot](q1_plot.png)

*Figure 1: Step count against n on a log-log scale.*

**Sieve of Eratosthenes (optional).** I listed all primes up to 100 (25 primes, starting 2, 3, 5, 7, 11 and ending 89, 97). For n = 1,000,003 the sieve found 78,499 primes using 2,122,051 marking steps. That is about 2 steps per number, which is very small compared with testing each number one by one.

### Observations
- **The optimised method is faster.** For primes, the naive method needed about n steps and the optimised method needed about √n steps. For 100,000,007, that was 100,000,005 steps against 9,999 steps, which is about 10,000 times fewer.
- **For composite numbers, both methods took the same steps.** A composite number always has a divisor of at most √n, so both methods found it at the same moment. For 100,140,049, both stopped at 10,006 steps because the smallest divisor is 10,007.
- **Worst case.** Large primes and squares of primes are the hardest inputs, because the first divisor is found late or never.

### Conclusion
The optimised method (up to √n) is the faster algorithm. Its time is O(√n), compared with O(n) for the naive method.

---

## Q2: Merge Sort Analysis

### Aim
To sort an array with Merge Sort and count the comparisons and moves for different kinds of data.

### Method
I wrote a menu-driven program with these options:

1. Generate n random numbers
2. Display the array
3. Sort ascending with Merge Sort
4. Sort descending with Insertion Sort
5. Step count table for random data
6. Step count table for already sorted data
7. Step count table for descending data
8. Plot comparisons against n for options 5, 6 and 7 (extra option I added)
0. Exit

I counted one **comparison** each time two elements were compared during merging. I counted one **move** each time an element was written into the merged output. I used n = 256, 512, 1024, 2048, 4096 and 8192, with a fixed random seed so I could repeat the results.

I tested the menu on a small array of 10 numbers first. Option 3 sorted it in 24 comparisons and 34 moves, and option 4 sorted it into descending order correctly.

### Results

**Table 2: Step counts for Merge Sort**

| n | Random: comparisons | Random: moves | Sorted: comparisons | Sorted: moves | Descending: comparisons | Descending: moves |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 1,713 | 2,048 | 1,024 | 2,048 | 1,024 | 2,048 |
| 512 | 3,971 | 4,608 | 2,304 | 4,608 | 2,304 | 4,608 |
| 1,024 | 8,946 | 10,240 | 5,120 | 10,240 | 5,120 | 10,240 |
| 2,048 | 19,954 | 22,528 | 11,264 | 22,528 | 11,264 | 22,528 |
| 4,096 | 43,953 | 49,152 | 24,576 | 49,152 | 24,576 | 49,152 |
| 8,192 | 96,094 | 106,496 | 53,248 | 106,496 | 53,248 | 106,496 |

The random column changes a little each time the program runs. The sorted and descending columns are always the same.

![Q2 plot](q2_plot.png)

*Figure 2: Comparisons against n. The sorted and descending lines have the same values, so they lie on top of each other.*

### Observations
- **Moves do not depend on the data.** Moves were exactly n × log₂n every time. For n = 256 that is 256 × 8 = 2,048.
- **Comparisons depend on the data.** Random data needed the most comparisons, a little below n log₂n. Sorted and descending data needed exactly (n/2) × log₂n comparisons, which is about half. This happens because when the two halves do not mix, merging stops comparing as soon as one half is used up.
- Sorted and descending data gave the same comparison counts, for the same reason.
- When n doubled, the steps a little more than doubled. This matches n log n growth.

### Conclusion
Merge Sort takes O(n log n) time in the best, average and worst cases. Its performance did not change much with the input order. Only the number of comparisons changed, by a factor of about 2.

---

## Q3: Square Matrix Multiplication

### Aim
To multiply two n × n matrices and count the scalar multiplications and additions.

### Method
I used the standard method with three loops. Each entry of the result is a sum of n products, so it needs n multiplications and n−1 additions. The program asks for n (a power of 2 from 2 to 64). Then it lets the user type the matrices or generate them randomly. It displays the result for n up to 8. For larger n the result is too big to display, so the program shows only a few numbers from the top-left corner.

To check my code, I multiplied [[1, 2], [3, 4]] by [[5, 6], [7, 8]] by hand and got [[19, 22], [43, 50]], which the program also gave. I also compared the results for every n from 2 to 64 with NumPy, and they matched.

### Results

| n | Scalar multiplications (n³) | Scalar additions (n²(n−1)) |
|---:|---:|---:|
| 2 | 8 | 4 |
| 4 | 64 | 48 |
| 8 | 512 | 448 |
| 16 | 4,096 | 3,840 |
| 32 | 32,768 | 31,744 |
| 64 | 262,144 | 258,048 |

![Q3 plot](q3_plot.png)

*Figure 3: Operation counts against n.*

### Observations
- The counts matched the formulas exactly: n³ multiplications and n²(n−1) additions.
- When n doubled, the number of operations went up by 8 times, because the time grows as n³.
- For large n, additions are almost the same as multiplications, since n²(n−1) is close to n³.

### Conclusion
The standard matrix multiplication method takes O(n³) time. Going from n = 32 to n = 64 raised the work from 32,768 to 262,144 multiplications, so large matrices become expensive very quickly.

---

## Overall Summary

| Question | Algorithm | Time complexity |
|---|---|---|
| Q1 | Naive prime test | O(n) |
| Q1 | Prime test up to √n | O(√n) |
| Q1 | Sieve of Eratosthenes | O(n log log n) |
| Q2 | Merge Sort | O(n log n) |
| Q3 | Standard matrix multiplication | O(n³) |
