from django.apps import AppConfig


class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'products'

    def ready(self):
        from .tasks import sync_catalog, sync_images
        from .scheduler import appointment_schedulers

        print('......start......')

        sync_catalog()
        appointment_schedulers.add_job(
            id='save file',
            func=sync_catalog,
            trigger='interval',
            # seconds=5,
            minutes=60,
            # hours=3
        )

        appointment_schedulers.add_job(
            id='daily_summary',
            func=sync_images,
            trigger='interval',
            # seconds=5,
            # minutes=30,
            hours=24
        )

        appointment_schedulers.start()
