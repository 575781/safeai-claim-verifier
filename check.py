import argparse
import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SUPPORTED = 0.6
PARTIAL = 0.3
NUMBER = re.compile(r"(?<!\d)\d+(?:[.,]\d+)*")
NEGATION = re.compile(r"\b(?:not|no|never)\b|n['’]t\b", re.I)
SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")
COMPOUND = re.compile(
    r"\s+(?:and|but)\s+(?=(?:is|are|was|were|has|have|had|"
    r"include[s]?|operates?|provides?|offers?|employs?|owns?|does|did|"
    r"supports?|serves?|doesn't)\b)", re.I
)
REFERENCE = "You can return items within 30 days for a full refund. Refunds are processed within 10 days."
ANSWER = "You can return items within 30 days for a full refund. Refunds include shipping costs."


def split_claims(answer):
    claims = []
    for sentence in SENTENCE.split(answer.strip()):
        parts = COMPOUND.split(sentence.strip())
        if not parts[0]:
            continue
        subject = re.match(
            r"^(.+?)\s+(?:is|are|was|were|has|have|had|includes?|operates?|"
            r"provides?|offers?|employs?|owns?|does|did|supports?|serves?)\b",
            parts[0], re.I
        )
        for i, part in enumerate(parts):
            if i and subject:
                part = subject.group(1) + " " + part
            if len(re.findall(r"\b\w+\b", part)) >= 3:
                claims.append(part.strip().rstrip(".!?") + ".")
    return claims


def numbers(text):
    return {value.replace(",", "") for value in NUMBER.findall(text)}


def check(reference, answer):
    sentences = [s.strip() for s in SENTENCE.split(reference.strip()) if s.strip()]
    results = []
    for claim in split_claims(answer):
        evidence, score = "", 0.0
        if sentences:
            try:
                vectors = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b").fit_transform(
                    sentences + [claim]
                )
                scores = cosine_similarity(vectors[-1], vectors[:-1])[0]
                index = int(scores.argmax())
                evidence, score = sentences[index], float(scores[index])
            except ValueError:  # No vocabulary in punctuation-only input.
                evidence = sentences[0]
        mismatch = (
            not numbers(claim).issubset(numbers(evidence))
            or bool(NEGATION.search(claim)) != bool(NEGATION.search(evidence))
        )
        if mismatch or score < PARTIAL:
            verdict = "not_supported"
        elif score >= SUPPORTED:
            verdict = "supported"
        else:
            verdict = "partly_supported"
        results.append(dict(claim=claim, verdict=verdict,
                            score=round(score, 4), evidence=evidence))
    return results


def main():
    parser = argparse.ArgumentParser(description="Check claims against reference text.")
    parser.add_argument("--reference", type=Path, help="Reference text file")
    parser.add_argument("--answer", type=Path, help="Answer text file")
    args = parser.parse_args()
    if bool(args.reference) != bool(args.answer):
        parser.error("Provide both --reference and --answer, or neither.")
    reference = args.reference.read_text(encoding="utf-8") if args.reference else REFERENCE
    answer = args.answer.read_text(encoding="utf-8") if args.answer else ANSWER
    print(json.dumps(check(reference, answer), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
