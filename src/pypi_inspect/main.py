#!/usr/bin/env python
# PYTHON_ARGCOMPLETE_OK

####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""This modules implements main entry point.

To setup Shell completion read [kislyuk/argcomplete](https://github.com/kislyuk/argcomplete).
"""

####################################################################################################

__all__ = ['main']

####################################################################################################

from pathlib import Path
from typing import TYPE_CHECKING
import datetime
import argparse
import os

import argcomplete

from rich.console import Console
from rich.markdown import Markdown
from rich.style import Style
from rich.text import Text
from rich.theme import Theme

from .console import format_number
from .timer import TimerCM

if TYPE_CHECKING:
    from .cache import SqlitePyPICache

####################################################################################################

LINESEP = os.linesep

####################################################################################################

class Main:

    ##############################################

    def __init__(self) -> None:
        self.parse_args()
        self.init_console()
        self.init_cache()
        self.process_args()

    ##############################################

    def parse_args(self) -> None:
        parser = argparse.ArgumentParser(
            prog='repo-toolkit',
            description='A Repository Toolkit for Github and PyPI',
            epilog=''
        )

        subparsers = parser.add_subparsers(
            dest='command',
            help='choose one of these subcommands',
        )
        for _ in (
            MainGh,
            MainPy,
        ):
            _.subparser(subparsers)

        argcomplete.autocomplete(parser)
        self._parser = parser
        self.args = parser.parse_args()

    ##############################################

    def init_console(self) -> None:
        # https://rich.readthedocs.io/en/stable/appendix/colors.html#appendix-colors
        custom_theme = Theme({
            'info': 'bright_blue',
            'file': 'spring_green3',
            'warning': 'salmon1 bold',
            'error': 'deep_pink2',
            'data': 'chartreuse1',
        })
        self.console = Console(theme=custom_theme)

    ##############################################

    def init_cache(self) -> None:
        from .cache import SqlitePyPICache
        _ = self.args.cache_path
        self.console.print(f"[info]Use cache [data]{_}")
        self._cache = SqlitePyPICache(_)

    ##############################################

    def process_args(self) -> None:
        match self.args.command:
            case 'gh':
                MainGh(self)
            case 'py':
                MainPy(self)
            case None:
                self._parser.print_usage()

####################################################################################################

class SubMain:

    ##############################################

    def __init__(self, main: Main) -> None:
        self._main = main

    ##############################################

    @property
    def args(self) -> argparse.Namespace:
        return self._main.args

    @property
    def console(self) -> Console:
        return self._main.console

    @property
    def cache(self) -> SqlitePyPICache:
        return self._main._cache

####################################################################################################

class MainPy(SubMain):

    ##############################################

    @classmethod
    def subparser(cls, subparsers: argparse._SubParsersAction) -> argparse.ArgumentParser:
        parser_py = subparsers.add_parser('py', help='PyPI')
        parser_py.add_argument(
            '--projects',
            action='store_true',
            help='pull project names'
        )
        parser_py.add_argument(
            '--cache',
            metavar='path',
            dest='cache_path',
            type=Path,
            default='pypi-cache.db',
            help='offline PyPI cache path'
        )
        parser_py.add_argument(
            '--refresh',
            action='store_true',
            help='refresh PyPI cache'
        )
        parser_py.add_argument(
            '--project',
            metavar='name',
            required=False,
            help='print project information'
        )
        parser_py.add_argument(
            '--search',
            metavar='name',
            required=False,
            help='search project by name information'
        )
        parser_py.add_argument(
            '--inspect',
            action='store_true',
            help='inspect projects'
        )
        return parser_py

    ##############################################

    def __init__(self, main: Main) -> None:
        super().__init__(main)

        from . import pypi
        self._pypi_module = pypi
        self._pypi = pypi.PyPI(self.cache)

        args = self.args
        if args.projects or args.search:
            self.load_projects()
            if args.search:
                self.search()
            if args.inspect:
                self._pypi.inspect()
        elif args.project:
            self.project(show_documentation=True, show_raw=True)

    ##############################################

    def load_projects(self) -> None:
        args = self.args
        if not (args.refresh or self.cache.is_created):
            self._pypi.load()
        else:
            with TimerCM() as timer:   # ~ 2 - 3 s
                with self.console.status("[info]Pulling PyPI..."):
                    self._pypi.pull()
            self.console.print(f"[info]Pulled PyPI in {timer.delta_s:.1f} s")
            with TimerCM() as timer:
                self._pypi.save()
                self.console.print(f"[info]Saved PyPI project names in {timer.delta_s:.1f} s")

        number = format_number(len(self._pypi))
        date = self._pypi.projects_date
        self.console.print(f"[info]PyPI has [data]{number}[/] projects on [data]{date}")

    ##############################################

    def project(self, show_documentation: bool = True, show_raw: bool = False) -> None:
        name = self.args.project
        project = self._pypi.pull_project(name)

        # TAB_SIZE = 15
        if show_raw:
            self.console.print(project.info)
        # self.console.print(project.info.to_dict())
        # self.console.print(project.info.to_json())
        self.console.print(project.info.__to_ojson__())
        info = project.info
        self.console.rule()
        self.console.print(f"[pale_green1]{info.name}   [medium_purple]{info.version}")
        self.console.print(f"  [dark_orange3]{info.summary}")
        # print(f"Has Github: {project.info.has_github}")
        self.console.print()
        URL_TITLES = (
            'homepage',
            'documentation',
            'release notes',
            'source',
            'tracker',
            'package',
            'release',
            # 'download',
        )
        urls = info.urls
        for title in URL_TITLES:
            url = urls.get(title)
            if url is not None:
                self.console.print(f"  {title:15} {url}")
        self.console.print()
        # Check if license contains a license... e.g. MIT
        license = info.license
        if license and len(license.splitlines()) > 1:
            license = LINESEP + ' '*4 + license
        for title, value in (
            ('Keywords', ', '.join(info.keywords)),
            ('Require Python', info.requires_python),
            ('License', license),
            ('', info.license_expression),
            ('Author', info.author),
            ('', info.author_email),
            # PyPI web page is more complete !
            ('Maintainer', info.maintainer),
            ('', info.maintainer_email),
        ):
            if value:
                # Rich email highlight requires <>
                self.console.print(f"  {title:15} {value}")
            else:
                self.console.print(f"  {title:15} [warning]???")
        self.console.print()
        self.console.print("  [info]Classifiers:")
        for _ in info.classifiers:
            self.console.print(f"      {_}")

        if show_documentation:
            # Fixme:
            for _ in range(2):
                self.console.print()
            _ = info.description
            is_markdown = False
            # self.console.print(f"Description format: {info.description_content_type}")
            # Handle complex type e.g. 'text/markdown; charset=UTF-8; variant=GFM'
            mime_type = info.description_content_type
            i = mime_type.find(';')
            if i != -1:
                mime_type = mime_type[:i]
            match mime_type:
                case 'text/markdown':
                    is_markdown = True
                case 'text/x-rst':
                    self.console.print("[warning]Converted from RST documentation")
                    self.console.print()
                    import pypandoc
                    _ = pypandoc.convert_text(_, 'md', format='rst')
                    is_markdown = True
            if is_markdown:
                # Rich
                #   convert using markdown-it-py and mdurl
                #   code-block are highlighted by pygments
                #   show only title for urls
                _ = Markdown(_)
            self.console.print(_)
        self.console.rule()

    ##############################################

    def search(self) -> None:
        # from pypi_inspect.pypi import ProjectError
        pattern = self.args.search
        matches = [name for name in self._pypi if pattern in name]
        _ = format_number(len(matches))
        self.console.print(f"[info]Found [data]{_}[/] projects matching pattern [data]{pattern}")
        for name in matches[:500]:
            try:
                project = self._pypi.pull_project(name)
                self.console.print()
                self.console.rule()
                # self.console.print(project.info)
                info = project.info
                self.console.print(f"[pale_green1]{info.name}   [medium_purple]{info.version}")
                self.console.print(f"  [dark_orange3]{info.summary}")
                # sort by version
                # theme config file
                # remove None / Add your description here
                # KeyError: 'info'
            except self._pypi_module.ProjectError as e:
                # project was probably deleted from PyPI
                pass

####################################################################################################

class MainGh(SubMain):

    @classmethod
    def subparser(cls, subparsers: argparse._SubParsersAction) -> argparse.ArgumentParser:
        parser_gh = subparsers.add_parser('gh', help='Github')
        parser_gh.add_argument(
            '--info',
            metavar='owner/name',
            required=False,
            help='show repository information'
        )
        parser_gh.add_argument(
            '--clone',
            metavar='owner/name',
            required=False,
            help='clone the repository'
        )
        parser_gh.add_argument(
            '--clone0',
            metavar='owner/name',
            required=False,
            help='clone the repository whith depth=1'
        )
        return parser_gh

    ##############################################

    def __init__(self, main: Main) -> None:
        super().__init__(main)

        from pypi_inspect.github import Github
        # Fixme: token
        github = Github()

        args = self.args
        if args.info:
            owner_name = args.info
            repository = github.repository_info(owner_name)
            self.console.print(repository)
            # self.console.print(repository.to_json())
        else:
            clone = args.clone0 or args.clone
            if clone:
                owner_name = clone
                repository = github.repository_url(owner_name)
                self.console.print(repository)
                repository.clone(no_depth=args.clone0 is not None)

####################################################################################################

def main() -> None:
    Main()

####################################################################################################

if __name__ == '__main__':
    main()
