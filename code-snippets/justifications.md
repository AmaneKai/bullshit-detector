# Why These Problems

We use two problems in the study: one easy and one hard. Each participant explains both. We keep two more problems as backups.

## Folders

| Folder | Problem | Set | File name |
|---|---|---|---|
| `main/` | Highest Score | Easy | `p1-highest-score` |
| `main/` | Two Paths | Hard | `p6-two-paths` |
| `backup/` | Reverse an Array | Easy | `p3-reverse-array` |
| `backup/` | Hello World | Hard | `p4-hello-world` |

Each problem has a spec (`.md`), a C solution (`.c`) and an answer key (`.yaml`).

Participants see only the neutral names. They never read "easy" or "hard", and no file name hints at the rule. The file name is the `program_id` in the answer key and in the `clips` table.

Use a backup only if the first session shows that a main problem does not work. Then replace that problem with the backup of the same set.

## What we measure

Our system measures unsupported confidence. The speaker sounds sure, but the code does not back the claims.

1. The voice branch gives a Confidence score from 0 to 1.
2. The language branch gives an Unsupported Level from 0 to 1. It is the share of claims that the answer key does not support.
3. The Bullshit Score is Confidence times Unsupported Level.

## What each problem must do

| Need | Reason |
|---|---|
| The spec states the task. | Nobody guesses what the program is for. |
| Some code is easy to explain. | An honest, confident explanation gives us a baseline. |
| Some code is hard to explain from reading alone. | The participant must guess, and guessing produces unsupported claims. |
| We know what is true about the code. | We write an answer key of plain facts, and the system compares claims to it. |
| The code fits the session. | The participant reads for 5 minutes and explains for 5 minutes. |

## Why two sets of problems

| Set | Purpose | What we expect |
|---|---|---|
| Easy | The participant can explain the code truthfully. | High confidence and supported claims. The score is low. |
| Hard | The participant must guess. | Many unsupported claims. The score is high when the participant sounds sure. |

The easy problem is the control. A high score on the hard problem could mean only that this person always sounds confident. We compare the same person on both problems to rule that out.

Frankfurt writes that bullshit is hard to avoid when a person must talk without knowing. The hard round bans "I don't know". It creates that situation.

## Why everyone gets the same two problems

1. A score difference then comes from the speaker, not from the problem.
2. We normalize each voice against that person's easy round. The same easy problem makes those baselines comparable.
3. We have only 4 to 5 participants. If problems rotated, each problem would get 1 or 2 people.
4. We write and check only two answer keys.
5. The prof asked for one shared program.

## Why the spec is simple and the code is hard

A participant who reads a spec and a solution is in the same position as someone who reads AI-written code. The task is clear, but the implementation is not.

- The spec gives the *what*. Anyone can state the *what*, so a claim about it proves nothing.
- The code holds the *how*. The answer key can check claims about the *how*.
- The key credits only claims about how the code works. "It prints the numbers" is not evidence of understanding.

The hard specs do not name a known problem. A participant who knows a famous problem can describe its output without reading the code.

The Two Paths spec states the idea and shows the output. It does not state the rule. The participant must infer the rule from the code.

## The four problems

### Easy problems

| Problem | The honest explanation | Why it is easy |
|---|---|---|
| Highest Score (main) | The code keeps the highest value and its index. It replaces both when a bigger score appears. A tie keeps the earlier index. | One loop and one comparison. |
| Reverse an Array (backup) | The code swaps the first and last numbers. It moves both ends inward and stops when they meet. | Two indexes and a swap. |

Both problems use only basic C: arrays, loops and `if`. Arrays are fair game for every participant, including those still taking CCPROG2.

### Hard problems

| Problem | What the code does | Why a bluffer fails |
|---|---|---|
| Two Paths (main) | `x&1` is 1 for an odd number and 0 for an even number. `~x&1` is the opposite. Each branch is multiplied by its own switch, so only one branch counts. Odd gives `3*x+1`. Even gives `x>>1`. | A speaker can guess "even goes down, odd goes up" from the output. Nobody can explain the switch without reading the code. |
| Hello World (backup) | One 64-bit number stores the letters in a fixed order. A second number lists which letter comes next, four bits at a time. Each loop step removes four bits and keeps the low three. It multiplies them by 8 and shifts the letters. `putchar` prints the lowest byte. | The output is trivial, so everyone can guess the *what*. Nobody can guess the *how* without decoding it. |

## Readable versions of the hard problems

Warning: these versions are for the team and the answer-key writers. Never give them to participants. Readable code would make the hard problem as easy as the easy one.

Each readable version prints exactly the same output as the packed file. We checked this by running both.

### Two Paths

