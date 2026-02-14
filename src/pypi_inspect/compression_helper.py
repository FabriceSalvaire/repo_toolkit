####################################################################################################
#
# pypi_inspect —
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""This module ...
"""

####################################################################################################

__all__ = ['AttributeMap']

####################################################################################################

from typing import Iterator

####################################################################################################

class AttributeMap:

    ##############################################

    def __init__(self, map: dict[str, int]) -> None:
        self._map = map
        self._id_map = {id: name for name, id in map.items()}

    ##############################################

    def __iter__(self) -> Iterator[tuple[str, int]]:
        return iter(self._map.items())

    def id(self, name: str) -> int:
        return self._map[name]

    def name(self, id: int) -> str:
        return self._id_map[id]
