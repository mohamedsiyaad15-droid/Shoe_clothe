"""
Celery Configuration for ERP System.
"""

import os
from celery import Celery
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'erp_system.settings')

app = Celery('erp_system')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
