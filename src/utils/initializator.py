import os
from src.env import Env
from src.ddbb_template.ddbb_builds import ddbb
from src.loggers.loggers import PostgreSQLLogger


env = Env(".env")
env.load_env()

db_proyect = ddbb(
    db_user=os.getenv("db_user"),
    db_pass=os.getenv("db_password"),
    db_host=os.getenv("db_host"),
    db_port=os.getenv("db_port"),
    db_name=os.getenv("db_name"),
)

def run_initializator():
    """
    Run the initializator to create the database and schemas.
    """
    # Check if the database exists
    db_exists = db_proyect.db_connect()
    if not db_exists:
        print("Database does not exist. Creating database...")
        db_proyect.create_db(os.getenv("db_name"), retry=True)
        print("Database created.")
    else:
        print("Database already exists.")

    # Create schemas
    print("Creating schemas...")
    try:
        db_proyect.create_schema("yfinance")
        db_proyect.create_schema("logs")
        db_proyect.create_schema("rofex")
        db_proyect.create_schema("alphavantage")
        db_proyect.create_schema("users")
        print("Schemas created.")
    except Exception as e:
        print(f"Error creating schemas: {e}")
    finally:
        db_proyect.db_connect().close()
        

#db_proyect.create_db(env.get_env_var("db_name"), retry=False)
#db_proyect.create_schema("yfinance")
#db_proyect.create_schema("logs")
#db_proyect.create_schema("rofex")
#db_proyect.create_schema("alphavantage")
#db_proyect.create_schema("users")