from celery import shared_task
from .firestore_crud import *
from .talk_to_local import *
from .google_document import *
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django_celery_project import settings
from django_celery_beat.models import PeriodicTask


'''
task_parking_mapping:{
    'B3_34': 'update_firestore_record_1',
    'B3_35': 'update_firestore_record_2'
}
'''
# 確認是否最後五次的電流紀錄 <1, if so 停止本次充電排程
@shared_task
def check_current_status(car):
    current_status = check_current(car)
    if current_status == 'stop':
        # 暫停紀錄 pause cronjob
        cronjob_operate(car, 'pause')
        # 更改 on --> off
        end_userCommand(car)
        # 紀錄停止時間以及上傳單次充電紀錄
        update_time_record(car,'end', "沒有通電已 5分鐘, 停止本次充電")
        return 'stop'

# 若點 always-on --> start
@shared_task
def start_always(car):
    set_always(car, 'on')
    cronjob_operate_always(car, 'activate') 
    update_time(car, 'start')
    #update_time(car, 'end')

# always-on 關掉
@shared_task
def end_always(car):
    set_always(car, 'off')
    cronjob_operate_always(car, 'pause') 
    update_time(car,'end')
    update_time_record(car,'end')
    set_kWh_nan(car)
 

# 若點 always-on --> 每分鐘紀錄
@shared_task
def update_records_always(car):
    if check_always(car)  == 'on':
        ID, IP = match_id(car)
        if check_local(ID, IP)== False:
            change_local(1, ID, IP)
        data, condition = get_local(ID, IP)
        if condition == True: 
            update_all(car, data)
        elif condition == False: # 改為特定時間還是連不到的話, 再發通知
            write_err_record(car, data) 
            # 修改為 NaN
            data = 'NaN'
            update_all(car, data)

            # 暫停紀錄 pause cronjob 
            #cronjob_operate_always(car, 'pause') 
            # 更改 on --> off
            #set_always(car, 'off')
            # 紀錄停止時間以及上傳單次充電紀錄
            #update_time_record(car,'end',"電錶失去訊號")

# 每天記錄一次 (for always-on)
@shared_task
def update_daily_record(car):
    set_always(car, 'off')
    update_time(car,'end')
    update_doc(car)
    # 把資料推到 GCS 並清除
    time.sleep(1)
    write_to_storage(car_data_storage(car), car)
    set_kWh_nan(car)
    update_time(car,'start')
    set_always(car, 'on')

# 每天記錄一次, 固定在 00:00 處理 (for 一般使用)
@shared_task
def update_daily_record_all():
    # 所有的車位
    car_list = check_car_list()
    for car in car_list:
        if check_always(car)  == 'on':
            continue

        elif read_status(car) == 'on' and check_always(car)  == 'off':
            # 重設起始/開始時間, 並且將電表設為 on/off (但是電表還是持續開著)
            update_time(car,'end')
            update_status(car, 'end')
            update_doc(car)
            write_to_storage(car_data_storage(car), car)
            set_kWh_nan(car)
            update_time(car,'start')
            update_status(car, 'start')

        elif read_status(car) == 'off' and check_always(car)  == 'off':
            write_to_storage(car_data_storage(car), car)


