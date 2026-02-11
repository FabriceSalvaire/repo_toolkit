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
        parser.add_argument(
            '--gh',
            required=False,
        )
        parser.add_argument(
            '--gh-clone',
            required=False,
        )
        parser.add_argument(
            '--gh-clone-no-depth',
            required=False,
        )
        parser.add_argument(
            '--pypi-projects',
            action='store_true',
            # default=False,
            default=None,
        )
        parser.add_argument(
            '--pypi-project',
            required=False,
        )
        parser.add_argument(
            '--cache',
            default=None,
        )
        self._args = parser.parse_args()

        # argparse limitation...
        self._vargs = vars(self._args)
        print(self._vargs)
        for key in (
            'gh',
            'gh_clone',
            'gh_clone_no_depth',
            'pypi_projects',
            'pypi_project',
            ):
            if self._vargs[key] is None:
                del self._vargs[key]

    ##############################################

    def init_console(self) -> None:
        self._console = Console()

    ##############################################

    def process_args(self) -> None:
        for key in self._vargs:
            if key.startswith('gh'):
                self.on_gh(key)
            if key.startswith('pypi'):
                self.on_pypi(key)

    ##############################################

    def on_gh(self, key: str) -> None:
        from pypi_inspect.github import Github
        # Fixme: token
        github = Github()

        match key:
            case 'gh':
                owner_name = self._args.gh
                repository = github.repository_info(owner_name)
                self._console.print(repository)
                # self._console.print(repository.to_json())
            case 'gh_clone' | 'gh_clone_no_depth':
                owner_name = self._vargs[key]
                repository = github.repository_url(owner_name)
                self._console.print(repository)
                repository.clone(no_depth=key == 'gh_clone_no_depth')

    ##############################################

    def on_pypi(self, key: str) -> None:
        from pypi_inspect.pypi import PyPI

        pypi = PyPI()

        match key:
            case 'pypi_projects':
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
            case 'pypi_project':
                project_name = self._vargs[key]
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
