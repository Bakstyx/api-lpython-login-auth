import os
from dotenv import load_dotenv
from src.database import Database
from src.logger import LoggerSingleton

# Environment variables
load_dotenv(".env.prod")


# Logger configuration
logger = LoggerSingleton.setup_logger()


# Database configuration
db_proyect = Database(
    db_user=os.getenv("db_user"),
    db_pass=os.getenv("db_password"),
    db_host=os.getenv("db_host"),
    db_port=os.getenv("db_port"),
    db_name=os.getenv("db_name"),
    logger=logger,
)

def run_initializator():
    """
    Run the initializator to create the database and schemas.
    """
    # Check if the database exists
    try:
        logger.info("Database does not exist. Creating database...")
        db_name = os.getenv("db_name")
        if not db_name:
            raise ValueError("Environment variable 'db_name' is not set.")
        db_proyect.create_db(db_name, retry=False)
        logger.info("Database created.")
    except Exception as e:
        logger.error(f"Error creating database: {e}")

    # Create schemas
    logger.info("Creating schemas...")
    try:
        db_proyect.create_schema(os.getenv("db_schema"))
        logger.info("Schemas created.")
    except Exception as e:
        logger.error(f"Error creating schemas: {e}")