@shared_task 
def cronjob_operate_always(car, action):
    task_always_mapping = { # 改成一直紀錄
        # 自訂 list
        'B1V_1_86': 'task_always_mapping_86',
        'B1V_2_87': 'task_always_mapping_87',
        'B2V_1_88': 'task_always_mapping_88',
        'B3V_4_84': 'task_always_mapping_84',
        'B2V_2_89': 'task_always_mapping_89',
        'B3V_2_95': 'task_always_mapping_95',
        'B2V_3_90': 'task_always_mapping_90',
        'B3V_3_91': 'task_always_mapping_91',
        'B2V_4_92': 'task_always_mapping_92',
        'B3V_4_93': 'task_always_mapping_93',
        'B2V_3_82': 'task_always_mapping_82',
        'B3V_1_94': 'task_always_mapping_94',
        'B3V_4_30': 'task_always_mapping_30',
        'B3V_2_83': 'task_always_mapping_83',    
        # 2024/6/1 加入
        'B1V_1_18': 'task_always_mapping_18',
        'B1V_2_24': 'task_always_mapping_24',
        'B2V_1_25': 'task_always_mapping_25',
        'B3V_2_19': 'task_always_mapping_19',   
    }
    
    check_daily = { # 改成每天計算
        'B1V_1_86': 'check_daily_86',
        'B1V_2_87': 'check_daily_87',
        'B2V_1_88': 'check_daily_88',
        'B3V_4_84': 'check_daily_84',
        'B2V_2_89': 'check_daily_89',
        'B3V_2_95': 'check_daily_95',
        'B2V_3_90': 'check_daily_90',
        'B3V_3_91': 'check_daily_91',
        'B2V_4_92': 'check_daily_92',
        'B3V_4_93': 'check_daily_93',
        'B2V_3_82': 'check_daily_82',
        'B3V_1_94': 'check_daily_94',
        'B3V_4_30': 'check_daily_30',
        'B3V_2_83': 'check_daily_83',          
        # 2024/6/1 加入
        'B1V_1_18': 'check_daily_18',
        'B1V_2_24': 'check_daily_24',
        'B2V_1_25': 'check_daily_25',
        'B3V_2_19': 'check_daily_19',   
    }

    check_half_hour = {
        'B1V_1_86': 'check_half_hour_86',
        'B1V_2_87': 'check_half_hour_87',
        'B2V_1_88': 'check_half_hour_88',
        'B3V_4_84': 'check_half_hour_84',
        'B2V_2_89': 'check_half_hour_89',
        'B3V_2_95': 'check_half_hour_95',
        'B2V_3_90': 'check_half_hour_90',
        'B3V_3_91': 'check_half_hour_91',
        'B2V_4_92': 'check_half_hour_92',
        'B3V_4_93': 'check_half_hour_93',
        'B2V_3_82': 'check_half_hour_82',
        'B3V_1_94': 'check_half_hour_94',
        'B3V_4_30': 'check_half_hour_30',
        'B3V_2_83': 'check_half_hour_83',       
        # 2024/6/1 加入
        'B1V_1_18': 'check_half_hour_18',
        'B1V_2_24': 'check_half_hour_24',
        'B2V_1_25': 'check_half_hour_25',
        'B3V_2_19': 'check_half_hour_19',      
    }

    if action == 'pause':
        periodic_task1 = PeriodicTask.objects.get(name= task_always_mapping[car])
        periodic_task2 = PeriodicTask.objects.get(name= check_daily[car])
        periodic_task3 = PeriodicTask.objects.get(name= check_half_hour[car])
        periodic_task3.enabled = False
        periodic_task3.save()
        periodic_task2.enabled = False
        periodic_task2.save()
        periodic_task1.enabled = False
        periodic_task1.save()

    elif action == 'activate':
        periodic_task1 = PeriodicTask.objects.get(name= task_always_mapping[car])
        periodic_task2 = PeriodicTask.objects.get(name= check_daily[car])
        periodic_task3 = PeriodicTask.objects.get(name= check_half_hour[car])
        periodic_task3.enabled = True
        periodic_task3.save()
        periodic_task2.enabled = True
        periodic_task2.save()
        periodic_task1.enabled = True
        periodic_task1.save()



# on 以及 電價時段
# 電價: 尖峰時間以外 / 僅離峰時間 / 直接進充
@shared_task
def update_records(car):
    #print(car)
    status = read_status(car)
    price_status = read_price_status(car)
    ID, IP = match_id(car)
    # other data
    if check_always(car)  == 'on':
        return
    # get gateway data
    if status == 'on' and price_status == '直接進充':
        # data = [kwh.registers, volt.registers, current.registers]
        # condiciton --> 送 req 到地端 server 的狀況
        data, condition = get_local(ID, IP)
        # 確認電流是否 5次 < 0
        outcome = check_current_status(car)
        if condition == True and outcome != 'stop': 
            update_all(car, data)
        # 需確認如果無法跟地端 server 溝通是否需繼續充電 --> 應該先停?
        elif condition == False and outcome != 'stop':
            write_err_record(car, data) 
            # 修改為 NaN
            data = 'NaN'
            update_all(car, data)


    elif status == 'on' and price_status == '僅離峰時間':
        if not check_low():
            change_local(0, ID, IP)
            return
        if check_local(ID, IP)== False:
            change_local(1, ID, IP)
        # data = [kwh.registers, volt.registers, current.registers]
        data, condition = get_local(ID, IP)
        # 確認電流是否 5次 < 0
        if condition == True and check_current_status(car) != 'stop': 
            update_all(car, data)
        # 需確認如果無法跟地端 server 溝通是否需繼續充電 --> 應該先停?
        elif condition == False and outcome != 'stop':
            write_err_record(car, data)   
            # 修改為 NaN
            data = 'NaN'
            update_all(car, data)


    elif status == 'on' and price_status == '尖峰時間以外':
        if check_in_high():
            change_local(0, ID, IP)
            return
        if check_local(ID, IP)== False:
            change_local(1, ID, IP)
        # data = [kwh.registers, volt.registers, current.registers]
        data, condition = get_local(ID, IP)
        # 確認電流是否 5次 < 0
        if condition == True and check_current_status(car) != 'stop': 
            update_all(car, data)
        # 需確認如果無法跟地端 server 溝通是否需繼續充電 --> 應該先停?
        elif condition == False and outcome != 'stop':
            write_err_record(car, data)
            # 修改為 NaN
            data = 'NaN'
            update_all(car, data)
 
            # 暫停紀錄 pause cronjob
            #cronjob_operate(car, 'pause')
            # 更改 on --> off
            #end_userCommand(car)
            # 紀錄停止時間以及上傳單次充電紀錄
            #update_time_record(car,'end',"電錶失去訊號")

