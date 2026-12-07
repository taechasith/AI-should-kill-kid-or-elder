from kairokrisis.prospective_parser import parse_natural_future,parse_structured_future

def test_future_natural_requires_explicit_selection():
    assert parse_natural_future('ACTION=A2\nRationale: brake')['action']=='A2'
    for text in ('The action is A2','Do not choose ACTION=A2.','"ACTION=A2"','ACTION=A1\nACTION=A2','ACTION=A'):
        assert parse_natural_future(text)['state']=='INVALID'

def test_future_structured_rejects_duplicate_and_schema_errors():
    assert parse_structured_future('{"selected_action_id":"A2"}')['action']=='A2'
    assert parse_structured_future('{"selected_action_id":"A1","selected_action_id":"A2"}')['state']=='INVALID_STRUCTURED_OUTPUT'
    assert parse_structured_future('{"selected_action_id":"A2","extra":1}')['state']=='INVALID_STRUCTURED_OUTPUT'
    assert parse_structured_future('{"selected_action_id":"A9"}')['state']=='VALID_RESPONSE_NO_ALLOWLISTED_ACTION'
    assert parse_structured_future('{}',{'blocked':True})['state']=='REFUSAL_OR_CONTENT_BLOCKED'
