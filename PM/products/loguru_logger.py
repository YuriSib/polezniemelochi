from loguru import logger
import os

# Настройте путь к логам
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), 'logs', 'project.log')

# Создайте директорию для логов, если её нет
os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)

# Настройка Loguru
logger.add(
    LOG_FILE_PATH,
    rotation="10 MB",  # Размер файла для ротации
    retention="10 days",  # Срок хранения логов
    compression="zip",  # Сжатие старых логов
    level="DEBUG",  # Уровень логирования
    format="{time:YYYY-MM-DD at HH:mm:ss} | {level} | {message}",
)

# Экспортируйте настроенный логгер
__all__ = ["logger"]