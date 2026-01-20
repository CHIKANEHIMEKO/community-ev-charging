from django.urls import path
from django.urls.conf import include
from . import views
urlpatterns = [
    path('', views.test, name="test"),
    path('sendmail', views.send_mail_to_all, name="sendmail"),
    path('record_start', views.start_firestore , name="RecordStart"),
    path('operate_cron', views.operate_cron , name="OperateCron"),
    path('record_end', views.end_firestore , name="RecordEnd"),
    path('price_status', views.price_status , name="SetPriceStatus"),
    path('delete_errMessage', views.delerrMessage , name="DelErrMessage"),  
    path('delete_Message', views.delMessage , name="DelMessage"),
    path('check_Auth', views.checkCar , name="checkAuth"),
    path('reload_Auth', views.reloadCar , name="reloadAuth"),
    path('set_Always', views.setAlways , name="setAlways"),
    #path('schedulemail/', views.schedule_mail, name="schedulemail"),
]
