#include <stdio.h>

void reverse(int numbers[], int size)
{
    int left = 0;
    int right = size - 1;

    while (left < right)
    {
        int temp = numbers[left];
        numbers[left] = numbers[right];
        numbers[right] = temp;
        left++;
        right--;
    }
}

void printArray(int numbers[], int size)
{
    int i;

    for (i = 0; i < size; i++)
        printf("%d ", numbers[i]);
    printf("\n");
}

int main()
{
    int first[5] = {1, 2, 3, 4, 5};
    int second[4] = {10, 20, 30, 40};

    reverse(first, 5);
    reverse(second, 4);
    printArray(first, 5);
    printArray(second, 4);
    return 0;
}
