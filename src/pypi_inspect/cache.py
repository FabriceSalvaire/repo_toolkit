####################################################################################################
#
# pypi_inspect — 
# Copyright (C) 2026 Fabrice SALVAIRE
# SPDX-License-Identifier: AGPL-3.0-or-later
#
####################################################################################################

"""This module implements a cache.

"""

# PyPY has 750 000 packages at beginning of 2026.
# It is extremely slow to store 750k rows in sqlite.

####################################################################################################

__all__ = ['']

####################################################################################################

from pathlib import Path
import datetime
import sqlite3

import orjson

# import libsql as sqlite3

from .pypi import ProjectMetadata

####################################################################################################

type PathStr = Path | str

####################################################################################################

class SqlitePyPICache:

    ##############################################

    def __init__(self, path: PathStr) -> None:
        path = Path(path)
        self._created = not path.exists()
        self._connection = sqlite3.connect(path)
        self._cursor = self._connection.cursor()
        if self._created:
            self._create_table()

    ##############################################

    def _execute(self, *args) -> None:
        self._connection.execute(*args)

    def _commit(self) -> None:
        self._connection.commit()

    ##############################################

    def _create_table(self) -> None:
        # SQlite Types
        # NULL
        # INTEGER signed integer, stored in 0, 1, 2, 3, 4, 6, or 8 bytes depending on the magnitude of the value
        # REAL floating point value, stored as an 8-byte IEEE floating point number
        # TEXT string, stored using the database encoding (UTF-8, UTF-16BE or UTF-16LE)
        # BLOB of data

        # Fixme: constraints
        CREATE_QUERIES = (
            'CREATE TABLE IF NOT EXISTS kwarg (name TEXT, date TEXT, value BLOB)',
            'CREATE TABLE IF NOT EXISTS projects (name TEXT, date TEXT, metdata BLOB)',
            'CREATE VIRTUAL TABLE IF NOT EXISTS projects_fts USING fts5(name, description)',
        )
        for _ in CREATE_QUERIES:
            self._execute(_)
        self._commit()

    ##############################################

    def __del__(self) -> None:
         self._connection.close()

    ##############################################

    @property
    def now(self) -> str:
        return datetime.datetime.now(tz=datetime.UTC).isoformat()

    ##############################################

    def store_key(self, name: str, value: bytes) -> None:
        now = self.now
        self._execute('INSERT INTO kwarg VALUES(?, ?, ?)', (name, now, value))
        self._commit()

    ##############################################

    def store_project(self, project: ProjectMetadata) -> None:
        match project:
            case ProjectMetadata():
                name = project.name
                blob = project.to_bjson()
            case str():
                name = project
                blob = ''
        now = self.now
        self._execute('INSERT INTO projects VALUES(?, ?, ?)', (name, now, blob))
        if blob:
            self._execute('INSERT INTO projects_fts VALUES(?, ?)', (name, project.description))
        self._commit()

    ##############################################

    def restore_project(self, name: str) -> ProjectMetadata | None:
        self._execute('SELECT date, metadata FROM projects WHERE name = ?', name)
        row = self._cursor.fetchone()
        if row is None:
            return None
        entry_date, data = row
        entry_date = datetime.datetime.fromisoformat(entry_date)
        data = orjson.loads(data)
        return ProjectMetadata(**data)

        # # cursor.execute("SELECT * FROM projects_fts WHERE projects_fts MATCH 'cookie'")
        # cursor.execute("SELECT * FROM projects_fts WHERE description MATCH 'cookie'")
        # row = cursor.fetchone()
        # console.print(row)
