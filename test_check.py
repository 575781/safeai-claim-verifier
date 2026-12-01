from check import check, split_claims, REFERENCE, SUPPORTED


def test_supported():
    assert check(REFERENCE, 'You can return items within 30 days for a full refund.')[0]['verdict'] == 'supported'
    assert check(REFERENCE, 'You can return items within a 30-day period for a full refund.')[0]['verdict'] == 'supported'
    assert split_claims('Fast. Free.') == []
    assert split_claims('Delivery is fast and free.') == ['Delivery is fast and free.']


def test_unsupported():
    results = check(REFERENCE, 'Refunds are processed within 60 days and include shipping costs.')
    assert [r['verdict'] for r in results] == ['not_supported', 'not_supported']
    assert results[0]['score'] >= SUPPORTED
    for reference, claim in [('Items are eligible for a refund.', 'Items are not eligible for a refund.'), ('Items are not eligible for a refund.', 'Items are eligible for a refund.')]:
        assert check(reference, claim)[0]['verdict'] == 'not_supported'


def test_mixed():
    results = check(REFERENCE, 'You can return items within 30 days for a full refund. Refunds include shipping costs.')
    assert [r['verdict'] for r in results] == ['supported', 'not_supported']
    assert check(REFERENCE, 'You have a 30-day return period.')[0]['verdict'] == 'partly_supported'


def test_contractions():
    reference = "Refunds include shipping costs."
    answer = "Refunds don't include shipping costs."
    assert check(reference, answer)[0]["verdict"] == "not_supported"
    assert check(answer, reference)[0]["verdict"] == "not_supported"
    for word in ("don't", "doesn't", "can't", "won't", "don’t"):
        assert check(reference, f"Refunds {word} include shipping costs.")[0]["verdict"] == "not_supported"


def test_number_normalization():
    reference = "The maximum refund amount is 1,000 rupees per customer."
    answer = "The maximum refund amount is 1000 rupees per customer."
    assert check(reference, answer)[0]["verdict"] == "supported"
    assert check(answer, reference)[0]["verdict"] == "supported"
    result = check(reference, "The maximum refund amount is 2000 rupees per customer.")[0]
    assert result["score"] >= SUPPORTED
    assert result["verdict"] == "not_supported"
