import pygsheets
import pandas as pd
import time
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2 import service_account
from google.cloud import storage
import io
from .firestore_crud import check_car_list
from contextlib import contextmanager




# global 設定
#gc = pygsheets.authorize(service_file='google_sheet.json') # root = first_app

project_id = 'thousandrivermoon-c9cc5'
"""
gc = pygsheets.authorize(service_file='./firestore_doc/google_sheet.json')  # root = first_project
sht = gc.open_by_url('https://docs.google.com/spreadsheets/d/1sa2pchT1O9kPr7n-as7zMEOAh-vz4rd_w-LS-gqn-K8/edit#gid=0')
wks_list = sht.worksheets()
"""
titles = ['開始日期','進充時間','結束充電時間','起始電度','結束電度','本次充電度數','原始點數','本次充電扣款點數', '扣款後點數']

gc = None
sht = None

# 建立連結
@contextmanager
def get_sheet_connection():
    gc = pygsheets.authorize(service_file='./firestore_doc/google_sheet.json')
    sht = gc.open_by_url('https://docs.google.com/spreadsheets/d/1sa2pchT1O9kPr7n-as7zMEOAh-vz4rd_w-LS-gqn-K8/edit#gid=0')
    try:
        yield gc, sht
    finally:
        pass

# 回傳一個含有所有 sheet 名稱的 List
def sh_get_worksheets_list(sheet_list):
    return [str(ele).split(' ')[1][1:-1] for ele in sheet_list]

# 取得所有 sheets 名稱
def get_all_sheets():
    with get_sheet_connection() as (gc, sht):
        wks_list = sht.worksheets()
        return sh_get_worksheets_list(wks_list)


# 確認是否所有的車位都有對應的 sheet
def sh_check_add_worksheet(car):
    with get_sheet_connection() as (gc, sht):
        check_list = sh_get_worksheets_list(sht.worksheets())
        if car not in check_list:
            sht.add_worksheet(car, rows=2000, cols=26)

# Title 格式 [['name1'],['name2'],['name3'],['name4']]
def sh_set_columns(car):
    with get_sheet_connection() as (gc, sht):
        wks = sht.worksheet_by_title(car)
        columns = ['A1','B1','C1','D1','E1','F1','G1','H1' ,'I1']
        for i, title in enumerate(titles):
            wks.cell(columns[i]).set_text_format('bold', True).value = title

# 讀取 sheets 資料 as dataframe, 更新資料後再 update 
# car_lot as string, data as a list
def sh_update_values(car, data):
    sh_check_add_worksheet(car)
    with get_sheet_connection() as (gc, sht):
        wks = sht.worksheet_by_title(car)
        origin_df = wks.get_as_df()
        data_df = pd.DataFrame(data).T
        data_df.columns = titles
        new_df = pd.concat([origin_df, data_df], ignore_index=True)
        wks.set_dataframe(new_df, (1,1))


# 計算當月的總電度
def cal_kwh_month(car_list):
    mon_kwh = []
    now = datetime.now()
    this_m_start = datetime(now.year, now.month, 25)
    last_m_start = datetime(this_m_start.year - 1, 12, 25) if this_m_start.month == 1 else datetime(this_m_start.year, this_m_start.month - 1, 25)
    last_m_end = this_m_start - timedelta(microseconds=1)
    this_m = str(this_m_start)[0:7]

    with get_sheet_connection() as (gc, sht):
        for car in car_list:
            try:
                wks = sht.worksheet_by_title(car)
                origin_df = wks.get_as_df()
                origin_df['進充時間'] = pd.to_datetime(origin_df['進充時間'], format='%Y-%m-%d-%H:%M:%S')
                sub_df = origin_df[(origin_df['進充時間'] >= last_m_start) & (origin_df['進充時間'] <= last_m_end)]
                mon_kwh.append(round(float(sub_df['本次充電度數'].sum()), 4) if len(sub_df) > 0 else 0)
            except Exception as e:
                print(f"Error processing {car}: {e}")
                mon_kwh.append(0)
    del origin_df, sub_df
    return this_m, mon_kwh


