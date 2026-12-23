import logging

from core.settings import settings


def get_logger(name: str = "default") -> logging.Logger:
    logging.basicConfig()
    logger = logging.getLogger(name)
    logger.setLevel(settings.log_level)

    return logger
