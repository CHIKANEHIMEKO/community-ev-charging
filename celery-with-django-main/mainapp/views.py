from django.http.response import HttpResponse
from django.http import JsonResponse
from .tasks import test_func
from send_mail_app.tasks import send_mail_func
from firestore_doc.tasks import start_always, end_always, update_time_record, cronjob_operate, update_status, update_price_status, delete_errMessage, delete_Message, check_user_carID, reload_user_carID
from django_celery_beat.models import PeriodicTask, CrontabSchedule
import json

# Create your views here.
def test(request):
    return HttpResponse("Done")

def send_mail_to_all(request):

    response = HttpResponse("Done")
     # 添加CORS標頭
    response['Access-Control-Allow-Origin'] = '*'
    response['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response['Access-Control-Allow-Headers'] = 'Content-Type'
    response['Access-Control-Max-Age'] = '3600'

    if request.method == 'POST':
        payload = json.loads(request.body)
        item = payload['car_num']
        send_mail_func.delay(item)
        return response
    
    return HttpResponse("Wrong Request")
    

def schedule_mail(request):
    schedule, created = CrontabSchedule.objects.get_or_create(hour = 1, minute = 34)
    task = PeriodicTask.objects.create(crontab=schedule, name="schedule_mail_task_"+"5", task='send_mail_app.tasks.send_mail_func')#, args = json.dumps([[2,3]]))
    return HttpResponse("Done")


#  開啟/關閉 Always on
def setAlways(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        action = payload['action']
        #start_always, end_always
        if action == "activate":
            start_always.delay(car)
        elif action == "pause":
            end_always.delay(car)
        else:
            return HttpResponse("Wrong Request")
        return response
    return HttpResponse("Wrong Request")


#比對車位號碼及密碼
def checkCar(request):
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        password = payload['password']
        asyc_result = check_user_carID.delay(car, password)
        result = asyc_result.get()
        if result != "wrong!":
            response = JsonResponse({'approved': True, 'carID': result})
            return response
        else:
            response = JsonResponse({'approved': False, 'carID': "wrong!"}) 
            return response 
    return HttpResponse("Wrong Request")


#reload
def reloadCar(request):
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        asyc_result = reload_user_carID.delay(car)
        result = asyc_result.get()
        if result != "wrong!":
            response = JsonResponse({'approved': True, 'carID': result})
            return response
        else:
            response = JsonResponse({'approved': False, 'carID': "wrong!"}) 
            return response

#點選按鈕刪除 error 訊息
def delerrMessage(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        delete_errMessage.delay(car)
        return response
    
    return HttpResponse("Wrong Request")

#點選按鈕刪除通知
def delMessage(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        delete_Message.delay(car)
        return response
    
    return HttpResponse("Wrong Request")

# 紀錄開始時間
def start_firestore(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        update_time_record.delay(car, type='start')
        update_status.delay(car, type='start')
        return response
    
    return HttpResponse("Wrong Request")

# 點選按鈕即更改價位
def price_status(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        label = payload['label']
        update_price_status.delay(car, label)
        return response

    return HttpResponse("Wrong Request")


# 紀錄結束時間並且計算單次充電資訊 --> 推上 google 試算表
def end_firestore(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        car = payload['car_num']
        update_time_record.delay(car, type='end')
        update_status.delay(car, type='end')

        return response

    return HttpResponse("Wrong Request")


# 暫停/開啟排程任務
def operate_cron(request):
    response = HttpResponse("Done")
    if request.method == 'POST':
        payload = json.loads(request.body)
        action = payload['action']
        car = payload['car_num']
        cronjob_operate.delay(car, action)
        return response

    return HttpResponse("Wrong Request")
