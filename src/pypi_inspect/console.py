####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""This module implements console helper.
"""

####################################################################################################

__all__ = ['format_number']

####################################################################################################

def format_number(number: int) -> str:
    # U+202F = NARROW NO-BREAK SPACE
    # https://docs.python.org/3/library/string.html#format-specification-mini-language
    # For a locale aware separator, use the 'n' presentation type instead.
    #   but is ''
    return f'{number:_}'.replace('_', ' ')
