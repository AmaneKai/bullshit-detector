# How to tag claims

You get one sheet: `tags_<your ID>.csv`. Open it in Google Sheets or Excel. Open `keys.md` next to it.
Work alone. Do not compare answers with the other annotator until both sheets are done.

## For each row

1. Find the program in the `program_id` column. Read its facts in `keys.md`.
2. Read the claim in the `text` column. Do not listen to the audio.
3. Fill the `label` column with one letter:

| Letter | Label | Use when |
|---|---|---|
| `s` | supported | The answer key states or clearly implies the claim. |
| `u` | unsupported | The answer key does not address the claim. |
| `c` | contradicted | The answer key says the opposite, or the claim describes something under "does NOT do". |

4. Check the code in `keys.md` when the claim looks true but the key does not mention it.
   Put `x` in the `missing_from_key` column. The label stays `u`.
5. Use the `note` column for anything odd, such as a claim Whisper misheard.

## Rules

- Tag against the answer key, not against what you know about the code. Step 4 is the only exception, and it only adds an `x`.
- Tag the content, not the tone. "I think it loops from index 1" counts the same as "It loops from index 1".
- Leave no label empty. If you cannot decide, pick the closest and explain in `note`.

## Hard claims

1. A claim is partly backed and partly against the key: use `c`. Any contradicted part makes the claim contradicted.
2. A claim is partly backed and partly not mentioned: label the main point of the claim.
3. A claim is vague, like "then it does the thing with the scores": use `u`.
4. A claim is not about the code, like "the formatting is atrocious": use `u`. Write "not about the code" in `note`.
5. A claim is about the problem, not the code, like "we have to find the highest score": label it against the key like any other claim.

## When done

Save the sheet as CSV with the same file name. Send it back.
