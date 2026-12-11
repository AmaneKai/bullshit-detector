# Answer keys and code for tagging

## p1-highest-score

Facts in the answer key:

1. The program uses a function called printHighest that takes an array of scores and its size.
2. The main function calls printHighest on two arrays, one with six scores and one with three scores.
3. It starts by treating the first score as the highest score.
4. The loop starts at index 1, because index 0 is already the highest so far.
5. It replaces the highest score and its index only when a score is strictly bigger.
6. Because it needs a strictly bigger score, a tie keeps the earlier index.
7. It prints the highest score and the index where it first appears.
8. For the first array it prints 91 at index 3. For the second array it prints 50 at index 0.

The code does NOT do these:

- It does not sort the array.
- It does not use recursion.

Code:

```c
#include <stdio.h>

void printHighest(int scores[], int size)
{
    int highest = scores[0];
    int highestIndex = 0;
    int i;

    for (i = 1; i < size; i++)
    {
        if (scores[i] > highest)
        {
            highest = scores[i];
            highestIndex = i;
        }
    }

    printf("Highest score: %d at index %d\n", highest, highestIndex);
}

int main()
{
    int first[6] = {72, 88, 65, 91, 88, 54};
    int second[3] = {50, 50, 40};

    printHighest(first, 6);
    printHighest(second, 3);
    return 0;
}
```

## p4-hello-world

Facts in the answer key:

1. The program prints Hello World without writing the text as a string or as letters in the code.
2. One 64-bit number stores eight characters, one in each byte. From the lowest byte they are space, H, W, d, e, l, o and r.
3. A second number holds a list of 4-bit digits. Each digit is the index of the next letter to print.
4. Each loop step removes the lowest four bits of the second number.
5. Then it keeps only the lowest three bits of what remains. This gives an index from 0 to 7.
6. It multiplies that index by 8, because each letter takes 8 bits.
7. It shifts the letters number right by that many bits, so the chosen letter lands in the lowest byte, and putchar prints it.
8. The loop ends when the second number reaches zero.
9. Both numbers are written in hexadecimal.
10. The program prints one character at a time with putchar.
11. The loop is a while loop.
12. The lowest digit of the second number is never used, because the program shifts before it reads each digit.

The code does NOT do these:

- It does not store the text as a string.
- It does not use an array.
- It does not use an if statement.

Code:

```c
#include <stdio.h>

      unsigned  long long
     o =0x357620655410;int
    main(){while(o)putchar(
    0x726F6C6564574820ULL>>
     ( ( (o>>=4)&7)<<3));}
```

## p6-two-paths

Facts in the answer key:

1. The program starts at seven and prints eight numbers.
2. The loop counter increases inside the loop test, and the loop runs eight times.
3. The program has no if statement and no else.
4. The value x combined with 1 using bitwise AND gives 1 when x is odd and 0 when x is even.
5. The bitwise NOT of x combined with 1 using AND gives 1 when x is even and 0 when x is odd.
6. Each of the two possible next values is multiplied by its own switch, so exactly one next value counts.
7. The next value for an odd number is three times x plus one.
8. The next value for an even number is x shifted right by one bit, which halves it.
9. The program prints 7 22 11 34 17 52 26 13, each number followed by a space.
10. The program prints the current number before it computes the next one.
11. The variable x is a global variable.
12. The rule of halving even numbers and taking three times plus one for odd numbers is the Collatz rule.
13. The expression replaces an if-else with arithmetic, so the program picks the next value without a branch.

The code does NOT do these:

- It does not use the percent operator.
- It does not use recursion.

Code:

```c
#include <stdio.h>
         int x=7;int
      main(){for(int n=0
  ;n++<8;x=(x&1)*(3*x+1)+(~
x&1)*(x>>1))printf("%d ",x);}
```
