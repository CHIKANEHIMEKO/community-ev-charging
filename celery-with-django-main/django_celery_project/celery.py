from __future__ import absolute_import, unicode_literals
import os

from celery import Celery
from django.conf import settings
from celery.schedules import crontaby
from kombu import Queue


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_celery_project.settings')

app = Celery('django_celery_project')
app.conf.enable_utc = False

app.conf.update(
    timezone = 'Asia/Taipei',
    CELERY_SEND_TASK_ERROR_EMAILS= True
    )

app.config_from_object(settings, namespace='CELERY')


# Celery Beat Settings
app.conf.beat_schedule = {
    'update_firestore_record_86': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B1V_1_86',),
    },
    'update_firestore_record_87': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B1V_2_87',),
    },
    'update_firestore_record_88': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_1_88',),
    },
    'update_firestore_record_89': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_2_89',),
    },
    'update_firestore_record_90': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_3_90',),
    },
    'update_firestore_record_92': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_4_92',),
    },
    'update_firestore_record_84': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_4_84',),
    },
    'update_firestore_record_95': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_2_95',),
    },
    'update_firestore_record_91': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_3_91',),
    },
    'update_firestore_record_93': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_4_93',),
    },
    'update_firestore_record_82': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_3_82',),
    },
    'update_firestore_record_94': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_1_94',),
    },
    'update_firestore_record_30': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_4_30',),
    },
    'update_firestore_record_83': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_2_83',),
    },
    # 2024/6/1 加入
    'update_firestore_record_18': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B1V_1_18',),
    },  
    'update_firestore_record_24': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B1V_2_24',),
    },  
    'update_firestore_record_25': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B2V_1_25',),
    }, 
    'update_firestore_record_19': {
        'task': 'firestore_doc.tasks.update_records',
        'schedule': crontab(),
        'args':('B3V_2_19',),
    },   
    # 半小時檢查一次剩餘金額
    'check_half_hour_86': {
        'task': 'firestore_doc.tasks.check_points_halfhour', 
        'schedule': crontab(minute='*/30'),
        'args':('B1V_1_86',),
    },
    'check_half_hour_87': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B1V_2_87',),
    },
    'check_half_hour_88': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_1_88',),
    },
    'check_half_hour_89': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_2_89',),
    },
    'check_half_hour_90': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_3_90',),
    },
    'check_half_hour_92': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_4_92',),
    },
    'check_half_hour_84': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_4_84',),
    },
    'check_half_hour_95': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_2_95',),
    },
    'check_half_hour_91': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_3_91',),
    },
    'check_half_hour_93': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_4_93',),
    },
    'check_half_hour_82': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_3_82',),
    },
    'check_half_hour_94': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_1_94',),
    },
    'check_half_hour_30': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_4_30',),
    },
    'check_half_hour_83': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_2_83',),
    },
    # 2024/6/1 加入
    'check_half_hour_18': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B1V_1_18',),
    },
    'check_half_hour_24': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B1V_2_24',),
    },
    'check_half_hour_25': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B2V_1_25',),
    },
    'check_half_hour_19': {
        'task': 'firestore_doc.tasks.check_points_halfhour',
        'schedule': crontab(minute='*/30'),
        'args':('B3V_2_19',),
    },
    # 每個月更新一次 # 修改特定時間
    'update_monthly_kwh': {
        'task': 'firestore_doc.tasks.total_kwh_test',
        'schedule': crontab(minute=20, hour=0, day_of_month='25'),# minute=0, hour=0, day_of_month=1
        'args':(),
    },
    # 每天確認當月電度有無高於限制 # 修改為每一小時
    'check_monthly_kwh': {
        'task': 'firestore_doc.tasks.mon_kwh_check',
        'schedule': crontab(minute=10, hour='*/3'),# minute=0, hour=0
        'args':(),
    },
    # always on 一值紀錄--> 每分鐘
       'task_always_mapping_86': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B1V_1_86',),
    },
    'task_always_mapping_87': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B1V_2_87',),
    },
    'task_always_mapping_88': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_1_88',),
    },
    'task_always_mapping_89': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_2_89',),
    },
    'task_always_mapping_90': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_3_90',),
    },
    'task_always_mapping_92': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_4_92',),
    },
    'task_always_mapping_84': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_4_84',),
    },
    'task_always_mapping_95': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_2_95',),
    },
    'task_always_mapping_91': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_3_91',),
    },
    'task_always_mapping_93': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_4_93',),
    },
    'task_always_mapping_82': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_3_82',),
    },
    'task_always_mapping_94': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_1_94',),
    },
    'task_always_mapping_30': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_4_30',),
    },
    'task_always_mapping_83': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_2_83',),
    },
    # 2024/6/1 加入
    'task_always_mapping_18': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B1V_1_18',),
    },
    'task_always_mapping_24': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B1V_2_24',),
    },
    'task_always_mapping_25': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B2V_1_25',),
    },
    'task_always_mapping_19': {
        'task': 'firestore_doc.tasks.update_records_always',
        'schedule': crontab(),
        'args':('B3V_2_19',),
    },
    # 每天推一次充電紀錄
    'check_daily_86': {
        'task': 'firestore_doc.tasks.update_daily_record', 
        'schedule': crontab(minute=0, hour=0),
        'args':('B1V_1_86',),
    },
    'check_daily_87': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B1V_2_87',),
    },
    'check_daily_88': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_1_88',),
    },
    'check_daily_89': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_2_89',),
    },
    'check_daily_90': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_3_90',),
    },
    'check_daily_92': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_4_92',),
    },
    'check_daily_84': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_4_84',),
    },
    'check_daily_95': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_2_95',),
    },
    'check_daily_91': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_3_91',),
    },
    'check_daily_93': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_4_93',),
    },
    'check_daily_82': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_3_82',),
    },
    'check_daily_94': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_1_94',),
    },
    'check_daily_30': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_4_30',),
    },
    'check_daily_83': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_2_83',),
    },
    # 2024/6/1 加入
    'check_daily_18': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B1V_1_18',),
    },
    'check_daily_24': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B1V_2_24',),
    },
    'check_daily_25': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B2V_1_25',),
    },
    'check_daily_19': {
        'task': 'firestore_doc.tasks.update_daily_record',
        'schedule': crontab(minute=0, hour=0),
        'args':('B3V_2_19',),
    },
    # 發送 email 警告 (電表連續失聯一小時)
    'check_hourly_email': {
        'task': 'firestore_doc.tasks.hour_check_email',
        'schedule': crontab(minute='20,50'),
        'args':(),
    },
    # 發送 email 警告 ( user 點數低於特定金額)
    'check_daily_charge': {
        'task': 'firestore_doc.tasks.check_charge_email',
        'schedule': crontab(minute=0, hour=0),
        'args':(),
    },
    # 把所有車的紀錄推到 GCS (always-on 自己會處理)
    'update_all_daily_record': {
        'task': 'firestore_doc.tasks.update_daily_record_all',
        'schedule': crontab(minute=0, hour=0),
        'args':(),
    },
}
# Celery Schedules - https://docs.celeryproject.org/en/stable/reference/celery.schedules.html

app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')