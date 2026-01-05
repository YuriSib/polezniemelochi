from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'PM.settings')

app = Celery('PM')
app.config_from_object('django.conf:settings', namespace='CELERY')

# app.conf.beat_schedule = {
#     'sync-products-every-2-hours': {
#         'task': 'products.tasks.sync_catalog',
#         'schedule': 5,
#     },
# }
app.autodiscover_tasks()
