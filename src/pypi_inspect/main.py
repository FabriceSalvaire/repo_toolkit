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
import datetime
import argparse

from rich.console import Console
from rich.markdown import Markdown
from rich.style import Style
from rich.text import Text
from rich.theme import Theme

from .console import format_number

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
            prog='repo-toolkit',
            description='A Repository Toolkit for Github and PyPI',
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
            help='pull project names'
        )
        parser_py.add_argument(
            '--cache',
            metavar='path',
            default=None,
            help='provide an offline PyPI cache'
        )
        parser_py.add_argument(
            '--save-cache',
            metavar='path',
            default=None,
            help='save an offline PyPI cache'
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

        self._parser = parser
        self._args = parser.parse_args()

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
        self._console = Console(theme=custom_theme)

    ##############################################

    def process_args(self) -> None:
        match self._args.command:
            case 'gh':
                self.on_gh()
            case 'py':
                self.on_pypi()
            case None:
                self._parser.print_usage()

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
        if args.projects or args.search:
            if self._args.cache is not None:
                pypi.load(self._args.cache)
            else:
                with self._console.status("[info]Pulling PyPI..."):
                    pypi.pull()
                if args.save_cache:
                    self._console.print(f"Save {args.save_path}")
                    pypi.save(args.save_path)
            _ = format_number(len(pypi))
            now = datetime.datetime.now()
            self._console.print(f"[info]PyPI has [data]{_}[/] projects on [data]{now}")
            if args.search:
                pattern = args.search
                matches = [name for name in pypi if pattern in name]
                _ = format_number(len(matches))
                self._console.print(f"[info]Found [data]{_}[/] projects matching pattern [data]{pattern}")
                for name in matches[:500]:
                    self._console.print()
                    self._console.rule()
                    project = pypi.pull_project(name)
                    # self._console.print(project.info)
                    info = project.info
                    self._console.print(f"[pale_green1]{info.name}   [medium_purple]{info.version}")
                    self._console.print(f"  [dark_orange3]{info.summary}")
                    # sort by version
                    # theme config file
                    # remove None / Add your description here
                    # KeyError: 'info'
            if args.inspect:
                pypi.inspect()
        elif args.project:
            name = args.project
            project = pypi.pull_project(name)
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
