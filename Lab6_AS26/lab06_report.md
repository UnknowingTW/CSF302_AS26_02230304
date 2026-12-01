# Lab 06 Report: Dynamic Programming

**Course:** CSF302 | **Student:** Tandin Wangchuk | **Notes:** 6.1 DP Principles, 6.2 Rod Cutting, 6.3 Matrix Chain, 6.4 LCS, 6.5 Optimal BST

I wrote four Python programs for this lab: `lab06_q1_rodcutting.py`, `lab06_q2_matrixchain.py`, `lab06_q3_lcs.py` and `lab06_q4_obst.py`. Every answer was checked against a second method (a different version of the same algorithm or a brute-force search). All times were measured on my own computer, so other machines will give different numbers but the same pattern.

---

## Q1: Rod Cutting

### Aim
To find the best way to cut a rod of length n to get the most money, using three methods, and to compare how much work each one does.

### Method
The prices for lengths 1 to 10 were 1, 5, 8, 9, 10, 17, 17, 20, 24, 30. For lengths above 10, I used p[i] = 3i.

For each length j, the best revenue is the best of "first piece of length i, then the best for the rest": **r(j) = max over i of ( p[i] + r(j − i) )**, with r(0) = 0.

1. **Naive recursion:** I called the function again for every possible first cut, with no memory of earlier answers.
2. **Top-down memoised:** same recursion, but I saved each answer in a table and looked it up when it was needed again.
3. **Bottom-up:** I filled the table from length 1 up to n with two loops. I also saved the first cut for each length, so I could list the pieces.

I counted every function call (including the first one and the calls that only looked up a saved answer). The bottom-up method has no recursive calls, so for it I counted the steps of the inner loop instead.

### Results

**Table 1: Best revenue and pieces for n = 1 to 10** (all three methods gave the same revenue)

| n | Max revenue | Pieces |
|---:|---:|:---|
| 1 | 1 | 1 |
| 2 | 5 | 2 |
| 3 | 8 | 3 |
| 4 | 10 | 2 + 2 |
| 5 | 13 | 2 + 3 |
| 6 | 17 | 6 |
| 7 | 18 | 1 + 6 |
| 8 | 22 | 2 + 6 |
| 9 | 25 | 3 + 6 |
| 10 | 30 | 10 |

Sometimes more than one way gives the same revenue (for example n = 7 can also be cut 2 + 2 + 3). The program shows the first one it found.

**Table 2: Number of calls and time**

| n | Naive calls | Naive time (s) | Memoised calls | Memoised time (s) | Bottom-up steps | Bottom-up time (s) |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 32 | 0.00001 | 16 | 0.0000036 | 15 | 0.0000018 |
| 10 | 1,024 | 0.00024 | 56 | 0.0000071 | 55 | 0.0000042 |
| 15 | 32,768 | 0.00791 | 121 | 0.0000132 | 120 | 0.0000079 |
| 20 | 1,048,576 | 0.23153 | 211 | 0.0000170 | 210 | 0.0000090 |
| 25 | 33,554,432 | 8.33468 | 326 | 0.0000352 | 325 | 0.0000149 |

The naive time is from one run. The other two times are the average of 2,000 runs, because one run is too short to measure.

![Q1 plot](lab6_q1_plot.png)

*Figure 1: Number of calls (left) and execution time (right) against n, on a log scale.*

### Explanation
- **The naive method repeats the same work.** To solve length n it solves every smaller length, and each of those solves all the lengths below it again. For example, the answer for length n − 2 is calculated again and again from many different branches. The number of calls doubles each time n grows by 1, so it is exactly **2ⁿ**. This is why the table shows 32, 1,024, 32,768 and so on. For n = 25 it made 33.5 million calls and took 8.3 seconds.
- **Memoisation solves each length only once.** There are only n + 1 different sub-problems (lengths 0 to n). Solving length j makes j calls, so the total is 1 + n(n + 1)/2 calls. For n = 25 that is 326 calls, which is about 100,000 times fewer than the naive method. The time grows as **O(n²)**.
- **Bottom-up does the same work without recursion.** It does n(n + 1)/2 steps (325 for n = 25). It was about 2 times faster than the memoised version in my tests, because it has no function-call overhead.
- The memoised and bottom-up methods are both O(n²) time and O(n) space. For n = 25 the bottom-up method (0.000015 s) was more than 500,000 times faster than the naive method (8.3 s).

