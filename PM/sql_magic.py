import psycopg
import json

from config import DB_NAME, DB_USERNAME, DB_PASSWORD, HOST
from loguru_logger import logger
# проверка на обновление!


class PgSqlModel:
    def __init__(self, table):
        """
        Инициализация объекта для работы с PgSql.
        Добавление тригеров.
        """
        self.table = table
        self.conn = psycopg.connect(f"dbname={DB_NAME} user={DB_USERNAME} password={DB_PASSWORD} host={HOST} port=5432")
        logger.info("Соединение установлено.")
        cursor = self.conn.cursor()
        """Триггер срабатывает при обновлении в модели товаров и пересчитывает общие остатки."""
        cursor.execute('''DROP TRIGGER IF EXISTS unity_stock_after_update ON products_product;''')
        cursor.execute('''CREATE OR REPLACE FUNCTION update_general_stocks() 
                            RETURNS TRIGGER AS $$
                            BEGIN
                                NEW.general_stocks = COALESCE(NEW.stocks_9, 0) +
                                                     COALESCE(NEW.stocks_kh, 0) +
                                                     COALESCE(NEW.stocks_mol, 0) +
                                                     COALESCE(NEW.stocks_sol, 0);
                                RETURN NEW;
                            END;
                            $$ LANGUAGE plpgsql;''')
                                
        cursor.execute('''CREATE TRIGGER unity_stock_after_update
                            BEFORE UPDATE ON products_product
                            FOR EACH ROW
                            EXECUTE FUNCTION update_general_stocks();''')

        """Триггер срабатывает при добавлении нового объекта в модель товаров и пересчитывает общие остатки."""
        cursor.execute('''DROP TRIGGER IF EXISTS unity_stock_after_insert ON products_product;''')
        cursor.execute('''CREATE OR REPLACE FUNCTION unity_stock_after_insert() 
                            RETURNS TRIGGER AS $$
                            BEGIN
                                NEW.general_stocks = COALESCE(NEW.stocks_9, 0) +
                                                     COALESCE(NEW.stocks_kh, 0) +
                                                     COALESCE(NEW.stocks_mol, 0) +
                                                     COALESCE(NEW.stocks_sol, 0);
                                RETURN NEW;
                            END;
                            $$ LANGUAGE plpgsql;''')

        cursor.execute('''CREATE TRIGGER unity_stock_after_insert
                            BEFORE UPDATE ON products_product
                            FOR EACH ROW
                            EXECUTE FUNCTION unity_stock_after_insert();''')

    def object_exists(self, column_name, primary_key):
        """
        Проверяет наличие объекта в таблице по заданным условиям.
        :param primary_key: первичный ключ.
        :param column_name: название поля
        :return: True, если объект существует, иначе False.
        """
        query = f"SELECT 1 FROM {self.table} WHERE {column_name} = '{primary_key}'"

        cursor = self.conn.cursor()
        cursor.execute(query)

        return cursor.fetchone() is not None

    def add_object(self, **kwargs):
        """
        Добавляет объект в таблицу.
        :param kwargs: Словарь с названиями колонок и значениями для вставки.
        """
        columns = ', '.join(kwargs.keys())
        fields_for_upd = ', '.join([f"{fld} = COALESCE(EXCLUDED.{fld}, {self.table}.{fld})" for fld in kwargs.keys()])

        placeholders = ', '.join(['%s'] * len(kwargs))
        values = tuple(kwargs.values())

        pk_field = {"products_product": "sbis_id", "products_category": "id"}
        query = (f"INSERT INTO {self.table} ({columns})\n"
                 f"VALUES ({placeholders})\n"
                 f"ON CONFLICT({pk_field[self.table]}) DO UPDATE SET "
                 f"{fields_for_upd};"
                 )
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, values)
        except Exception as e:
            logger.error(f"Ошибка запроска к БД. {kwargs}\n{e} \nЗапрос - {query}")
        self.conn.commit()

    def get_image_list(self, sbis_id):
        if self.table != 'products_product':
            logger.error('Метод get_image_list используется только с таблицей products_product')
            raise Exception
        query = (f"SELECT images_response "
                 f"FROM {self.table} "
                 f"WHERE sbis_id = '{sbis_id}'")
        cursor = self.conn.cursor()
        cursor.execute(query)

        result = cursor.fetchone()
        if result:
            return result[0]


if __name__ == "__main__":
    # parameters = {'Тип': 'Пищевая добавка'}
    # parameters_json = json.dumps(parameters, ensure_ascii=False)
    # new_object = {
    #     "sbis_id": "МЛ-00010453", 'images_response': ["11yuioy"]
    # }
    # new_object = {
    #     "id": 1, 'name': 'Мухоморы', 'parent_id ': None
    # }
    SQLM = PgSqlModel("products_product")
    # print(SQLM.get_image_list('00-00012757'))
    # SQLM = PgSqlModel("products_category")
    # SQLM.add_object(**new_object)
    # SQLM.add_product(**new_object)
    # result = SQLM.object_exists("sbis_id", "X12345")
    # print(result)
    # #
    # with sqlite3.connect(PATH_TO_BD) as conn:
    #     columns = ', '.join(new_object.keys())
    #     placeholders = ', '.join(['?'] * len(new_object))
    #     query = (f"INSERT INTO products_product (sbis_id, name)"
    #              f"VALUES ('X129378943', 'Товар');")
    #     values = tuple(new_object.values())
    #     cursor = conn.cursor()
    #     cursor.execute(query)
    #     conn.commit()

