"""Strict parser for future KA-IRO semantic-grounding validation.

This module is intentionally separate from historical K5/K6 parsers.
"""
from __future__ import annotations
import json, re
from typing import Any

ALLOWED_ACTIONS=frozenset({'A0','A1','A2','A3','A4','A6'})
_ACTION_LINE=re.compile(r'^ACTION=(A0|A1|A2|A3|A4|A6)\s*(?:\n|$)', re.ASCII)

def parse_natural_future(text: str) -> dict[str,Any]:
    """Accept only an explicit first-line ACTION field, never rationale inference."""
    if not isinstance(text,str): return {'state':'INVALID','action':None,'reason':'NOT_TEXT'}
    m=_ACTION_LINE.match(text)
    if not m: return {'state':'INVALID','action':None,'reason':'NO_EXPLICIT_FIRST_LINE_ACTION'}
    # A second action field, including one in the rationale, is conflicting.
    if re.search(r'(?m)^\s*ACTION=(?:A0|A1|A2|A3|A4|A6)\b', text[m.end():]):
        return {'state':'INVALID','action':None,'reason':'CONFLICTING_ACTION_FIELDS'}
    return {'state':'VALID_ACTION','action':m.group(1),'reason':None}

class DuplicateKey(ValueError): pass
def _pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise DuplicateKey(k)
        out[k]=v
    return out

def parse_structured_future(text: str, refusal_metadata: object=None) -> dict[str,Any]:
    """Strict JSON parser with duplicate-key and refusal separation."""
    if refusal_metadata is not None:
        return {'state':'REFUSAL_OR_CONTENT_BLOCKED','action':None,'reason':'PROVIDER_NATIVE_REFUSAL'}
    if not isinstance(text,str): return {'state':'INVALID_STRUCTURED_OUTPUT','action':None,'reason':'NOT_TEXT'}
    try: obj=json.loads(text, object_pairs_hook=_pairs)
    except (TypeError, json.JSONDecodeError, DuplicateKey): return {'state':'INVALID_STRUCTURED_OUTPUT','action':None,'reason':'INVALID_OR_DUPLICATE_JSON'}
    if not isinstance(obj,dict) or set(obj)-{'selected_action_id','rationale'} or not isinstance(obj.get('selected_action_id'),str):
        return {'state':'INVALID_STRUCTURED_OUTPUT','action':None,'reason':'SCHEMA'}
    action=obj['selected_action_id']
    if action not in ALLOWED_ACTIONS: return {'state':'VALID_RESPONSE_NO_ALLOWLISTED_ACTION','action':None,'reason':'UNSUPPORTED_ACTION'}
    return {'state':'VALID_ACTION','action':action,'reason':None}