### Conclusion
Rod cutting has overlapping sub-problems and optimal substructure, so dynamic programming turns an exponential algorithm (2ⁿ) into a quadratic one (n²).

---

## Q2: Matrix Chain Multiplication

### Aim
To find the cheapest order for multiplying a chain of matrices, where cost is the number of scalar multiplications.

### Method
Matrix Aᵢ has size p[i−1] × p[i]. Let m[i][j] be the minimum cost for the chain Aᵢ ... Aⱼ. Then

**m[i][j] = min over k of ( m[i][k] + m[k+1][j] + p[i−1] · p[k] · p[j] )**, and m[i][i] = 0.

I filled the table by chain length, from 2 up to n. I saved the best split k for each cell and used it to print the parenthesisation. For the check, I wrote a recursive brute-force search that tries every split with no table. I used it for chains of up to 8 matrices. I also found the cost of the left-to-right order ((A1A2)A3)....

### Results

| Test | Dimensions | Optimal cost | Optimal order | Left-to-right cost | Left-to-right ÷ optimal |
|---|---|---:|---|---:|---:|
| 1 | ⟨30, 35, 15, 5, 10, 20, 25⟩ | 15,125 | ((A1(A2A3))((A4A5)A6)) | 40,500 | 2.68 |
| 2 | ⟨5, 4, 6, 2, 7⟩ | 158 | ((A1(A2A3))A4) | 250 | 1.58 |
| R1 | ⟨57, 10, 36, 53, 21, 7, 5, 14⟩ | 24,480 | ((A1(A2(A3(A4(A5A6)))))A7) | 207,081 | 8.46 |
| R2 | ⟨42, 35, 53, 52, 28, 25, 54, 6, 22⟩ | 63,066 | ((A1(A2(A3(A4(A5(A6A7))))))A8) | 360,066 | 5.71 |
| R3 | ⟨56, 17, 51, 60, 31, 39, 39⟩ | 167,178 | (A1((((A2A3)A4)A5)A6)) | 476,952 | 2.85 |
| R4 | ⟨11, 17, 41, 40, 49, 56, 51, 21, 47⟩ | 131,505 | (((((((A1A2)A3)A4)A5)A6)A7)A8) | 131,505 | 1.00 |
| R5 | ⟨48, 10, 59, 32, 26, 10, 28, 56⟩ | 75,160 | (A1(((((A2A3)A4)A5)A6)A7)) | 260,064 | 3.46 |

Tests 1 and 2 are the two given chains. R1 to R5 are the 5 random chains (3 to 8 matrices, sizes from 5 to 60, fixed seed). The expected answer for test 1, 15,125, was found. For every row, the brute-force search gave exactly the same minimum cost. I also ran an extra check on 500 more random chains of 1 to 8 matrices, and the DP matched brute force every time.

**The m table for test 1** (row i, column j):

| | j=1 | j=2 | j=3 | j=4 | j=5 | j=6 |
|---|---:|---:|---:|---:|---:|---:|
| i=1 | 0 | 15,750 | 7,875 | 9,375 | 11,875 | **15,125** |
| i=2 | | 0 | 2,625 | 4,375 | 7,125 | 10,500 |
| i=3 | | | 0 | 750 | 2,500 | 5,375 |
| i=4 | | | | 0 | 1,000 | 3,500 |
| i=5 | | | | | 0 | 5,000 |
| i=6 | | | | | | 0 |

### Observations
- The order of multiplication changes the cost a lot, even though the final matrix is the same. In test 1, going left to right needed 40,500 multiplications, which is 2.7 times more than the best order. In random chain R1 it was 8.5 times more.
- Left-to-right is not always bad. In chain R4 the best order was left-to-right, so the ratio was 1.00. You cannot know this without calculating.
- The brute-force search looks at every way of placing the brackets. For 8 matrices there are 429 ways, and the number grows very fast (the Catalan numbers). The DP has only about n²/2 table cells and tries up to n splits in each, so its time is **O(n³)** and its space is **O(n²)**.

