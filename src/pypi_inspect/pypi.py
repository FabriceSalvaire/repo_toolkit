####################################################################################################
#
# pypi_inspect —
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""This module implements PyPI.

- [PyPI Docs](https://docs.pypi.org)
- [Core metadata specifications - Python Packaging User Guide](https://packaging.python.org/en/latest/specifications/core-metadata)
- [Writing your pyproject.toml - Python Packaging User Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml)
- [PEP 639 – Improving License Clarity with Better Package Metadata | peps.python.org](https://peps.python.org/pep-0639)
"""

####################################################################################################

__all__ = ['PyPI', 'ProjectError']

####################################################################################################

from dataclasses import dataclass
from pathlib import Path
from pprint import pprint
from typing import Iterator, Generator
import dataclasses
import json

import orjson
import requests

from .dataclass_helper import DataclassMixin

####################################################################################################

type PathStr = Path | str

####################################################################################################

def join_char(star: str, stop: str, with_upper: bool = False) -> str:
    _ = ''.join(chr(_) for _ in range(ord(star) ,ord(stop) +1))
    if with_upper:
        return _ + _.upper()
    return _

####################################################################################################

class ProjectError(NameError):
    pass

####################################################################################################

@dataclass
class ProjectMetadata(DataclassMixin):
    # authors is [{name:, email:}]
    author: str
    author_email: str
    bugtrack_url: str
    classifiers: str
    description: str
    description_content_type: str
    docs_url: str
    download_url: str
    downloads: str
    dynamic: str
    home_page: str
    keywords: tuple['str']
    license: str   # can be a license text
    license_expression: str   # SPDX
    license_files: str
    # maintainers is [{name:, email:}]
    maintainer: str
    maintainer_email: str
    name: str
    package_url: str
    platform: str
    project_url: str
    project_urls: dict[str, str]
    provides_extra: str
    release_url: str
    requires_dist: str
    requires_python: str
    summary: str
    version: str
    yanked: bool
    yanked_reason: str

    URL_ATTRIBUTES = ['home_page']   # completed after class definition

    ATTRIBUTES_MAP = {
        b"author": 1,
        b"author_email": 2,
        b"bugtrack_url": 3,
        b"classifiers": 4,
        b"description": 5,
        b"description_content_type": 6,
        b"docs_url": 7,
        b"download_url": 8,
        b"downloads": 9,
        b"dynamic": 10,
        b"home_page": 11,
        b"keywords": 12,
        b"license": 13,
        b"license_expression": 14,
        b"license_files": 15,
        b"maintainer": 16,
        b"maintainer_email": 17,
        b"name": 18,
        b"package_url": 19,
        b"platform": 20,
        b"project_url": 21,
        b"project_urls": 22,
        b"provides_extra": 23,
        b"release_url": 24,
        b"requires_dist": 25,
        b"requires_python": 26,
        b"summary": 27,
        b"version": 28,
        b"yanked": 29,
        b"yanked_reason": 30,
    }

    ##############################################

    # def __post_init__(self):
    #     self.keywords = [_.strip() for _ in self.keywords.split(',') if _]

    ##############################################

    @property
    def urls(self) -> dict[str, str]:
        urls = {url: title.lower() for title, url in self.project_urls.items()}
        for attribute in self.URL_ATTRIBUTES:
            url = getattr(self, attribute)
            if url and url not in urls:
                urls[url] = attribute.replace('_url', '')
        return {title: url for url, title in urls.items()}

    ##############################################

    @property
    def has_github(self) -> bool:
        def match_github(url: str) -> bool:
            return url.startswith('https://github.com/')
        if match_github(self.project_url):
            return True
        for name, url in self.project_urls.items():
            if match_github(url):
                return True
        return False

    ##############################################

    @property
    def __to_ojson__(self) -> bytes:
        # replace keys by id
        # replace classifiers by id
        # remove url protocol http[s]://
        # licence field !
        pass

# Complete
ProjectMetadata.URL_ATTRIBUTES += [_.name for _ in dataclasses.fields(ProjectMetadata) if _.name.endswith('_url')]

####################################################################################################

class Project:

    # releases version -> list[dict]
    # vulnerabilities ???

    URLS_FIELDS = (
        'comment_text',
        'digests',
        'downloads',
        'filename',
        'has_sig',
        'md5_digest',
        'packagetype',
        'python_version',
        'requires_python',
        'size',
        'upload_time',
        'upload_time_iso_8601',
        'url',
        'yanked',
        'yanked_reason',
    )

    RELEASE_FIELDS = (
        'comment_text',
        'digests',
        #  'blake2b_256',
        #  'md5',
        #  'sha256',
        'downloads',
        'filename',
        'has_sig',
        'md5_digest',
        'packagetype',
        'python_version',
        'requires_python',
        'size',
        'upload_time',
        'upload_time_iso_8601',
        'url',
        'yanked',
        'yanked_reason'
    )

    ##############################################

    def __init__(self, data: dict) -> None:
        self._data = data
        info = data['info']
        # Fixme: dataclasses...
        keywords = info['keywords']
        if keywords:
            keywords = tuple(_.strip() for _ in keywords.split(',') if _)
        else:
            keywords = []
        info['keywords'] = keywords
        self.info = ProjectMetadata(**info)

####################################################################################################

class PyPI:

    """
    [PyPI Index API](https://docs.pypi.org/api/index-api)
    [PEP 691 – JSON-based Simple API for Python Package Indexes](https://peps.python.org/pep-0691)
    """

    PYPI_URL = 'https://pypi.org'
    SIMPLE_URL = f'{PYPI_URL}/simple'

    ALPHANUM_CHARS = join_char('0', '9') + join_char('a', 'z', with_upper=True)

    ##############################################

    def __init__(self) -> None:
        self._projects = set()

    ##############################################

    @classmethod
    def pull_projects_html(cls) -> Generator[str]:
        req = requests.get(cls.SIMPLE_URL)
        req.raise_for_status()
        start = len('<a href="/simple/')
        stop = len('</a>')
        for _ in req.text.splitlines():
            if _.startswith('<a'):
                project_url, name = _[start:-stop].split('/">')
                # if project_url != name:
                #     print(project_url, name)
                yield name


    @classmethod
    def pull_projects(cls) -> Generator[str]:
        req = requests.get(
            cls.SIMPLE_URL,
            headers={'Accept': 'application/vnd.pypi.simple.v1+json'},
        )
        data = req.json()
        for _ in data['projects']:
            yield _['name']

    ##############################################

    def pull_project(self, name: str) -> Project:
        # Fixme: requests.exceptions.ConnectionError:
        #   HTTPSConnectionPool(host='pypi.org', port=443):
        #   Max retries exceeded with url: /simple
        #   (Caused by NameResolutionError("HTTPSConnection(host='pypi.org', port=443):
        #   Failed to resolve 'pypi.org' ([Errno -3] Temporaryfailure in name resolution)"))

        # req = requests.get(
        #     f'{self.SIMPLE_URL}/{name}',
        #     headers={'Accept': 'application/vnd.pypi.simple.v1+json'},
        # )
        req = requests.get(
            f'{self.PYPI_URL}/pypi/{name}/json',
        )
        data = req.json()
        message = data.get('message')
        if message is not None:
            raise ProjectError(message)
        _ = Project(data)
        return _

    ##############################################

    def pull(self) -> None:
        self._projects = sorted(set(self.pull_projects()))

    ##############################################

    def __len__(self) -> int:
        return len(self._projects)

    def __iter__(self) -> Iterator[str]:
        return iter(self._projects)

    ##############################################

    def save(self, path: PathStr, overwrite: bool = True) -> None:
        path = Path(path)
        data = {
            # resort
            'projects': sorted(self._projects),
        }
        if not overwrite and path.exists():
            # raise ValueError()
            print(f"Error: file exists {path}")
            return
        _ = orjson.dumps(data)
        print(f"Write {path}")
        # path.write_text(_)
        path.write_bytes(_)

    ##############################################

    def load(self, path: PathStr) -> None:
        path = Path(path)
        print(f"Load {path}")
        # _ = path.read_text()
        _ = path.read_bytes()
        data = orjson.loads(_)
        self._projects = data['projects']

    ##############################################

    def inspect(self) -> None:
        # Idea: count distribution of '_-.'

        start_by_alpha = 0
        start_by_capital = 0
        start_by_lower_case = 0
        start_by_number = 0
        start_by_not_alphanum = 0
        with_special_char = 0
        special_chars = set()
        special_chars_max = 0

        for name in self:
            c = name[0]
            if c.isalpha():
                start_by_alpha += 1
                if c.isupper():
                    start_by_capital += 1
                else:
                    start_by_lower_case += 1
            elif c.isnumeric():
                start_by_number += 1
            else:
                start_by_not_alphanum += 1
            special_chars_count = 0
            for c in name:
                if c not in self.ALPHANUM_CHARS:
                    special_chars.add(c)
                    special_chars_count += 1
            if special_chars_count:
                with_special_char += 1
            special_chars_max = max(special_chars_max, special_chars_count)

        print(f"Starting by alpha: {start_by_alpha:_}")
        print(f"Starting by a capital: {start_by_capital:_}")
        print(f"Starting by a lowercase: {start_by_lower_case:_}")
        print(f"Starting by a number: {start_by_number:_}")
        print(f"Starting by not alphanumeric: {start_by_not_alphanum:_}")
        print(f"With special chars: {with_special_char:_}")
        print(f"  max count: {special_chars_max:_}")
        print(f"  special chars: {special_chars}")
