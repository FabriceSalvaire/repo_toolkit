####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

__all__= ['main']

####################################################################################################

from rich.console import Console
from rich.markdown import Markdown

from pypi_inspect import PyPI

####################################################################################################

def main() -> None:
    console = Console()

    cache_path = 'pipy-cache.json'

    pypi = PyPI()

    # print(f"Pulling PyPI...")
    # pypi.pull()
    # pypi.load(cache_path)
    # print(f"Number of projects: {len(pypi):_}")
    # pypi.save(cache_path)
    # for name in pypi:
    #     print(name)
    # pypi.inspect()

    project_name = 'numpy'
    # project_name = 'colorama'
    project = pypi.pull_project(project_name)
    # Fixme: very slow fr numpy !!!
    # console.print(project._data)
    console.print(project.info)
    console.print(Markdown(project.info.description))
    print(f"Has Github: {project.info.has_github}")

####################################################################################################

if __name__ == '__main__':
    main()
