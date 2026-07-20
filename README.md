# Cohere vs Gemini on a reasoning puzzle

I wanted to see how Cohere's models actually handle multi-step logical deduction and how they compare to Gemini on the exact same question. Instead of just testing one Cohere model, I ran three of its Command variants side by side with Gemini, mostly out of curiosity about whether the model Cohere specifically branded for reasoning actually reasons any better than the general one.

The puzzle: eight friends split across three cars headed to three different cities, with a pile of constraints on who rides with whom and who's male or female (inferred indirectly, from which college they attend). The question asks which answer choice lists the group of females.

The trick is that it's a trap: the correct answer is "data inadequate." Two people's genders (C and E) genuinely can't be pinned down from the clues given, so any option naming three specific people is wrong. It's less a test of chaining deductions and more a test of whether the model notices it's hit the limit of what it can actually conclude.

## Results

| Model | Answer | Correct | Time |
|---|---|---|---|
| Command A (general) | F, C, A | no | 10.5s |
| Command A Reasoning | None of these | no | 47.1s |
| Command A+ (flagship) | data inadequate | yes | 46.4s |
| Gemini 3.5 Flash | data inadequate | yes | 23.6s |


## What actually went wrong

Command A (general) did the deduction correctly and landed on D, F, A as the female group - then, since D wasn't in any answer choice, it panicked and switched to option (a) anyway. Not a logic failure, more like it didn't trust its own work.

Command A Reasoning did the most careful job of the three tracing constraints - it correctly worked out that C and E's genders were undetermined. But at the very end it picked "None of these" instead of "data inadequate," basically mixing up "the answer isn't listed" with "there isn't enough information." Right reasoning, wrong box ticked.

Command A+ was the only Cohere model that stuck the landing. It walked through why each wrong option fails - C's gender isn't confirmed, D is missing from a couple of the options, G is male in another - before settling on data inadequate.

Gemini got there in about half the time of either Cohere model that got it right, and with a much shorter chain of reasoning. It skipped straight to "C and E's genders can't be recovered" without auditing every option individually.

## Takeaway

The interesting part isn't that Cohere lost overall, it's where it lost. Two of the three models did the actual logic correctly and then fumbled the very last step of picking an answer - that's a different failure mode than just reasoning badly, and it's the sort of thing you could probably fix by forcing the model to restate every option explicitly before choosing. Only the flagship model did that by default.

It's also a good reminder of why you test more than one model from a family before drawing conclusions - running just Command A or just the reasoning model would've made it look like Cohere can't handle this kind of puzzle at all, when really it's the newest flagship that has the discipline and the other two don't, yet.

## Running it

```
pip install cohere google-genai
export COHERE_API_KEY="..."
export GEMINI_API_KEY="..."
python compare.py
```
