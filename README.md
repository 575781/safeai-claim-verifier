# Minimal claim checker

## How to run

Install dependencies once: `python -m pip install -r requirements.txt`

Run the demo: `python check.py`

Custom files: `python check.py --reference reference.txt --answer answer.txt`

Tests: `python -m pytest -q`

## How it works

1. Split the answer into simple claims using regex; discard fragments under three words.
2. Compute TF-IDF cosine similarity against each reference sentence.
3. Select the highest-scoring sentence as evidence.
4. Reject missing claim numbers (ignoring commas) or mismatched negation, including contractions, in either direction.
5. Otherwise classify scores >= 0.60 as supported, >= 0.30 as partly supported, and lower scores as not supported; return JSON.

## Example cases

Reference: You can return items within 30 days for a full refund. Refunds are processed within 10 days.

| Answer | Expected verdicts |
| --- | --- |
| You can return items within 30 days for a full refund. | supported |
| Refunds are processed within 60 days and include shipping costs. | not_supported, not_supported |
| You can return items within 30 days for a full refund. Refunds include shipping costs. | supported, not_supported |

The wrong-number claim is rejected even when its similarity exceeds 0.60. Regression tests also cover contractions, comma-separated numbers, hyphenated numbers and short fragments.

## Where it gets it wrong

Lexical similarity is not entailment. Paraphrases may score too low, and similar but unrelated facts may score too high. Regex splitting handles only simple compounds. Numbers are compared as normalized strings, not by units or relationships. Negation detection checks presence, not scope. Evidence is limited to one sentence. The thresholds are heuristic, not calibrated.

Example: "You can get your money back within a month." is marked `not_supported` (score 0.2660), even though it broadly paraphrases the 30-day refund policy. The checker matches words, not meaning. A calendar month is not always exactly 30 days.

## What I'd change

I'd replace the word-overlap scoring with a small local NLI model (such as DeBERTa) to better handle paraphrases and contradictions, while keeping the number and negation checks as a safety net.