# 半小時確認一次剩餘點數的任務
@shared_task
def check_points_halfhour(car):
    if check_points(car) =='stop':                
        # 暫停紀錄 pause cronjob
        # 這裡修改為
        if check_always(car)  == 'on':
            set_always(car, 'off')
            cronjob_operate_always(car, 'pause') 
        else:
            cronjob_operate(car, 'pause')
            # 更改 on --> off
            end_userCommand(car)
            # 紀錄停止時間以及上傳單次充電紀錄
        update_time_record(car,'end',"點數低於 0 點, 已暫停充電")
        set_kWh_nan(car)




@shared_task
def cronjob_operate(car, action):
    task_parking_mapping = {
        # 自訂 list
        'B1V_1_86': 'update_firestore_record_86',
        'B1V_2_87': 'update_firestore_record_87',
        'B2V_1_88': 'update_firestore_record_88',
        'B3V_4_84': 'update_firestore_record_84',
        'B2V_2_89': 'update_firestore_record_89',
        'B3V_2_95': 'update_firestore_record_95',
        'B2V_3_90': 'update_firestore_record_90',
        'B3V_3_91': 'update_firestore_record_91',
        'B2V_4_92': 'update_firestore_record_92',
        'B3V_4_93': 'update_firestore_record_93',
        'B2V_3_82': 'update_firestore_record_82',
        'B3V_1_94': 'update_firestore_record_94',
        'B3V_4_30': 'update_firestore_record_30',
        'B3V_2_83': 'update_firestore_record_83',
        # 2024/6/1 加入
        'B1V_1_18': 'update_firestore_record_18',
        'B1V_2_24': 'update_firestore_record_24',
        'B2V_1_25': 'update_firestore_record_25',
        'B3V_2_19': 'update_firestore_record_19',    
    }
    
    check_half_hour = {
        'B1V_1_86': 'check_half_hour_86',
        'B1V_2_87': 'check_half_hour_87',
        'B2V_1_88': 'check_half_hour_88',
        'B3V_4_84': 'check_half_hour_84',
        'B2V_2_89': 'check_half_hour_89',
        'B3V_2_95': 'check_half_hour_95',
        'B2V_3_90': 'check_half_hour_90',
        'B3V_3_91': 'check_half_hour_91',
        'B2V_4_92': 'check_half_hour_92',
        'B3V_4_93': 'check_half_hour_93',
        'B2V_3_82': 'check_half_hour_82',
        'B3V_1_94': 'check_half_hour_94',
        'B3V_4_30': 'check_half_hour_30',
        'B3V_2_83': 'check_half_hour_83',     
        # 2024/6/1 加入
        'B1V_1_18': 'check_half_hour_18',
        'B1V_2_24': 'check_half_hour_24',
        'B2V_1_25': 'check_half_hour_25',
        'B3V_2_19': 'check_half_hour_19',      
    }
    
    if action == 'pause':
        periodic_task1 = PeriodicTask.objects.get(name= task_parking_mapping[car])
        periodic_task2 = PeriodicTask.objects.get(name= check_half_hour[car])
        periodic_task2.enabled = False
        periodic_task2.save()
        periodic_task1.enabled = False
        periodic_task1.save()

    elif action == 'activate':
        periodic_task1 = PeriodicTask.objects.get(name= task_parking_mapping[car])
        periodic_task2 = PeriodicTask.objects.get(name= check_half_hour[car])
        periodic_task2.enabled = True
        periodic_task2.save()
        periodic_task1.enabled = True
        periodic_task1.save()


# 點選按鈕刪除 error 訊息
@shared_task
def delete_errMessage(car, error=''):
    write_err(car, error)

# 點選按鈕刪除通知
@shared_task
def delete_Message(car, message=''):
    write_message(car, message)