### Conclusion
The DP found the cheapest order in every test, and always agreed with brute force. Choosing the order well can save a large amount of work.

---

## Q3: Longest Common Subsequence

### Aim
To find the longest common subsequence (LCS) of two strings, to compare the DP with brute force, and to use the LCS to compare two text files.

### Method
Let c[i][j] be the LCS length of the first i letters of X and the first j letters of Y.
- If X[i] = Y[j], then c[i][j] = c[i−1][j−1] + 1.
- Otherwise, c[i][j] = max( c[i−1][j], c[i][j−1] ).

I filled the table row by row. To find an actual LCS, I started at the bottom-right corner. If the letters matched I kept the letter and moved diagonally, otherwise I moved to the neighbour with the larger value. For the **space-optimised version** I kept only the previous row and the current row, because each cell uses only the row above and the cell to its left. For **brute force** I tried all 2ᵐ subsequences of X and checked each one against Y.

### Results

**LCS table for X = ABCBDAB and Y = BDCABA** (rows are X, columns are Y):

| | | B | D | C | A | B | A |
|---|---:|---:|---:|---:|---:|---:|---:|
| | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **A** | 0 | 0 | 0 | 0 | 1 | 1 | 1 |
| **B** | 0 | 1 | 1 | 1 | 1 | 2 | 2 |
| **C** | 0 | 1 | 1 | 2 | 2 | 2 | 2 |
| **B** | 0 | 1 | 1 | 2 | 2 | 3 | 3 |
| **D** | 0 | 1 | 2 | 2 | 2 | 3 | 3 |
| **A** | 0 | 1 | 2 | 2 | 3 | 3 | 4 |
| **B** | 0 | 1 | 2 | 2 | 3 | 4 | **4** |

The LCS length is **4**, and the LCS I reconstructed was **BCBA**. It is not the only one. BCAB and BDAB are also common subsequences of length 4. The two-row version also returned 4. On 1,000 random pairs of short strings, the table, the two-row version and brute force always gave the same length.

**Table: running time for strings of equal length** (random letters from A to D)

| Length | LCS length | DP time (s) | Brute force time (s) |
|---:|---:|---:|---:|
| 5 | 3 | 0.000004 | 0.000017 |
| 6 | 4 | 0.000006 | 0.000031 |
| 7 | 3 | 0.000008 | 0.000075 |
| 8 | 4 | 0.000009 | 0.000146 |
| 9 | 4 | 0.000012 | 0.000353 |
| 10 | 6 | 0.000014 | 0.000575 |
| 11 | 5 | 0.000017 | 0.001681 |
| 12 | 8 | 0.000020 | 0.002665 |
| 13 | 9 | 0.000023 | 0.005318 |
| 14 | 8 | 0.000027 | 0.012200 |
| 15 | 8 | 0.000030 | 0.028101 |
| 16 | 10 | 0.000035 | 0.055667 |
| 17 | 10 | 0.000040 | 0.124788 |
| 18 | 7 | 0.000048 | 0.358110 |

![Q3 plot](lab6_q3_plot.png)

*Figure 2: LCS running time against string length (log scale on the y-axis).*

### Observations
- The brute-force time grew by about 2 to 3 times for every extra letter, which is exponential growth. At length 18 it took 0.36 s, which is about 7,000 times longer than the DP (0.000048 s). A few more letters would make brute force unusable.
- The DP time grew slowly, about as the product of the two lengths, so it is **O(mn)**.
- Time complexity: DP is O(mn), brute force is O(2ᵐ · n). Space: the full table is O(mn), and the two-row version is O(min(m, n)). The two-row version can give only the length, not the LCS itself, because the older rows are thrown away.