# 計算目前本月份的總電度
def check_total_kwh():
    mon_kwh = 0
    now = datetime.now()
    start = datetime(now.year, now.month, 25) if now.day >= 25 else (
        datetime(now.year - 1, 12, 25) if now.month == 1 else datetime(now.year, now.month - 1, 25)
    )
    check_list = check_car_list()

    with get_sheet_connection() as (gc, sht):
        for car in check_list:
            try:
                wks = sht.worksheet_by_title(car)
                origin_df = wks.get_as_df()
                origin_df['進充時間'] = pd.to_datetime(origin_df['進充時間'], format='%Y-%m-%d-%H:%M:%S')
                sub_df = origin_df[(origin_df['進充時間'] >= start) & (origin_df['進充時間'] <= now)]
                mon_kwh += round(float(sub_df['本次充電度數'].sum()), 4) if len(sub_df) > 0 else 0
            except Exception as e:
                print(f"Worksheet for {car} not found, skipping. Error: {e}")
    del origin_df, sub_df

    return round(mon_kwh,4)



# 建立新的 google sheets 文件
def create_file(SPREADSHEET_TITLE, FOLDER_ID = '1sU_achS9dyTa0KcA8oTHhyovVTxU8BFZ'):
    SERVICE_ACCOUNT_FILE = './firestore_doc/google_sheet.json'
  # Define the API service name and version
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
    scopes=['https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive.file']
    )

    # 建立 Google Sheets API 的客戶端
    sheets_service = build('sheets', 'v4', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)

    # 建立新的試算表
    spreadsheet = sheets_service.spreadsheets().create(
        body={
            'properties': {
                'title': SPREADSHEET_TITLE
            }
        }
    ).execute()

    # 取得新建立的試算表 ID
    spreadsheet_id = spreadsheet.get('spreadsheetId')
    print(f'Spreadsheet ID: {spreadsheet_id}')

    # 將試算表移動到共用的資料夾

    drive_service.files().update(
        fileId=spreadsheet_id,
        addParents=FOLDER_ID,
        removeParents="root",
        fields="id, parents",
    ).execute()

# 將整筆資料存到 storage
def write_to_storage(df, car, bucket_name ='thousandrivermoon_record'):
    if df.empty: return 
    # 初始化 Google Cloud Storage 客戶端
    SERVICE_ACCOUNT_FILE = './firestore_doc/google_sheet.json'
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)
    client = storage.Client(project=project_id, credentials=credentials)    
    # 取得指定的 bucket
    bucket = client.get_bucket(bucket_name)
    # 取得檔案名稱
    now = time.strftime("%Y-%m-%d-%H:%M:%S")
    y = now[0:4]
    m = now[5:7]
    d = now[8:10]

    if d == '01':
        current_date = datetime.now()
        previous_day = current_date - timedelta(days=1)
        previous_day = previous_day.strftime("%Y-%m-%d-%H:%M:%S")
        y = previous_day[0:4]
        m = previous_day[5:7]
        file_name = car + '_' + y + '_' + m
    else:
        file_name = car + '_' + y + '_' + m
    # 上傳 CSV 檔案至 Google Cloud Storage
    blob = bucket.blob(file_name)

    if blob.exists():
        content = blob.download_as_string()
        # 將下載的資料轉換為 DataFrame
        df_old = pd.read_csv(io.BytesIO(content))
        df_combined = pd.concat([df_old, df], ignore_index=True)
        csv_data = df_combined.to_csv(index=False)
        blob.upload_from_string(csv_data, content_type="text/csv")
        print(f"更新的 CSV 檔案已成功寫入為 {file_name}")
        df_old = None
        df_combined = None
        df = None
    else:
        csv_data = df.to_csv(index=False)
        blob.upload_from_string(csv_data, content_type="text/csv")
        print(f"CSV 檔案已成功寫入為 {file_name}")
        df = None


if __name__ == '__main__':
  create_file("mysheet1")