import firebase_admin
from .talk_to_local import *
from firebase_admin import credentials
from firebase_admin import firestore
import time
import math
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import pandas as pd
project_id = 'thousandrivermoon-c9cc5'

if not firebase_admin._apps:
    #cred = credentials.Certificate('./thousandrivermoon-firebase.json')
    cred = credentials.Certificate('./firestore_doc/thousandrivermoon-firebase.json')
    default_app = firebase_admin.initialize_app(cred, {
  'projectId': project_id,
})

#db = firestore.client()
#car_collection = db.collection('thousand_river_moon')

# 從 userdata 裡面學找對應的 ID, URL
def match_id(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document("userdata")
    userdata = doc_ref.get().to_dict()
    ID = int(userdata[car]["ID"])
    IP = str(userdata[car]["IP"])
    db.close()
    userdata = None
    return ID, IP

# 取得最新一筆非 NaN kwh
def get_last_kwh(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict() 
    kwh = float(doc['kWh']['nonNaN'])
    db.close() 
    return kwh

# 從資料庫裡找出是否 always-on
def check_always(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict()
    db.close()
    return doc["always"]

# 修改 always-on 狀態
def set_always(car, cmd):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.update({"always": cmd})
    db.close()

# 比對 user 資料並回傳 carID
def check_carID(car, password):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document("userdata")
    userdata = doc_ref.get().to_dict()
    db.close()
    for ele in userdata:
        if (car == userdata[ele]["user"] ) and (password == userdata[ele]["password"]):
            return ele
    userdata = None
    return "wrong!"

# reload user 資料並回傳 carID
def reload_carID(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document("userdata")
    userdata = doc_ref.get().to_dict()
    db.close()
    for ele in userdata:
        if (car == userdata[ele]["user"]):
            return ele
    return "wrong!"

# 將跟地端 server 溝通的錯誤寫進 firestore
def write_err(car, error):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.update({"error": error})
    db.close()

# 將跟地端 server 溝通的錯誤寫進 firestore
def write_err_record(car, error):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    doc_ref = car_collection.document(car)
    # 確認現有紀錄
    doc_data = doc_ref.get().to_dict()
    record = doc_data.get('error_record', {})
    record_length = len(record)
    if record_length >= 50:
        # 超過 50筆記錄, 刪除最舊的一筆
        oldest_key = sorted(record.keys())[0]
        del record[oldest_key]
    record[now] = error
    # 更新 'record' 
    doc_ref.update({'error_record': record})   
    db.close()  

# 將錯誤寫進 firestore
def write_message(car, message):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.update({"message": message})
    db.close()

# 讀取單一數值的紀錄, 回傳時間, 數值 list
def read_record(car, title, start, end): # 應該使用起始時間, 結束時間來抓資料
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    list_value = []
    list_time =[]
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict()    
    tar = doc[title]['record']
    if not tar:
        return list_time, list_value
    tar_time = list(tar.keys())
    tar_value = list(tar.values())
    tar_time.append(start)
    tar_time.append(end)
    list_time = sorted(tar_time)
    e = list_time.index(end)
    s = list_time.index(start)
    list_time = list_time[s+1: e]
    db.close()
    for x in list_time :
        if x in tar_time:
            list_value.append(tar_value[tar_time.index(x)])
    tar_time = None
    tar_value = None 
    return list_time, list_value 

# 更新點數資料, 加值給 pyQt, 這裡是要計算扣點
def update_charge(car, charge):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.update({"charge": charge})
    db.close()

# 更新單次充電紀錄資料
def update_record(car, data):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    doc_ref = car_collection.document(car)
    record_data = {
        "開始日期": data[0],
        "進充時間": data[1],
        "結束充電時間": data[2],
        "起始電度": data[3], 
        "結束電度": data[4],
        "本次充電度數": data[5],
        "原始點數": data[6],
        "本次充電扣款點數": data[7],
        "扣款後點數": data[8]
    }
    # 確認現有紀錄
    doc_data = doc_ref.get().to_dict()
    record = doc_data.get('record', {})
    record_length = len(record)
    if record_length >= 10:
        # 超過 10筆記錄, 刪除最舊的一筆
        oldest_key = sorted(record.keys())[0]
        del record[oldest_key]
    record[now] = record_data
    # 更新 'record' 
    doc_ref.update({'record': record})
    db.close()


# 讀取目前狀態
def read_status(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict()  
    db.close()
    return doc["userCommand"]

# 讀取使用者指定電價
def read_price_status(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict()  
    db.close()
    return doc["userCommand2"]

# 更新使用者指定電價
def write_price_status(car, label):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car) 
    doc_ref.set({'userCommand2':label}, merge=True)
    db.close()

# 讀取目前點數
def read_charge(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict()  
    db.close()
    return float(doc["charge"])

# 更新電流資料
def update_current(now, car, current):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.set({'current':{'last': current}}, merge=True)
    doc_ref.set({'current':{'record':{now: current}}}, merge=True)
    db.close()

# 取得最起始數值 kwh
def get_first_kwh(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict() 
    db.close()
    kwh = float(doc['kWh']['first'])
    return kwh

# 更新電度資料 -> 修
def update_kWh(now, car, kWh):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    first = get_first_kwh(car)
    if first == 0 and kWh != 'NaN':
        doc_ref.set({'kWh':{'first': kWh}}, merge=True)
    doc_ref.set({'kWh':{'record':{now: kWh}}}, merge=True)
    if kWh != 'NaN':
        doc_ref.set({'kWh':{'nonNaN': kWh}}, merge=True)

    if first != 0 and kWh != 'NaN':
        update = round(kWh - first, 2)
        doc_ref.set({'kWh':{'last': update}}, merge=True)
    else:
        doc_ref.set({'kWh':{'last': '--'}}, merge=True)
    db.close()

# 結束充電時要把 first 改為 NaN  --> 修
def set_kWh_nan(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    last = get_last_kwh(car)
    doc_ref.set({'kWh':{'first': last}}, merge=True)
    doc_ref.set({'kWh':{'last': '--'}}, merge=True)
    db.close()

# 更新前一月總電度資料 # 修改
# last_m 格式為 %Y-%m, mon_kwh 為 list
def update_kWh_total(car_list, mon_kwh, last_m):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    year = last_m[0:4]
    mon = last_m[5:7]
    month_dic = {
        '01': 'jan',
        '02': 'feb',
        '03': 'mar',
        '04': 'apr',
        '05': 'may',
        '06': 'jun',
        '07': 'jul',
        '08': 'aug',
        '09': 'sep',
        '10': 'oct',
        '11': 'nov',
        '12': 'dec'
    }
    for i in range(len(car_list)):
        doc_ref = car_collection.document(car_list[i])
        doc_ref.set({'total_kwh':{year:{month_dic[mon] : mon_kwh[i]}}}, merge=True)
    db.close()


# 更新電壓資料
def update_voltage(now, car, voltage):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.set({'voltage':{'record':{now: voltage}}}, merge=True)
    doc_ref.set({'voltage':{'last': voltage}}, merge=True)
    db.close()

# 讀取三段式電價時段規則
#week = [1,2,3,4,5]
#summer = [6,7,8,9]

def read_rule():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('Rule')
    rule = doc_ref.get().to_dict() 
    db.close()   
    return rule 

def check_time(time, t):
    for ele in time:
        start = int(ele[0:2])
        end = int(ele[3:5])
        if t >= start and t < end:
            return True
    else:
        return False
    
# 電價: 尖峰時間以外 / 僅離峰時間 / 直接進充
def check_low(): # 僅離峰時間
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    y = int(now[0:4])
    m = int(now[5:7])
    d = int(now[8:10])
    h = int(now[11:13])
    today = datetime(y, m, d)
    w = today.weekday() + 1 
    rule =read_rule()
    summer = rule['period']['summer']
    week = rule['period']['week']
    
    if w in week and ((str(m) + '/' + str(d)) not in rule['free_date']):
        if m in summer:
            L = rule['Mon_Fri']['Summer']['Low']
            if 'price' in L.keys(): 
                return check_time(L['time'], h)
        else:
            L = rule['Mon_Fri']['Winter']['Low']
            if 'price' in L.keys(): 
                return check_time(L['time'], h) 
    else:
        if m in summer:
            L = rule['Weekend']['Summer']['Low']
            if 'price' in L.keys(): 
                return check_time(L['time'], h) 
        else:
            L = rule['Weekend']['Winter']['Low']
            if 'price' in L.keys(): 
                return check_time(L['time'], h) 


def check_in_high(): # 尖峰時間
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    y = int(now[0:4])
    m = int(now[5:7])
    d = int(now[8:10])
    h = int(now[11:13])
    today = datetime(y, m, d)
    w = today.weekday() + 1 
    rule =read_rule()
    summer = rule['period']['summer']
    week = rule['period']['week']
    
    if w in week and ((str(m) + '/' + str(d)) not in rule['free_date']):
        if m in summer:
            H = rule['Mon_Fri']['Summer']['High']
            if 'price' in H.keys(): 
                return check_time(H['time'], h) 
        else:
            H = rule['Mon_Fri']['Winter']['High']
            if 'price' in H.keys(): 
                return check_time(H['time'], h) 
    else:
        if m in summer:
            H = rule['Weekend']['Summer']['High']
            if 'price' in H.keys(): 
                return check_time(H['time'], h) 
        else:
            H = rule['Weekend']['Winter']['High']
            if 'price' in H.keys(): 
                return check_time(H['time'], h) 


def check_date(m, d, w, h):
    rule =read_rule()
    summer = rule['period']['summer']
    week = rule['period']['week']
    if w in week and ((str(m) + '/' + str(d)) not in rule['free_date']): #free_date 處理
        # do
        if m in summer:  
            H = rule['Mon_Fri']['Summer']['High'] #check hour
            M = rule['Mon_Fri']['Summer']['Mid']
            L = rule['Mon_Fri']['Summer']['Low']

            if 'price' in H.keys():
                if (check_time(H['time'], h)):
                    return float(H['price'])
            if 'price' in M.keys():
                if (check_time(M['time'], h)):
                    return float(M['price'])
            if 'price' in L.keys(): 
                if (check_time(L['time'], h)):
                    return float(L['price'])      
        else:
            H = rule['Mon_Fri']['Winter']['High'] #check hour
            M = rule['Mon_Fri']['Winter']['Mid']
            L = rule['Mon_Fri']['Winter']['Low']

            if 'price' in H.keys():
                if (check_time(H['time'], h)):
                    return float(H['price'])
            if 'price' in M.keys():
                if (check_time(M['time'], h)):
                    return float(M['price'])
            if 'price' in L.keys(): 
                if (check_time(L['time'], h)):
                    return float(L['price'])   
    else:
        if m in summer: 
            H = rule['Weekend']['Summer']['High'] #check hour
            M = rule['Weekend']['Summer']['Mid']
            L = rule['Weekend']['Summer']['Low']

            if 'price' in H.keys():
                if (check_time(H['time'], h)):
                    return float(H['price'])
            if 'price' in M.keys():
                if (check_time(M['time'], h)):
                    return float(M['price'])
            if 'price' in L.keys(): 
                if (check_time(L['time'], h)):
                    return float(L['price'])   
        else:
            H = rule['Weekend']['Winter']['High'] #check hour
            M = rule['Weekend']['Winter']['Mid']
            L = rule['Weekend']['Winter']['Low']

            if 'price' in H.keys():
                if (check_time(H['time'], h)):
                    return float(H['price'])
            if 'price' in M.keys():
                if (check_time(M['time'], h)):
                    return float(M['price'])
            if 'price' in L.keys(): 
                if (check_time(L['time'], h)):
                    return float(L['price'])   

# 將每一筆紀錄的時間比對三段電價, 並且回傳對應收費金額 (回傳為每一筆紀錄的電價 list)
def check_price(list_time, personal_add_price): # 如果 超過到了 limit 的時間 --> price + add_price # here
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    price_ref = car_collection.document('Public_add_price')
    public_add_price = float(price_ref.get().to_dict()['add_price'])
    price_list = []
    rule =read_rule()
    limit_price = float(rule['add_price'])
    limit_time = rule['limit']['time']
    db.close() 
    for time in list_time:
        temp = 0
        if limit_time != 'NaN':
            timestamp1 = datetime.strptime(time, "%Y-%m-%d-%H:%M:%S")
            timestamp2 = datetime.strptime(limit_time, "%Y-%m-%d-%H:%M:%S")
            if  timestamp1 > timestamp2:
                temp = personal_add_price + limit_price
            else:
                temp = personal_add_price
        y = int(time[0:4])
        m = int(time[5:7])
        d = int(time[8:10])
        h = int(time[11:13])
        today = datetime(y, m, d)
        w = today.weekday() + 1 
        p = check_date(m, d, w, h)
        p = round(( p + temp + public_add_price), 4) # 加入個人化價格
        price_list.append(p)
    rule = None
    limit_price = None
    limit_time = None
    public_add_price = None
    return price_list


# 取得昨天紀錄最後一筆 kwh
def get_yesterday(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_data = doc_ref.get().to_dict()
    record = doc_data.get('record', {})
    record_length = len(record)
    # 最新的一筆
    if record_length > 0:
        newest_key = sorted(record.keys())[-1]
        last = record[newest_key]['結束電度']
        db.close() 
        return last
    else:
        db.close()  
        return "None"

# 計算金額(kwh*電價)
def calculate_price(car, start, price_list, list_kWh):
    record = [0]
    for i in range(len(price_list)):
        if i !=0 and price_list[i]!= price_list[i-1]:
            record.append(i)
    record.append(len(price_list)-1)  
    # 確認是否有 NaN 有的話要填起來
    for n in record:
        if list_kWh[n] == 'NaN':
            k = 1
            while True:
                if n-k <= 0 or n+k >= len(list_kWh):
                    for i in range(n, -1, -1):
                        if list_kWh[i] != 'NaN':
                            list_kWh[n] = list_kWh[i] 
                            break
                    # 當天第一筆是 NaN
                    if list_kWh[n] == 'NaN' and n == 0 and start[11:16]=="00:00":
                        last = get_yesterday(car)
                        if last != "None":
                            list_kWh[n] = last
                        else:
                            list_kWh[n] = get_first_kwh(car)
                    # 直接 assign 第一筆非 NaN 紀錄
                    elif list_kWh[n] == 'NaN' and n == 0:
                        list_kWh[n] = get_first_kwh(car)
                    # 直接 assign 最後一筆非 NaN 紀錄
                    elif list_kWh[n] == 'NaN':
                        list_kWh[n] = get_last_kwh(car)
                    break
                    
                elif list_kWh[n-k] !='NaN' and list_kWh[n+k] !='NaN':
                    list_kWh[n] =(float(list_kWh[n-k]) + float(list_kWh[n-k]))/2 
                    break                      
                k = k+1
                # 注意: 如果超出前後範圍, 看要怎麼計算 (回去找前一小時的資料?)

    if len(record)==2:
        return  math.ceil((list_kWh[-1]-list_kWh[0])*price_list[0]), list_kWh[0], list_kWh[-1]
    else:
        out = []
        for i in range(1, len(record)):
            out.append((list_kWh[record[i]]-list_kWh[record[i-1]])*(price_list[record[i-1]])) 
            price = math.ceil(float(sum(out)))
        return price, list_kWh[0], list_kWh[-1]

# update all data
# data = [kwh.registers, volt.registers, current.registers] # [200, 0]
def update_all(car, data):
    if data == 'NaN':
        kwh = 'NaN'
        voltage = 'NaN'
        current =  'NaN'
    elif isinstance(data, str):
        write_err_record(car, data)
        kwh = 'NaN'
        voltage = 'NaN'
        current =  'NaN'
    else:
        kwh = round(calculate_total_energy(data[0]),4)
        voltage = round(calculate_total_voltage(data[1]),4)
        current = round(calculate_total_current(data[2]),4)
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    update_kWh(now, car, kwh)
    update_voltage(now, car, voltage)
    update_current(now, car, current)
    
# 更新開始充電/結束充電時間 
def update_time(car, type):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    doc_ref = car_collection.document(car)
    if type == 'start':
        # get gateway data --> 不是在這邊
        doc_ref.set({'time_record':{'start': now }}, merge=True)
    elif type == 'end':
        # get gateway data
        doc_ref.set({'time_record':{'end': now }}, merge=True)
    db.close() 

# 把 userCommand 改成 off
def end_userCommand(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.set({'userCommand': 'off'}, merge=True)
    db.close() 

# 把 userCommand 改成 on
def start_userCommand(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc_ref.set({'userCommand': 'on'}, merge=True)
    db.close() 

# 電價: 尖峰時間以外 / 僅離峰時間 / 直接進充
# 計算單筆充電詳細資料 
# titles = ['開始日期','進充時間','結束充電時間','起始電度','結束電度','本次充電度數','原始點數','本次充電扣款點數', '扣款後點數']
def update_one(car, check = False):  # 如果有 NaN --> 改計算
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    status = read_price_status(car)
    doc = doc_ref.get().to_dict()  
    start = str(doc['time_record']['start'])
    if check != True:
        end = str(doc['time_record']['end'])
    else:
        end = time.strftime("%Y-%m-%d-%H:%M:%S")
    # 加入個人化價格
    personal_add_price = float(doc['add_price'])
    list_time, list_value  = read_record(car, 'kWh', start, end) 
    if len(list_time) <= 1:
        return 'No_data'
    price_list = check_price(list_time, personal_add_price)
    task_price, kwh_s, kwh_e =  calculate_price(car, start, price_list, list_value)  # 回傳本次充電價錢
    charge = read_charge(car)
    db.close() 

    # 確認充電度數是否超過 999萬
    if list_value[-1] != 'NaN' and list_value[0] != 'NaN': kwh = str(round((float(list_value[-1])- float(list_value[0])),2)) 
    else: kwh = str(round((float(kwh_s)- float(kwh_e)),2)) 

    if float(kwh) < 0:
        kwh = str(round(((9999999.99 - float(list_value[-1])) + (float(list_value[0]))),2)) 
        
    if status == '直接進充':
        data = [str(list_time[0][0:10]),str(start),str(end), str(round(float(kwh_s),2)),  str(round(float(kwh_e), 2)) , kwh, str(int(charge)), str(math.ceil(task_price)) , str(charge - math.ceil(task_price))]
    else:
        data = [str(list_time[0][0:10]),str(list_time[0]),str(list_time[-1]), str(round(float(kwh_s),2)),  str(round(float(kwh_e), 2)), kwh,  str(int(charge)), str(math.ceil(task_price)), str(charge - math.ceil(task_price))]
    
    if check != True:
        update_charge(car, charge-task_price)
    return data
# round(float(sum(out)), 4)

# 確認最後五次電流是否 <1
def check_current(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict() 
    end = time.strftime("%Y-%m-%d-%H:%M:%S")
    start = str(doc['time_record']['start'])
    list_time, list_value  = read_record(car, 'current', start, end)
    db.close() 
    if len(list_value) < 5 :
        return 'not yet'
    else:
        for i in range(-1, -6, -1): #-6
            if (not isinstance(list_value[i], str) and list_value[i] >=1) or (isinstance(list_value[i], str) and list_value[i]== 'NaN'):
                return 'not yet'
        return 'stop'

def check_points(car):
    data = update_one(car, True)
    if data == 'No_data':
        return "something is wrong!"
    if float(data[8]) <= 0:
        return 'stop'
    else:
        return 'not yet'
    
# 讀取規則, 超過電度 --> 加錢
def read_limit():
    rule= read_rule()
    limit= float(rule['limit']['limit'])
    price= float(rule['limit']['add_price'])
    return limit, price

# 更改 add_price (如果當月超過指定度數)
def update_limit(price):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('Rule')
    doc_ref.set({'add_price':price}, merge=True)
    db.close() 

# 紀錄時間 (如果當月超過指定度數)
def update_limit_time():
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('Rule')
    rule = doc_ref.get().to_dict()  
    time_limit = rule['limit']['time']

    # 獲取當前時間
    current_time = datetime.now()

    # 計算日期範圍
    if current_time.day >= 25:
        this_month_25 = datetime(current_time.year, current_time.month, 25)
        next_month_25 = this_month_25 + relativedelta(months=1)
    else:
        if current_time.month == 1:
            this_month_25 = datetime(current_time.year - 1, 12, 25)
        else:
            this_month_25 = datetime(current_time.year, current_time.month - 1, 25)
        next_month_25 = datetime(current_time.year, current_time.month, 25)

    # 將日期範圍轉換為字符串格式
    this_month_25 = this_month_25.strftime("%Y-%m-%d-%H:%M:%S")
    next_month_25 = next_month_25.strftime("%Y-%m-%d-%H:%M:%S") 

    # 檢查 time_limit 是否在範圍內
    if time_limit == "NaN" or not (this_month_25 <= time_limit < next_month_25):
        doc_ref.set({'limit': {'time': now}}, merge=True)
    rule = None
    db.close()

# 紀錄當月電度
def update_total_kwh(kwh):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('Rule')
    doc_ref.set({'total_kwh_now': kwh}, merge=True)
    db.close() 

# 刪除時間紀錄 (每月更新)
def delete_limit_time():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('Rule')
    doc_ref.set({'limit':{'time': "NaN"}}, merge=True)
    db.close() 

# 確認是否有 NaN for 一小時
def check_NaN():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    output = []
    docs = car_collection.stream()
    for doc in docs:
        #print(f"{doc.id} => {doc.to_dict()}")
        if 'charge' in doc.to_dict().keys():
            check_list = doc.to_dict()['kWh']['record']
            start = doc.to_dict()['time_record']['start']
            end = time.strftime("%Y-%m-%d-%H:%M:%S")
            list_time, list_value  = read_record(doc.id, 'kWh', start, end)
            if len(list_value)< 60:
                continue
            if list_value[-60:].count('NaN') == 60:
                output.append(doc.id)
    db.close()     
    return output

# 確認 charge 是否低於 limit
def check_charge():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    output = []
    docs = car_collection.stream()
    charge_ref = car_collection.document('Charge_limit')
    charge_limit = float(charge_ref.get().to_dict()['limit'])
    for doc in docs:
        #print(f"{doc.id} => {doc.to_dict()}")
        if 'charge' in doc.to_dict().keys():
            charge = float(doc.to_dict()['charge'])
            if charge <= charge_limit:
                output.append(doc.id)
    db.close()    
    return output, charge_limit
            
# 確認 email
def get_email():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    emails =[]
    doc_ref = car_collection.document('email')
    doc = doc_ref.get().to_dict()
    for key in doc['alarm']:
        emails.append( doc['alarm'][key])
    db.close()    
    return emails

# 確認對應使用者的 email
def get_user_email(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('userdata')
    doc = doc_ref.get().to_dict()
    db.close()   
    if 'email' in doc[car]:
        return  doc[car]['email']
    else:
        return 'NaN'
    
# 確認對應使用者的 userID
def get_user_ID(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document('userdata')
    doc = doc_ref.get().to_dict()
    db.close() 
    return  doc[car]['user']

# 更新單個車位的資料到當月的檔案中
def car_data_storage(car):
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    doc_ref = car_collection.document(car)
    doc = doc_ref.get().to_dict() 
    start = str(doc['time_record']['start'])
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    list_time_kwh, list_kwh = read_record(car, 'kWh', start, now)
    list_time_voltage, list_voltage = read_record(car, 'voltage', start, now)
    list_time_current, list_current = read_record(car, 'current', start, now)
    
    # 資料轉為 df
    df_kwh = pd.DataFrame({'time': list_time_kwh, 'kwh': list_kwh})
    df_voltage = pd.DataFrame({'time': list_time_voltage, 'voltage': list_voltage})
    df_current = pd.DataFrame({'time': list_time_current, 'current': list_current})
    # 使用 merge 函數進行左外部合併，以 time 欄位為主鍵
    df_merged = pd.merge(df_kwh, df_voltage, on='time', how='outer')
    df_merged = pd.merge(df_merged, df_current, on='time', how='outer')

    # 將 NaN 填充為 'NaN'
    df_merged.fillna('NaN', inplace=True)
    # 将 DataFrame 的所有值转换为字符串
    df_merged = df_merged.astype(str)

    # 清空 firestore data
    doc_ref.set({'kWh':{'record': None}}, merge=True)
    doc_ref.set({'voltage':{'record': None}}, merge=True)
    doc_ref.set({'current':{'record': None}}, merge=True)
    db.close() 
    doc = None
    list_time_kwh = None
    list_kwh = None
    list_time_voltage = None 
    list_voltage = None
    list_time_current = None
    list_current = None
    return df_merged

# 取得所有車子清單
def check_car_list():
    db = firestore.client()
    car_collection = db.collection('thousand_river_moon')
    output = []
    docs = car_collection.stream()
    for doc in docs:
        if 'charge' in doc.to_dict().keys() and doc.id !='B3_34' :
            output.append(doc.id)
    db.close()     
    return output