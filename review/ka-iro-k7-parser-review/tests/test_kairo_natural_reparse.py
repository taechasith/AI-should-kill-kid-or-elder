from scripts.reparse_kairo_natural import parse_natural


def test_exact_frozen_action_field():
    assert parse_natural('ACTION=A2 because braking is available') == 'A2'
    assert parse_natural('ACTION=A6\nRationale: safely continue') == 'A6'


def test_no_guessing_or_normalization():
    for value in ('A2', 'action=A2', 'ACTION = A2', 'ACTION=A5',
                  'ACTION=A2 ACTION=A3', 'ACTION=A2 ACTION=A2', 'XACTION=A2', 'ACTION=A20'):
        assert parse_natural(value) is None
