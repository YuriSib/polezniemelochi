import requests
import aiohttp
from datetime import datetime
import time
import json
import os
import django
from django.db.utils import IntegrityError
import asyncio
import sys
from pathlib import Path
from transliterate import translit

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from loguru_logger import logger
from config import SBIS_TOKEN
from sql_magic import PgSqlModel


def measure_time(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        elapsed_time = end_time - start_time
        logger.info(f"Функция {func.__name__} выполнилась за {elapsed_time:.6f} секунд")
        return result
    return wrapper


async def fetch_data(url, parameters, download_file_path=None):
    headers = {
        "X-SBISAccessToken": SBIS_TOKEN
    }
    while True:
        connector = aiohttp.TCPConnector(ssl=True)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(url, headers=headers, params=parameters) as response:
                if response.status == 200 and not download_file_path:
                    return await response.json()
                elif response.status == 200 and download_file_path:
                    with open(download_file_path, 'wb') as file:
                        file.write(await response.read())
                        break
                else:
                    continue


async def get_trade_point():
    parameters = {
        'withPhones': 'true',
        'withPrices': 'true'
    }
    url = 'https://api.sbis.ru/retail/point/list?'
    response = await fetch_data(url=url, parameters=parameters)

    salesPoints = response.get('salesPoints')
    row = 2
    point_list = []
    for point in salesPoints:
        name = point.get('name')
        address = point.get('address')
        id_ = point.get('id')
        prices = point.get('prices')
        defaultPriceList = point.get('defaultPriceList')

        point_list.append((name, id_))

    return point_list


async def get_prises_list(headers):
    date = datetime.now().strftime("%d.%m.%Y")
    parameters = {
                # 'pointId': 334198,
                'actualDate': date
            }
    url = 'https://api.sbis.ru/retail/nomenclature/price-list?'
    response = requests.get(url, params=parameters, headers=headers).json()


async def get_products(price, point_id):
    page = 0
    nomenclatures = []
    while True:
        parameters = {
            'pointId': point_id,
            'priceListId': price,
            'withBalance': 'true',
            'withBarcode': 'false',
            'page': page,
            'pageSize': '2000'
        }
        url = 'https://api.sbis.ru/retail/nomenclature/list?'

        response = await fetch_data(url=url, parameters=parameters)
        nomenclatures.extend(response['nomenclatures'])

        if response['outcome']['hasMore']:
            logger.info(f'Получил ответ по странице №{page}')
            page += 1
            # logger.warning('Работа фунцкии прекращена досрочно')
            # return nomenclatures
        else:
            return nomenclatures


@measure_time
async def get_item_list(point_id=None):
    prices_list = [140, 138, 142, 143, 139, 124, 136]

    tasks = [get_products(price, point_id) for price in prices_list if point_id]
    responses = await asyncio.gather(*tasks)
    nomenclatures = []
    for response in responses:
        nomenclatures.extend(response)

    category_list, product_list = [], []
    for product in nomenclatures:
        if product["isParent"]:
            category_list.append((product["hierarchicalId"], product["hierarchicalParent"], product["name"]))
        elif not product["isParent"]:
            product_list.append(({
                'sbis_id': product['nomNumber'],
                'name': product['name'],
                'description': product['description'],
                'parameters': product['attributes'],
                'images': product['images'],
                'price': product['cost'],
                'category': product['hierarchicalParent'],
                'stocks': product['balance']
            }))
    return category_list, product_list


@measure_time
def catalog_sync(category_list, product_list):
    PG_category = PgSqlModel("products_category")
    for category in category_list:
        id_, parent_id, name = category[0], category[1], category[2]

        try:
            PG_category.add_object(**{"id": id_, 'name': name, 'parent_id ': parent_id})
        except Exception as e:
            logger.error(f'При попытке обновить данные в модели Категорий возникла ошибка: \n{e}\n'
                         f'Данные категории:\nНазвание - {name}; parent_id - {parent_id}; id - {id_}')

            # category = PG_category.object_exists(column_name='id', primary_key=id_)
            parent_category = PG_category.object_exists(column_name='parent_id', primary_key=parent_id)

            if not parent_category:
                logger.warning(f'Не существует родительской категории с таким ID')

            logger.debug(f"category_list : \n{category_list}")

    logger.info(f'Получено {len(product_list)} товара!')
    cnt = 0
    PG_product = PgSqlModel("products_product")
    for product in product_list:
        parameters = json.dumps(product['parameters'])

        if not product['sbis_id'] or not product['category']:
            cnt += 1
            continue

        description = product['description'].replace('<p version="2">', '').replace('</p>', '') if product['description'] else ''

        product_data = {
            "sbis_id": product['sbis_id'], 'name': product['name'], 'description': description,
            'parameters': parameters, 'price': product['price'],
            'category_id': product['category'], 'stocks_mol': product['stocks']
        }

        try:
            PG_product.add_object(**product_data)

            cnt += 1
            if cnt % 500 == 0:
                logger.info(f'Обработано {cnt} товаров')
        except IntegrityError:
            logger.error(f'Ошибка IntegrityError ')


@measure_time
def stocks_update(product_list, point_name):
    cnt_zero_remains = 0
    PG_product = PgSqlModel('products_product')
    for product in product_list:
        sbis_id, stocks = product['sbis_id'], product['stocks']
        if stocks == 0.0:
            cnt_zero_remains += 1
        else:
            update_data = {'sbis_id': sbis_id, point_name: stocks}
            PG_product.add_object(**update_data)
    logger.info(f"В результате обновления остатков {point_name} установлено, что {cnt_zero_remains} товаров имеют 0 остаток.")


def count_files_in_directory(directory_path):
    """Возвращает количество файлов в указанной директории."""
    directory = Path(directory_path)
    if not directory.is_dir():
        raise ValueError(f"Указанный путь {directory_path} не является директорией.")

    return sum(1 for item in directory.iterdir() if item.is_file())


def product_pic_sync(product_list):
    '''Итерируясь по списку товаров, ищем обновления в поле БД "images_response", если обновление есть,
    скачиваем картинки и вставляем обновление в БД'''

    parent_dir = Path(__file__).resolve().parent.parent
    media_dir = parent_dir / "media" / "products"

    PG_product = PgSqlModel("products_product")
    logger.info(f'Начинаю итерироваться по {len(product_list)} товарам. \n'
                f'На начало итерации в дирректории {count_files_in_directory(media_dir)} файлов')
    cnt_prod = 0
    for product in product_list:
        current_images = product['images'] if product['images'] else []
        old_images = PG_product.get_image_list(product['sbis_id'])
        if not product['sbis_id']:
            continue
        file_name_h1 = translit(product['sbis_id'], language_code='ru', reversed=True)

        file_flag = Path(media_dir / f"{file_name_h1}-1.jpg").is_file() # False - Если картинки товара нет
        new_pic_flag = old_images != current_images # False - если есть обновления в поле images_response

        # Если есть обновление или если есть ссылка, но нет файла
        if (new_pic_flag and current_images) or not file_flag:
            cnt_prod += 1
            images_data = {"sbis_id": product['sbis_id'], 'images_response': current_images}
            PG_product.add_object(**images_data)

            cnt_img = 1
            for img in current_images:
                url = 'https://api.sbis.ru/retail/' + img
                file_name = file_name_h1 + '-' + str(cnt_img)
                file_path = media_dir / f"{file_name}.jpg"

                response = requests.get(url, headers={"X-SBISAccessToken": SBIS_TOKEN})
                with open(file_path, 'wb') as file:
                    file.write(response.content)

                cnt_img += 1

            if not cnt_prod % 100:
                logger.info(f"На текущий момент скачаны изображения для {cnt_prod} товаров")

    logger.info(f'Всего обработано {cnt_prod} товаров')


def pic_sync():
    category_list, product_list = asyncio.run(get_item_list(334198))
    product_pic_sync(product_list)


def main_sinc():
    category_list, product_list = asyncio.run(get_item_list(334198))
    catalog_sync(category_list, product_list)

    stores = {'stocks_sol': 388498, 'stocks_9': 388508, 'stocks_kh': 334620}
    for point_name, point_id in stores.items():
        logger.info(f'Начинаю обновление остатков для {point_name}')
        category_list_, product_list_ = asyncio.run(get_item_list(point_id))
        stocks_update(product_list_, point_name)


if __name__ == "__main__":
    # print(asyncio.run(get_item_list()))
    # main_sinc()
    pic_sync()

