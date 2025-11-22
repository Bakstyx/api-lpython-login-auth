# builds tables if tables in conn dont exist
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio.engine import AsyncEngine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.orm.session import Session
from logger_system.loggers import LokiLoggerService
from alembic import command
from alembic.config import Config
import os


#----------------------------------------------------------------#
#               Base declarative class
#----------------------------------------------------------------#

Base = declarative_base()



#----------------------------------------------------------------#
#   Database class to manage sync and async connections
#----------------------------------------------------------------#
class Database:
    def __init__(
        self,
        db_user,
        db_pass,
        db_host,
        db_port,
        db_name,
        logger: LokiLoggerService,
        alembic_dir="alembic",
    ):
        self.db_user = db_user
        self.db_pass = db_pass
        self.db_host = db_host
        self.db_port = db_port
        self.db_name = db_name
        self.logger = logger
        self.alembic_dir = alembic_dir

        # Cached engines + sessionmakers
        self._sync_engine = None
        self._async_engine = None
        self._sessionlocal = None
        self._asyncsessionlocal = None

    def _build_sync_engine(self) -> Engine:
        if not self._sync_engine:
            db_url = (
                f"postgresql+psycopg2://{self.db_user}:{self.db_pass}"
                f"@{self.db_host}:{self.db_port}/{self.db_name}"
            )
            self._sync_engine = create_engine(db_url, pool_pre_ping=True)
        return self._sync_engine

    def _build_async_engine(self) -> AsyncEngine:
        if not self._async_engine:
            async_db_url = (
                f"postgresql+asyncpg://{self.db_user}:{self.db_pass}"
                f"@{self.db_host}:{self.db_port}/{self.db_name}"
            )
            self._async_engine = create_async_engine(async_db_url, pool_pre_ping=True)
        return self._async_engine

    def get_sessionmaker(self) -> sessionmaker[Session]:
        """Return sync sessionmaker."""
        if not self._sessionlocal:
            engine = self._build_sync_engine()
            self._sessionlocal = sessionmaker(engine, autoflush=False, autocommit=False)
        return self._sessionlocal

    def get_async_sessionmaker(self) -> sessionmaker[Session]:
        """Return async sessionmaker."""
        if not self._asyncsessionlocal:
            engine = self._build_async_engine()
            self._asyncsessionlocal = sessionmaker(
                engine, # type: ignore
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False,
            ) # pyright: ignore[reportCallIssue]
        return self._asyncsessionlocal

    def get_engine(self) -> Engine:
        """Return sync engine directly."""
        return self._build_sync_engine()

    def get_async_engine(self) -> AsyncEngine:
        """Return async engine directly."""
        return self._build_async_engine()

    #Define method to create database if not exists
    def create_db(self, db_name: str, retry: bool = False):
        try:
            # Connect to the default 'postgres' database
            db_url = (
                f"postgresql+psycopg2://{self.db_user}:{self.db_pass}"
                f"@{self.db_host}:{self.db_port}/postgres"
            )
            engine = create_engine(db_url, pool_pre_ping=True)
            self.logger.info(f"Connected to the default 'postgres' database: {db_url}")
            with engine.connect() as connection:
                # Set AUTOCOMMIT isolation level for CREATE DATABASE
                connection = connection.execution_options(isolation_level="AUTOCOMMIT")
                # Check if the database exists
                db_exists_query = text(
                    f"SELECT 1 FROM pg_database WHERE datname='{db_name}'"
                )
                result = connection.execute(db_exists_query)
                exists = result.fetchone() is not None
                if exists:
                    self.logger.info(f"DATABASE {db_name} already exists")
                else:
                    connection.execute(text(f"CREATE DATABASE {db_name}"))
                    self.logger.info(f"DATABASE {db_name} created")
                if retry:
                    self.logger.info(
                        f"DATABASE {db_name} will be deleted and re-created"
                    )
                    connection.execute(text(f"DROP DATABASE {db_name}"))
                    connection.execute(text(f"CREATE DATABASE {db_name}"))
                    connection.commit()
        except SQLAlchemyError as e:
            self.logger.info(f"Error creating database: {e}")

    #Define method to create schema if not exists
    def create_schema(self, schema_name):
        try:
            with self.get_engine().connect() as connection:
                # Check if the schema exists
                schema_exists_query = text(
                    f"SELECT schema_name FROM information_schema.schemata WHERE schema_name = '{schema_name}'"
                )
                result = connection.execute(schema_exists_query)
                exists = result.fetchone() is not None
                if exists:
                    self.logger.info(f"SCHEMA {schema_name} already exists")
                else:
                    connection.execute(
                        text(f"CREATE SCHEMA {schema_name} AUTHORIZATION {self.db_user}")
                    )
                    connection.commit()
                    self.logger.info(f"SCHEMA {schema_name} created")
                connection.close()
        except Exception as e:
            self.logger.info(f"Error: {e}")

    # ------------------------------------------------------------------------
    # Alembic integration
    # ------------------------------------------------------------------------
    def _alembic_config(self):
        """Return Alembic Config object with correct database URL."""
        alembic_cfg = Config(os.path.join(self.alembic_dir, "alembic.ini"))
        db_url = (
            f"postgresql+psycopg2://{self.db_user}:{self.db_pass}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
        alembic_cfg.set_main_option("sqlalchemy.url", db_url)
        return alembic_cfg

    def alembic_upgrade(self, revision="head"):
        """Run alembic upgrade."""
        alembic_cfg = self._alembic_config()
        command.upgrade(alembic_cfg, revision)

    def alembic_downgrade(self, revision="-1"):
        """Run alembic downgrade."""
        alembic_cfg = self._alembic_config()
        command.downgrade(alembic_cfg, revision)

    def alembic_revision(self, message="new migration", autogenerate=True):
        """Create a new migration revision."""
        alembic_cfg = self._alembic_config()
        command.revision(alembic_cfg, message=message, autogenerate=autogenerate)
