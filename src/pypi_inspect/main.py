####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

__all__= ['main']

####################################################################################################

from pathlib import Path
import argparse

from rich.console import Console
from rich.markdown import Markdown

####################################################################################################

class Main:

    ##############################################

    def __init__(self) -> None:
        self.parse_args()
        self.init_console()
        self.process_args()

    ##############################################

    def parse_args(self) -> None:
        parser = argparse.ArgumentParser(
            prog='',
            description='',
            epilog=''
        )
        subparsers = parser.add_subparsers(
            dest='command',
            help='choose one of these subcommands',
        )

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

        parser_py = subparsers.add_parser('py', help='PyPI')
        parser_py.add_argument(
            '--projects',
            action='store_true',
            default=False,
            help='pull project names'
        )
        parser_py.add_argument(
            '--project',
            metavar='name',
            required=False,
            help='print project information'
        )
        parser_py.add_argument(
            '--cache',
            metavar='path',
            default=None,
            help='provide an offline PyPI cache'
        )

        self._args = parser.parse_args()

    ##############################################

    def init_console(self) -> None:
        self._console = Console()

    ##############################################

    def process_args(self) -> None:
        match self._args.command:
            case 'gh':
                self.on_gh()
            case 'py':
                self.on_pypi()

    ##############################################

    def on_gh(self) -> None:
        from pypi_inspect.github import Github

        # Fixme: token
        github = Github()

        args = self._args
        if args.info:
            owner_name = args.info
            repository = github.repository_info(owner_name)
            self._console.print(repository)
            # self._console.print(repository.to_json())
        else:
            clone = args.clone0 or args.clone
            if clone:
                owner_name = clone
                repository = github.repository_url(owner_name)
                self._console.print(repository)
                repository.clone(no_depth=args.clone0 is not None)

    ##############################################

    def on_pypi(self) -> None:
        from pypi_inspect.pypi import PyPI

        pypi = PyPI()

        args = self._args
        if args.prjects:
            print(f"Pulling PyPI...")
            if self._args.cache is not None:
                pypi.load(self._args.cache)
            else:
                pypi.pull()
            print(f"Number of projects: {len(pypi):_}")
            # pypi.save(cache_path)
            # for name in pypi:
            #     print(name)
            pypi.inspect()
        elif args.project:
            project_name = args.project
            project = pypi.pull_project(project_name)
            # Fixme: very slow fr numpy !!!
            # console.print(project._data)
            self._console.print(project.info)
            self._console.print(Markdown(project.info.description))
            print(f"Has Github: {project.info.has_github}")

####################################################################################################

def main() -> None:
    Main()

####################################################################################################

if __name__ == '__main__':
    main()
