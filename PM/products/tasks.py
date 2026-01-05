from .sync import main_sinc, pic_sync
from loguru_logger import logger


def sync_catalog():
    logger.info('Начинаю синхронизацию каталога')
    main_sinc()


def sync_images():
    logger.info('Начинаю синхронизацию изображений товаров')
    pic_sync()