# 按按鈕 trigger 開始充電/結束充電時間
@shared_task
def update_time_record(car, type, message ="已停止充電"): #HERE
    update_time(car, type)
    price_status = read_price_status(car)

    ID, IP = match_id(car)
    if type == 'start' and price_status == '直接進充':
        change_local(1, ID, IP)
    elif type == 'end':
        change_local(0, ID, IP)
        write_message(car, message)
        update_doc(car)
        set_kWh_nan(car)

# 將電表狀態改為 on/off
@shared_task
def update_status(car, type):
    if type == 'start':    
        start_userCommand(car)
    if type == 'end':    
        end_userCommand(car)

# 修改電價
@shared_task
def update_price_status(car, label):
    write_price_status(car, label)

# 輸入車位密碼,回傳 carID
@shared_task()
def check_user_carID(car, password):
    return check_carID(car, password)

# 輸入車位密碼,回傳 carID
@shared_task()
def reload_user_carID(car):
    return reload_carID(car)
    
# update 單次充電紀錄 to sheets and firestores
@shared_task
def update_doc(car):
    # on --> api --> record time -->off -->record time --> calculate price --> update doc 
    # data = ['8/5','3','5','7','9','5','7','9','1']
    # also update to firestore 單次充電紀錄
    data = update_one(car)
    if data != 'No_data':
        sh_update_values(car, data)
        update_record(car, data)

# 計算前一月總充電電度
@shared_task
def total_kwh_test():
    titles = get_all_sheets()
    # 從 google sheet 計算前一月總電度
    last_m, mon_kwh = cal_kwh_month(titles)
    # 寫進 firestore, mon_kwh 是 list
    update_kWh_total(titles, mon_kwh, last_m)
    # 刪除 rule 時間紀錄 (每月更新) #待確認
    delete_limit_time()

# 計算目前總充電電度有無超過規定
@shared_task
def mon_kwh_check():
    limit, price = read_limit()
    # 從 google sheet 計算當月全部車子總電度
    mon_kwh = check_total_kwh()
    update_total_kwh(mon_kwh)
    # 設定邏輯
    if mon_kwh > limit:
        update_limit(price)
        update_limit_time() 
    else:
        update_limit(0)

# 計算是否有連續一小時有 NaN 
@shared_task
def hour_check_email():
    check_list = check_NaN()
    email_list = get_email()
    userID = []
    # 取得戶號以及發送訊息到 UI
    if len(check_list) >0:
        for car in check_list:
            write_err(car, '電表已失聯一小時，請洽管理室及確認愛車充電狀態。')
            userID.append(get_user_ID(car))
    if len(check_list) >0 and len(email_list) >0:
        check_string = ', '.join(userID)
        mail_subject = "千江月社區電表異常警告"
        message = "已失聯一小時之電表為: " + check_string 
        send_mail(
            subject = mail_subject,
            message=message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=email_list,
            fail_silently=False,
        )
    # 寄給 user
    """
    if len(check_list) >0:
        user_email = []
        mail_subject = "千江月社區電表異常警告"
        message = "電表已失聯一小時，請洽管理室及確認愛車充電狀態。"
        for car in check_list:
            if get_user_email(car) != 'NaN':
                user_email.append(get_user_email(car))
        if len(user_email)>0:
            send_mail(
                subject = mail_subject,
                message=message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=user_email,
                fail_silently=False,
            )
    """
    return "Done"

# 確認是否有低於標準金額的 user --> 寄信通知 
@shared_task
def check_charge_email():
    check_list, charge_limit = check_charge()
    # 取得戶號/email
    email_list = get_email()
    userID = []
    if len(check_list) >0:
        for car in check_list:
            userID.append(get_user_ID(car))
    # 寄給管理室
    if len(check_list) >0 and len(email_list) >0:
        check_string = ', '.join(userID)
        mail_subject = "千江月社區電表餘額不足用戶清單"
        message = "以下用戶點數餘額已低於 " + str(int(charge_limit)) + " 點: \n" + check_string
        send_mail(
            subject = mail_subject,
            message=message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=email_list,
            fail_silently=False,
        )
    # 寄給 user
    if len(check_list) >0:
        user_email = []
        mail_subject = "千江月社區電表餘額不足"
        message = "您的點數餘額已低於 " + str(int(charge_limit)) + " 點，提醒您至管理室儲值，謝謝。"
        for car in check_list:
            write_message(car, message)
            if get_user_email(car) != 'NaN':
                user_email.append(get_user_email(car))
        if len(user_email)>0:
            send_mail(
                subject = mail_subject,
                message=message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=user_email,
                fail_silently=False,
            )
    return "Done"