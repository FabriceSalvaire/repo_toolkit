####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""Module to store Github Graphql queries.

"""

####################################################################################################

__all__ = [
    'REPOSITORY_URL',
    'REPOSITORY_URL_EXAMPLE',
    'REPOSITORY_INFO',
    'REPOSITORY_INFO_EXAMPLE',
]

####################################################################################################

from .graphql_helper import clean_query

####################################################################################################

REPOSITORY_URL = clean_query("""
query ($owner: String!, $repo: String!) {
  repository(owner: $owner, name: $repo) {
    name
    owner {
      login
    }
    nameWithOwner
    url
  }
}
""")


REPOSITORY_INFO = clean_query("""
query ($owner: String!, $repo: String!) {
  repository(owner: $owner, name: $repo) {
    name
    owner {
      login
    }
    nameWithOwner
    url
    isInOrganization
    description
    licenseInfo {
      name
      key
    }
    homepageUrl
    isArchived
    archivedAt
    isMirror
    mirrorUrl

    createdAt
    updatedAt
    latestRelease {
      name
      createdAt
    }
    # releases

    forkCount
    stargazerCount

    hasDiscussionsEnabled
    hasIssuesEnabled
    hasWikiEnabled

    # require permission
    # collaborators {
    #   totalCount
    # }
    mentionableUsers {
      totalCount
    }
    watchers {
      totalCount
    }

    # Branches
    defaultBranchRef {
      target {
        ... on Commit {
          history {
            totalCount
          }
        }
      }
    }

    # Issues
    all_issues: issues {
      totalCount
    }
    closed_issues: issues(states: CLOSED) {
      totalCount
    }
    open_issues:issues(states: OPEN) {
      totalCount
    }

    # PR
    all_pr: pullRequests {
      totalCount
    }
    open_pr: pullRequests(states: OPEN) {
      totalCount
    }
    closed_merged_pr: pullRequests(states: [CLOSED, MERGED]) {
      totalCount
    }
    merged_pr: pullRequests(states: MERGED) {
      totalCount
    }
    closed_pr: pullRequests(states: CLOSED) {
      totalCount
    }
  }
}
""")

REPOSITORY_URL_EXAMPLE = {
    'nameWithOwner': 'PyGithub/PyGithub',
    'owner': {'login': 'PyGithub'},
    'name': 'PyGithub',
    'url': 'https://github.com/PyGithub/PyGithub',
}

REPOSITORY_INFO_EXAMPLE = {
    'nameWithOwner': 'PyGithub/PyGithub',
    'owner': {'login': 'PyGithub'},
    'name': 'PyGithub',
    'url': 'https://github.com/PyGithub/PyGithub',
    'isInOrganization': True,
    'description': 'Typed interactions with the GitHub API v3',
    'licenseInfo': {'name': 'GNU Lesser General Public License v3.0', 'key': 'lgpl-3.0'},
    'homepageUrl': 'https://foo.readthedocs.io/',
    'isArchived': False,
    'archivedAt': None,
    'isMirror': False,
    'mirrorUrl': None,
    'createdAt': '2012-02-25T12:53:47Z',
    'updatedAt': '2026-02-11T00:59:08Z',
    'latestRelease': {'name': 'v2.8.1', 'createdAt': '2025-09-02T17:35:53Z'},
    'forkCount': 1869,
    'stargazerCount': 7663,
    'hasDiscussionsEnabled': True,
    'hasIssuesEnabled': True,
    'hasWikiEnabled': False,
    'mentionableUsers': 390,
    'watchers': 110,
    'defaultBranchRef': {'target': {'history': {'totalCount': 2498}}},
    'all_issues': 1695,
    'closed_issues': 1422,
    'open_issues': 273,
    'all_pr': 1621,
    'open_pr': 104,
    'closed_merged_pr': 1517,
    'merged_pr': 1062,
    'closed_pr': 455
}
