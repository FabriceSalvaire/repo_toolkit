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
from typing import Any, Optional
import subprocess

# [GitHub GraphQL API documentation - GitHub Docs](https://docs.github.com/en/graphql)
# [GitHub REST API documentation - GitHub Docs](https://docs.github.com/en/rest?apiVersion=2022-11-28)
#
# [yanyongyu/githubkit: The modern, all-batteries-included GitHub SDK for Python, including rest api, graphql, webhooks, like octokit!](https://github.com/yanyongyu/githubkit)
import githubkit

from .graphql_helper import xpath, to_dataclass_types, fix_keys
from . import github_query as Q

####################################################################################################

type PathStr = Path | str

####################################################################################################

@dataclass
class LicenseInfo:
    name: str
    key: str

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'Repository':
        return cls(**data)

####################################################################################################

@dataclass
class Release:
    name: str
    created_at: datetime

    ##############################################

    @classmethod
    def from_graphql(cls, data : dict) -> 'Repository':
        data = fix_keys(data)
        data = to_dataclass_types(cls, data)
        return cls(**data)

####################################################################################################

@dataclass
class Repository:
    name: str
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
    def from_graphql(cls, data : dict) -> 'Repository':
        data = fix_keys(data, map={'default_branch_ref': 'default_branch'})
        new_data = {}
        for key, value in data.items():
            match key:
                case 'default_branch':
                    value = xpath(value, 'target/history/totalCount')
            match value:
                case dict():
                    keys = tuple(value.keys())
                    if keys == ('totalCount',):
                        value = value['totalCount']
            new_data[key] = value
        data = to_dataclass_types(cls, new_data)
        return cls(**data)

    ##############################################

    def clone(self, path: PathStr, no_depth: bool = False) -> None:
        path = Path(path)
        if path.exists():
            raise ValueError("Path exists {path}")
        cmd = ['git', 'clone']
        if no_depth:
            cmd.append('--depth=1')
        subprocess.run(cmd, check=True)

####################################################################################################

class Github:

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

    def repository(self, name_with_owner: str):
        owner, name = name_with_owner.split('/')
        # data: dict[str, Any] = self._gh.graphql(
        #     Q.REPOSITORY,
        #     variables={'owner': owner, 'repo': name},
        # )
        # data = data['repository']
        data = Q.REPOSITORY_EXAMPLE
        return Repository.from_graphql(data)
