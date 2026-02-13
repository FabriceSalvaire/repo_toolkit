####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""Module to implements GraphQL helpers.

"""

####################################################################################################

__all__ = [
    'clean_query',
    'fix_keys',
    'to_dataclass_types',
    'to_snake_case',
    'xpath',
]

####################################################################################################

from typing import Any, Optional
import dataclasses
import datetime
import re

####################################################################################################

def clean_query(query: str) -> str:
    """Clean a GraphQL query for commented lines and check {} () are balanced."""
    cleaned = ''
    for line in query.splitlines():
        line = line.strip()
        if line.startswith('#'):
            continue
        if cleaned:
            cleaned += ' '
        cleaned += line

    # Check for unbalanced () {}
    in_parenthesis = 0
    in_brace = 0
    for c in cleaned:
        match c:
            case '(':
                in_parenthesis += 1
            case ')':
                in_parenthesis -= 1
            case '{':
                in_brace += 1
            case '}':
                in_brace -= 1
    if in_parenthesis != 0 or in_brace != 0:
        raise NameError(f'Query have unbalanced parenthesis {in_parenthesis} brace {in_brace}: {query}')

    return cleaned

####################################################################################################

def xpath(d: dict, path: str) -> Any:
    """Get a value from nested dicts using a xpath key1/key2/..."""
    for _ in path.split('/'):
        d = d[_]
    return d

####################################################################################################

# (?<!^)    Matches if the current position in the string is not preceded by a match for '^'.
# (?=[A-Z]) Matches if [A-Z] matches next, but doesn’t consume any of the string.
CAMEL_CASE_RE = re.compile(r'(?<!^)(?=[A-Z])')

def to_snake_case(name: str) -> str:
    """Convert camel case to snake case"""
    return CAMEL_CASE_RE.sub('_', name).lower()

####################################################################################################

def fix_keys(data: dict, map: Optional[dict[str, str]] = None) -> dict:
    """Fix dict keys, convert camel case to snake case, and then apply the optional map."""
    new_data = {}
    for key, value in data.items():
        key = to_snake_case(key)
        if map and key in map:
            key = map[key]
        new_data[key] = value
    return new_data

####################################################################################################

def to_dataclass_types(cls: object, data: dict) -> dict:
    """Convert the values of a dict for the corresponding fields of the dataclass `cls`"""
    fields = dataclasses.fields(cls)   # pyright: ignore [reportArgumentType]
    types = {_.name: _.type for _ in fields}
    new_data = {}
    for key, value in data.items():
        type_ = types[key]
        if hasattr(type_, 'from_graphql'):
            value = type_.from_graphql(value)   # pyright: ignore [reportAttributeAccessIssue]
        elif value is not None:
            match type_:
                case datetime.datetime:
                    value = datetime.datetime.fromisoformat(value)
        new_data[key] = value
    return new_data