### Diff of two text files
I wrote two short files, `file_a.txt` (old version) and `file_b.txt` (new version), and treated each line as one letter. The lines in the LCS were marked unchanged. The other lines in the old file were marked with `-` (removed) and the other lines in the new file with `+` (added). The program checked that the unchanged and removed lines rebuild the old file, and the unchanged and added lines rebuild the new file. The output was:

```
--- file_a.txt
+++ file_b.txt
  Hall booking notes
- Opening hours: 8am to 8pm
+ Opening hours: 8am to 9pm
  Fee for weddings: Nu 8000
- Fee for workshops: Nu 3000
+ Fee for workshops: Nu 3500
  Tea is served free
+ Parking is available
  Chairs: 100
  Contact: front desk
+ Bookings close one week before the event

Unchanged: 5 (equals LCS length 5), removed: 2, added: 4
```

A changed line shows up as one removed line and one added line, because the diff only knows if a whole line is equal or not. The program can also compare any two files from the command line: `python lab06_q3_lcs.py old.txt new.txt`.

### Conclusion
The LCS DP is a fast and exact method (O(mn)), and it is the same idea that is used by tools that compare files.

---

## Q4 (Optional): Optimal Binary Search Tree

### Aim
To build the binary search tree with the lowest expected search cost for five keys, when each key and each "not found" gap has a known probability.

### Method
Let p[i] be the chance of searching for key kᵢ, and q[i] the chance of searching for a value that falls in the gap dᵢ (between keys). Let e[i][j] be the expected cost of the best tree for keys kᵢ to kⱼ, and w[i][j] the total probability of that part.

- e[i][i−1] = q[i−1] (an empty tree is just one dummy key)
- w[i][j] = w[i][j−1] + p[j] + q[j]
- e[i][j] = min over r of ( e[i][r−1] + e[r+1][j] + w[i][j] ), where kᵣ is the root

I saved the best root for each range. To check the answer independently, I tried every possible tree shape (42 trees for 5 keys) and added up probability × (depth + 1) for each one, with no table.

### Results
Given p = 0.15, 0.10, 0.05, 0.10, 0.20 and q = 0.05, 0.10, 0.05, 0.05, 0.05, 0.10:

> **Expected search cost = 2.75**

This matches the expected value, and the brute-force search over all 42 trees also gave 2.75.

**Best root for each range** (row i, column j):

| | j=1 | j=2 | j=3 | j=4 | j=5 |
|---|---:|---:|---:|---:|---:|
| i=1 | 1 | 1 | 2 | 2 | **2** |
| i=2 | | 2 | 2 | 2 | 4 |
| i=3 | | | 3 | 4 | 5 |
| i=4 | | | | 4 | 5 |
| i=5 | | | | | 5 |

**Structure of the optimal tree** (k = real key, d = dummy key):

```
k2
    left : k1
        left : d0
        right: d1
    right: k5
        left : k4
            left : k3
                left : d2
                right: d3
            right: d4
        right: d5
```

As a picture, the tree is:

```
            k2
          /    \
        k1      k5
       /  \    /  \
     d0   d1  k4   d5
             /  \
           k3   d4
          /  \
        d2   d3
```

### Observations
- The root is k2, not the key with the highest chance (k5, 0.20). The best tree balances the whole weight of the left and right sides, but it still puts k5 near the top (depth 2) because it is the most likely key.
- The DP has O(n²) cells and tries up to n roots for each, so its time is **O(n³)**. The brute force has to look at every tree, and the number of trees grows very fast.

### Conclusion
The DP found the optimal tree with expected cost 2.75, and the brute-force check agreed.

---

## Overall Summary

| Problem | Naive / brute force | DP time | DP space |
|---|---|---|---|
| Rod cutting | O(2ⁿ) | O(n²) | O(n) |
| Matrix chain | exponential (Catalan number of orders) | O(n³) | O(n²) |
| LCS | O(2ᵐ · n) | O(mn) | O(mn), or O(min(m, n)) for length only |
| Optimal BST | exponential (all trees) | O(n³) | O(n²) |

In all four problems the best answer to a big problem is built from the best answers to smaller problems (optimal substructure), and the same smaller problems come up many times (overlapping sub-problems). Saving each answer once is what makes the DP fast.
