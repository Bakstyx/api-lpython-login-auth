import os
from logger_system.loggers import LokiLoggerService



class LoggerSingleton:
    _instance = None

    @classmethod
    def setup_logger(cls) -> LokiLoggerService:
        if cls._instance is None:
            loki_config = {
                "loki_url": f"https://{os.getenv('loki_instance')}:{os.getenv('loki_token')}@{os.getenv('loki_url')}/loki/api/v1/push",
                "labels": {
                    "application": os.getenv("loki_service"),
                    "environment": os.getenv("env"),
                },
                "label_keys": {},
                "loki_metadata": {"source": "python_logger_service"},
            }
            cls._instance = LokiLoggerService(
                loki_config=loki_config, name="Login-Auth-API"
            )
        return cls._instance
