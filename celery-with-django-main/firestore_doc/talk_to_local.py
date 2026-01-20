import requests
#from firestore_crud import write_err

# 將地端 server IP 定義為 global variable
endpoint_read = "https://transienergy.thousand.river.moon.ngrok-free.app/GetData"
endpoint_check = "https://transienergy.thousand.river.moon.ngrok-free.app/ReadCondition"
endpoint_control = "https://transienergy.thousand.river.moon.ngrok-free.app/ChangeCondition"


# 詳細計算
def calculate_total_energy(registers):
    # 獲取低位字和高位字
    low_word = registers[0]
    high_word = registers[1]

    # 組合成 32 位整數
    total = (high_word << 16) | low_word

    # 計算總累計電度值
    total_energy = total * 0.01
    return total_energy

def calculate_total_voltage(registers):
    # 獲取低位字和高位字
    low_word = registers[0]
    high_word = registers[1]

    #voltage = (high_word << 8) + low_word
    voltage = low_word* 0.1  # 单位：0.1V
    return voltage

def calculate_total_current(registers):
    # 獲取低位字和高位字
    low_word = registers[0]
    high_word = registers[1]

    # 计算电流
    total = (high_word << 16) | low_word
    current =  total* 0.001  # 单位：0.001A
    return current

# 讀取目前資料, 並加上計算
def get_local(id, url):
    # 在这里定义任何需要传递给Flask端点的数据
    data_to_send = {
        "car_id": id,
        "url": url,
    }
    try:
        response = requests.post(endpoint_read, json=data_to_send)
        if response.status_code == 200:
            response_data = response.json()
            return response_data["result"], True
        else:
            # 把 error 寫入資料庫中
            return (f"Failed to send request to server. Status code: {response.status_code}", False)
    except requests.RequestException as e:
        # 把 error 寫入資料庫中
        return (f"Error sending request to server: {e}", False) 


# 讀取現在充電 on/off
def check_local(id, url):
    # 在这里定义任何需要传递给Flask端点的数据
    data_to_send = {
        "car_id": id,
        "url": url,
    }
    try:
        response = requests.post(endpoint_check, json=data_to_send)
        if response.status_code == 200:
            response_data = response.json()
            return response_data["result"] #電表狀態資料
        else:
            return (f"Failed to read the condition. Status code: {response.status_code}")
    except requests.RequestException as e:
        return (f"Error sending request to server: {e}")

# 斷電/充電   
# change = 0 --> 斷電
# change = 1 --> 通電
def change_local(change, id, url):
    # 在这里定义任何需要传递给Flask端点的数据
    data_to_send = {
        "car_id": id,
        "url": url,
        "cmd": change
    }
    try:
        response = requests.post(endpoint_control, json=data_to_send)
        if response.status_code == 200:
            response_data = response.json()

            # 需修改, 如果沒辦法連線到 gateway...先這樣改在測試看看 #here
            if response_data["result"] == True: return  "Turn on the power already"
            elif response_data["result"] == False: return  "Cut off the power already"
            else: return  response_data["result"]
        else:
            return (f"Failed to read the condition. Status code: {response.status_code}", False)
    except requests.RequestException as e:
        return (f"Error sending request to server: {e}", False) 
    
# 測試
def test_local(id, url):
    data_to_send = {
        "car_id": id,
        "url": url,
    }
    try:
        response = requests.post("https://transienergy.thousand.river.moon.ngrok-free.app/test", json=data_to_send)
        # 检查响应状态码
        if response.status_code == 200:
            response_data = response.json()
            return ({"id":response_data["id"], "time": response_data["time"]}, True)
        else:
            return (f"Failed to send reques. Status code: {response.status_code}", False)
    except requests.RequestException as e:
        return (f"Error sending request to Flask: {e}", False)

if __name__ == '__main__':
    data= check_local( 87,  "url")
    print(data)
    write_err('B1V_2_87', data)

 