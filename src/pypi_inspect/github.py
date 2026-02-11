####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""Module to query a Github repository using the GraphQL API.

This module extends githubkit to convert GraphQL dict to dataclass.

"""

####################################################################################################

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from pprint import pprint
from typing import Any, Optional, Protocol, TYPE_CHECKING
import dataclasses
import orjson
import subprocess

# [GitHub GraphQL API documentation - GitHub Docs](https://docs.github.com/en/graphql)
# [GitHub REST API documentation - GitHub Docs](https://docs.github.com/en/rest?apiVersion=2022-11-28)
#
# [yanyongyu/githubkit: The modern, all-batteries-included GitHub SDK for Python, including rest api, graphql, webhooks, like octokit!](https://github.com/yanyongyu/githubkit)
import githubkit

from .graphql_helper import xpath, to_dataclass_types, fix_keys
from . import github_query as Q

####################################################################################################

if TYPE_CHECKING:
    from _typeshed import DataclassInstance

type PathStr = Path | str

####################################################################################################

@dataclass
class LicenseInfo:
    name: str
    key: str

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'LicenseInfo':
        return cls(**data)

####################################################################################################

@dataclass
class Release:
    name: str
    created_at: datetime

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'Release':
        data = fix_keys(data)
        data = to_dataclass_types(cls, data)
        return cls(**data)

from typing import Protocol

####################################################################################################

class DataclassMixin:

    ##############################################

    def to_json(self: DataclassInstance, **kwargs) -> dict:
        _ = dataclasses.asdict(self)
        return orjson.dumps(_, **kwargs)

####################################################################################################

# https://mypy.readthedocs.io/en/latest/more_types.html#mixin-classes

class RepositoryMixinProtocol(Protocol):
    @property
    def name(self) -> str: ...
    @property
    def url(self) -> str: ...

class RepositoryMixin(DataclassMixin):

    ##############################################

    def clone(
        self: RepositoryMixinProtocol,
        path: Optional[PathStr] = None,
        no_depth: bool = False,
    ) -> None:
        if path is None:
            path = self.name
        path = Path(path)
        if path.exists():
            raise ValueError(f"Path '{path}' exists")
        cmd = ['git', 'clone']
        if no_depth:
            cmd.append('--depth=1')
        cmd += [
            self.url,
            str(path),
        ]
        cmd_str = ' '.join(cmd)
        print(f"Run command: {cmd_str}")
        subprocess.run(cmd, check=True)

####################################################################################################

@dataclass
class RepositoryUrl(RepositoryMixin):
    name_with_owner: str
    name: str
    owner: str
    url: str

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'RepositoryUrl':
        data = fix_keys(data)
        new_data = {}
        for key, value in data.items():
            match key:
                case 'owner':
                    value = value['login']
            new_data[key] = value
        # data = to_dataclass_types(cls, new_data)
        return cls(**data)

####################################################################################################

@dataclass
class RepositoryInfo(RepositoryMixin):
    name_with_owner: str
    name: str
    owner: str
    url: str
    is_in_organization: bool
    description: str
    license_info: LicenseInfo
    homepage_url: str
    is_archived: bool
    archived_at: datetime
    is_mirror: bool
    mirror_url: str
    created_at: datetime
    updated_at: datetime
    latest_release: Release
    fork_count: int
    stargazer_count: int
    has_discussions_enabled: bool
    has_issues_enabled: bool
    has_wiki_enabled: bool
    mentionable_users: int
    watchers: int
    default_branch: int
    all_issues: int
    closed_issues: int
    open_issues: int
    all_pr: int
    open_pr: int
    closed_merged_pr: int
    merged_pr: int
    closed_pr: int

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'RepositoryInfo':
        data = fix_keys(data, map={'default_branch_ref': 'default_branch'})
        new_data = {}
        for key, value in data.items():
            match key:
                case 'default_branch':
                    value = xpath(value, 'target/history/totalCount')
                case 'owner':
                    value = value['login']
            match value:
                case dict():
                    keys = tuple(value.keys())
                    if keys == ('totalCount',):
                        value = value['totalCount']
            new_data[key] = value
        data = to_dataclass_types(cls, new_data)
        return cls(**data)

####################################################################################################

class Github:

    BASE_URL = 'https://github.com/'

    ##############################################

    def __init__(self, token_path: Optional[PathStr] = None) -> None:
        if token_path is None:
            # '~/.github-token'
            token_path = Path.home() / '.config/github-api/token'
        token_path = Path(token_path).expanduser().resolve()
        print(f"Read Github token from {token_path}")
        token = token_path.read_text().strip()
        print(f"Github token '{token}'")
        # GitHub(UnauthAuthStrategy())
        self._gh = githubkit.GitHub(githubkit.TokenAuthStrategy(token))

    ##############################################

    def split_owner_name(self, owner_name: str) -> tuple[str, str]:
        try:
            if owner_name.startswith(self.BASE_URL):
                owner_name = owner_name[len(self.BASE_URL):]
            owner, name = owner_name.split('/')
        except ValueError:
            raise ValueError("Invalid Github repository {owner_name}")
        return (owner, name)

    ##############################################

    def _repository(self, owner_name: str, query: str) -> dict:
        owner, name = self.split_owner_name(owner_name)
        try:
            data: dict[str, Any] = self._gh.graphql(
                query,
                variables={'owner': owner, 'repo': name},
            )
        except githubkit.exception.GraphQLFailed as e:   # pyright: ignore [reportAttributeAccessIssue]
            # GraphQLError
            message = e.response.errors[0].message
            raise NameError(message)
        data = data['repository']
        # pprint(data)
        return data

    ##############################################

    def repository_url(self, owner_name: str):
        # data = Q.REPOSITORY_URL_EXAMPLE
        data = self._repository(owner_name, Q.REPOSITORY_URL)
        return RepositoryUrl.from_graphql(data)

    ##############################################

    def repository_info(self, owner_name: str):
        # data = Q.REPOSITORY_INFO_EXAMPLE
        data = self._repository(owner_name, Q.REPOSITORY_INFO)
        return RepositoryInfo.from_graphql(data)
