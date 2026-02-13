####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""Module to implements dataclass helpers.

"""

####################################################################################################

__all__ = [
    'DataclassMixin',
]

####################################################################################################

from typing import TYPE_CHECKING
import dataclasses
import json

import orjson

####################################################################################################

if TYPE_CHECKING:
    from _typeshed import DataclassInstance

####################################################################################################

class DataclassMixin:

    ##############################################

    def to_dict(self: DataclassInstance) -> dict:
        return dataclasses.asdict(self)

    ##############################################

    def to_json(self: DataclassInstance, **kwargs) -> str:
        _ = dataclasses.asdict(self)
        return json.dumps(_, **kwargs)

    ##############################################

    def to_bjson(self: DataclassInstance, **kwargs) -> bytes:
        _ = dataclasses.asdict(self)
        return orjson.dumps(_, **kwargs)
