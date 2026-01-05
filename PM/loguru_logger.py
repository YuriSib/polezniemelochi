from loguru import logger
import os

# Настройте путь к логам
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), 'logs')

# Создайте директорию для логов, если её нет
os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)

logger.add(f'{LOG_FILE_PATH}/log.log', rotation='20 mb', level="DEBUG")
logger.add(f'{LOG_FILE_PATH}/info.log', rotation='20 mb', level="INFO")
logger.add(f'{LOG_FILE_PATH}/warning.log', rotation='10 mb', level="WARNING")
logger.add(f'{LOG_FILE_PATH}/errors.log', rotation='10 mb', level="ERROR")
logger.add(f'{LOG_FILE_PATH}/critical.log', rotation='10 mb', level="CRITICAL")

# Экспортируйте настроенный логгер
__all__ = ["logger"]