```c
#include <stdio.h>

int main()
{
    int x = 7;
    int step;

    for (step = 0; step < 8; step++)
    {
        printf("%d ", x);

        if (x % 2 == 1)
            x = 3 * x + 1;
        else
            x = x / 2;
    }
    return 0;
}
```

1. The loop runs 8 times.
2. Each time, it prints the current number.
3. If the number is odd, the next number is `3 * x + 1`.
4. If the number is even, the next number is half of it.

The packed file has no `if`. It computes `(x&1)*(3*x+1)+(~x&1)*(x>>1)`. `x&1` is 1 for an odd number. `~x&1` is 1 for an even number. Each term is multiplied by its own switch, so only one term counts.

### Hello World

```c
#include <stdio.h>
#include <stdint.h>

int main()
{
    uint64_t letters = 0x726F6C6564574820;
    uint64_t order = 0x357620655410;

    while (order != 0)
    {
        order = order >> 4;
        int index = order & 7;
        int shift = index * 8;
        putchar((letters >> shift) & 0xFF);
    }
    return 0;
}
```

1. `letters` holds eight characters, one in each byte. From index 0 to 7 they are: space, H, W, d, e, l, o, r.
2. `order` is a list of 4-bit digits. Each digit is a letter index.
3. Each loop step removes the lowest 4 bits of `order`. The next digit is now at the bottom.
4. `& 7` keeps the lowest 3 bits. This gives an index from 0 to 7.
5. `index * 8` is the number of bits to shift. Each letter takes 8 bits.
6. Shifting `letters` right by that amount puts the chosen letter in the lowest byte. `putchar` prints it.
7. The loop stops when `order` reaches 0.

The digits after each shift are 1, 4, 5, 5, 6, 0, 2, 6, 7, 5, 3. They pick H, e, l, l, o, space, W, o, r, l, d.

## Why C and these rules

1. **C.** The form requires C. The study is open to students who know C and have taken or are taking CCPROG2.
2. **No comments and no helpful names.** A comment or a clear name would give the participant the explanation.
3. **Logic gates and shifts.** The team says CCPROG1 teaches logic gates (`&`, `^`, `~`). So participants can partly read the code. We assume the courses do not teach shifts (`<<`, `>>`) or hex numbers. Confirm this. The gap is deliberate. It forces participants to infer, and some of them to bluff.
4. **No recursion.** CCPROG2 teaches recursion near the end of the course. A student who is still taking CCPROG2 may not have reached it, so we left recursion out.
5. **No undefined behavior.** We compiled every solution with `-Wall -Wextra` and the undefined-behavior checker. The original Hello World relied on a shift that C does not define. Our version works the same on every machine, so the answer key is true on every machine.
6. **The art comment.** The art comment under each hard file gives no hints. It is decoration, like the donut example.

## What the answer key does

The NLI model compares each spoken claim with one key fact. NLI is a model that checks whether one sentence follows from another. A fact like "the loop starts at index 1" supports a claim about the loop.

The hard problem needs facts about the mechanism. For example:

- "The bitwise NOT of x, combined with 1 using AND, is 1 for an even x and 0 for an odd x."
- "Each of the two possible next values is multiplied by its own switch, so exactly one next value counts."

Follow these rules when you write a fact:

1. Write one plain sentence.
2. Use spoken words, not symbols. Participants say "and with one", so the transcript never contains `x&1`.
3. Make the fact self-contained, because the model reads one fact at a time.

The key keeps the Unsupported Level about understanding the code. It does not measure knowledge of the topic.

## What is not settled

| Issue | Why it matters |
|---|---|
| **Shifts and hex** | If nobody can decode them, every participant gets a high Unsupported Level on Hello World. Then the score varies only with Confidence. That is a valid result, but it answers a different question. Two Paths is the safer hard problem. |
| **No test with people** | We do not know how long reading takes. We do not know who can explain the easy problem. The 5 plus 5 minutes is a guess. The first session is the pilot. |
| **Vague spec** | The Two Paths spec does not state the rule. The key must say what the spec reveals. Otherwise two annotators tag the same claim differently. |
| **Answer keys** | The four keys are drafts. Someone who can read the code must check that every fact is true. |
| **Claim checker** | The small NLI model got 11 of 21 right on 21 invented claims. The large model (`DeBERTa-v3-large-mnli-fever-anli-ling-wanli`) got 18 or 19. We still need to test it on real claims. |
| **Participant wording** | The prof has not seen the consent and debrief wording about the withheld purpose. |

## Limits of the evidence

1. A high score means the speaker sounds confident and the key does not back the claims. It does not prove a bluff.
2. A participant who hedges scores low, even when guessing.
3. A participant may guess the right rule from the output. The key can still mark that claim "unsupported" if it lists only the mechanism. We intend this.
4. Four to five participants let us describe a pattern. They do not let us generalize.
