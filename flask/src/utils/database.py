import sqlalchemy
import logging
import urllib.parse
import re
from contextlib import contextmanager
from sqlalchemy.sql import text
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


class DatabaseClient:
    def __init__(self, db_type, database, username, password, host, port=None):
        self.db_type = db_type.lower()
        self.database = database
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.logger = logging.getLogger(__name__)

        self.logger.info(f"Initializing DatabaseClient with db_type={db_type}, database={database}, username={username}, host={host}, port={port}")

        if self.db_type == 'mssql':
            driver = 'mssql+pymssql'
        elif self.db_type == 'mariadb':
            driver = 'mariadb+mariadbconnector'
        elif self.db_type == 'postgresql':
            driver = 'postgresql+psycopg2'
        else:
            raise ValueError(f"Invalid database type {self.db_type}")

        connection_string = f'{driver}://{urllib.parse.quote_plus(username)}:{urllib.parse.quote_plus(password)}@{urllib.parse.quote_plus(host)}:{urllib.parse.quote_plus(port)}/{urllib.parse.quote_plus(database)}'
        safe_connection_info = f'{driver}://{urllib.parse.quote_plus(host)}:{urllib.parse.quote_plus(port)}/{urllib.parse.quote_plus(database)}'
        self.logger.info(f"Connection info (credentials redacted): {safe_connection_info}")

        # pool_pre_ping helps avoid handing out stale connections.
        # pool_recycle mitigates long-lived connections being dropped by the server/network.
        self.engine = create_engine(
            connection_string,
            pool_pre_ping=True,
            pool_recycle=1800,
        )

        # Prefer a dedicated session factory so callers can reliably close sessions.
        self._SessionLocal = sessionmaker(bind=self.engine)

    def get_engine(self):
        return self.engine

    def get_connection(self):
        try:
            if self.engine:
                return self.engine.connect()
            self.logger.error("DatabaseClient not initialized properly. Engine is None. Check error from init.")
        except Exception as e:
            self.logger.error(f"Error connecting to database: {e}")

    def get_session(self):
        try:
            if self.engine:
                return self._SessionLocal()
            self.logger.error("DatabaseClient not initialized properly. Engine is None. Check error from init.")
        except Exception as e:
            self.logger.error(f"Error connecting to database: {e}")

    @contextmanager
    def session_scope(self):
        """
        Provide a transactional scope around a series of operations.

        Always closes the session (returning the connection to the pool).
        Rolls back on exception.
        """
        session = self.get_session()
        try:
            yield session
        except Exception:
            try:
                if session is not None:
                    session.rollback()
            finally:
                raise
        finally:
            try:
                if session is not None:
                    session.close()
            except Exception:
                pass

    def execute_sql(self, sql):
        try:
            with self.get_connection() as conn:
                res = conn.execute(sqlalchemy.text(sql))
                conn.commit()
                return res
        except Exception as e:
            self.logger.error(f"Error executing SQL: {e}")

    def ensure_database_exists(self):
        try:
            if not self.database:
                raise ValueError("Database name is empty")
            # Prevent SQL injection / invalid identifiers in CREATE DATABASE.
            # If you need more permissive names, expand this validation carefully.
            if not re.fullmatch(r"[A-Za-z0-9_-]+", self.database):
                raise ValueError(
                    "Invalid database name. Allowed: letters, digits, underscore, dash. "
                    f"Got: {self.database!r}"
                )

            if self.db_type == 'mssql':
                driver = 'mssql+pymssql'
            elif self.db_type == 'mariadb':
                driver = 'mariadb+mariadbconnector'
            elif self.db_type == 'postgresql':
                driver = 'postgresql+psycopg2'
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")

            # IMPORTANT:
            # Creating a database requires connecting to a maintenance database, not the target DB.
            # Otherwise, connecting fails when the DB doesn't exist yet.
            if self.db_type == 'mssql':
                maintenance_db = 'master'
            elif self.db_type == 'postgresql':
                maintenance_db = 'postgres'
            else:
                # MariaDB/MySQL typically allow CREATE DATABASE from any DB, but use a known default.
                maintenance_db = 'mysql'

            connection_string = (
                f'{driver}://{urllib.parse.quote_plus(self.username)}:'
                f'{urllib.parse.quote_plus(self.password)}@{urllib.parse.quote_plus(self.host)}:'
                f'{urllib.parse.quote_plus(self.port)}/{urllib.parse.quote_plus(maintenance_db)}'
            )
            engine = create_engine(connection_string, isolation_level="AUTOCOMMIT")
            with engine.connect() as conn:
                if self.db_type == 'mssql':
                    conn.execute(text(f"IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = '{self.database}') CREATE DATABASE [{self.database}]"))
                elif self.db_type == 'mariadb':
                    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{self.database}`"))
                elif self.db_type == 'postgresql':
                    result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{self.database}'"))
                    if not result.scalar():
                        conn.execute(text(f'CREATE DATABASE "{self.database}"'))
                self.logger.info(f"Database {self.database} ensured to exist")
        except Exception as e:
            self.logger.error(f"Error ensuring database exists: {e}")
