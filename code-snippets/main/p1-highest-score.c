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
