from tools_zhy import get_wx_sqlite_by_zhy
from tools_zhy import get_wx_info
from tools_zhy import decrypt
from tools_zhy import parsedatabase_zhy
from tools_zhy.anti_sensitive_zhy import AntiSensitive

import shutil
import os
import sqlite3
import tkinter as tk
from threading import Thread
from tkinter import ttk


        
def run_merge_dbs_in_thread(wx_db_paths, save_path):
    # 创建并启动一个线程来执行数据库合并操作
    thread = Thread(target=merge_databases, args=(wx_db_paths, save_path, on_database_merged))
    thread.start()


def on_database_merged():
    # 这个函数将在数据库合并完成后被调用
    # 注意：这里的代码将在主线程中运行
    out_path = ".\database_data"
    shutil.rmtree(out_path)
    output_working = "\n连接到数据库......请勿关闭......"
    display_area.insert(tk.END, output_working)
    root.update_idletasks()

    # 连接到SQLite数据库
    conn = sqlite3.connect('.\work_database\\data.db')

    # 对两个表执行合并操作
    parsedatabase_zhy.create_merged_table(conn, 'Contact', 'MSG', 'merge_table')

    output_working = "\n合并表格......"
    display_area.insert(tk.END, output_working)
    root.update_idletasks()

    # 删除群聊
    parsedatabase_zhy.delete_rows_containing_substring(conn, 'merge_table', 'UserName', '@chatroom')

    # 数据脱敏
    display_area.insert(tk.END, "\n数据脱敏中！")
    # 数据库连接和脱敏设置
    TABLE_NAME = 'merge_table'
    COLUMN_NAME = 'StrContent'  # 要脱敏的列名
    flags = {'ip': True, 'url': True, 'phone': True, 'fixed_line': True, 'email': True, 'personal_id': True, 'keywords': True}
    keywords_file = 'ban_keywords.txt'
    
    # 初始化脱敏对象
    anti_sensitive = AntiSensitive(keywords_file, flags)

    # 连接到数据库
    cursor = conn.cursor()

    # 获取表中指定列的所有数据，同时获取ID
    cursor.execute(f"SELECT rowid, {COLUMN_NAME} FROM {TABLE_NAME}")
    rows = cursor.fetchall()

    # 准备更新语句，只更新指定的列
    update_statement = f"UPDATE {TABLE_NAME} SET {COLUMN_NAME} = ? WHERE rowid = ?"

    # 对每一行数据进行脱敏处理
    for row in rows:
        row_id, data_to_obfuscate = row
        obfuscated_data = anti_sensitive.process_text(str(data_to_obfuscate))
        
        # 更新数据库表中的指定列
        cursor.execute(update_statement, (obfuscated_data, row_id))

    # 提交更改
    conn.commit()
    
    # 关闭数据库连接
    conn.close()

    display_area.insert(tk.END, "\n处理完成！")
    root.update_idletasks()


def merge_databases(wx_db_paths, save_path):
    # 耗时任务：合并数据库
    get_wx_sqlite_by_zhy.merge_kinds_dbs(wx_db_paths, save_path)
    # 数据库合并完成后，在主线程中调用回调函数
    root.after(0, on_database_merged)


def run_merge_dbs_in_thread(wx_db_paths, save_path):
    # 创建并启动一个线程来执行数据库合并操作
    thread = Thread(target=merge_databases, args=(wx_db_paths, save_path))
    thread.start()


def zhy_main():
    display_area.delete('1.0', tk.END)
    wx_info_dict = get_wx_sqlite_by_zhy.zhy_get_wx_info()

    output_pid = "您的pid是:"+ str(wx_info_dict['pid'])
    display_area.insert(tk.END, output_pid)
    output_version = "\n您的微信版本是:"+ wx_info_dict['version']
    display_area.insert(tk.END, output_version)
    output_ac = "\n您的微信账户是:"+ wx_info_dict['account']
    display_area.insert(tk.END, output_ac)
    root.update_idletasks()
    
    print("您的手机号码是:",wx_info_dict['mobile'])
    print("您的昵称是:",wx_info_dict['name'])
    print("您的邮箱是:",wx_info_dict['mail'])
    print("您的wxid是:",wx_info_dict['wxid'])
    print("您的key是:",wx_info_dict['key'])

    success, db_paths = get_wx_info.get_core_db(wx_info_dict['filePath'], ["MSG", "MediaMSG", "MicroMsg"])
    output_success = "\n获取微信信息，success:" + str(success)
    display_area.insert(tk.END, output_success)
    root.update_idletasks()

    out_path = ".\database_data"
    if not os.path.exists(out_path):
        os.makedirs(out_path)
    
    success,result = decrypt.batch_decrypt(wx_info_dict['key'], db_paths, out_path, True)
    wx_db_paths = [item[1][1] for item in result if item[0]]

    output_working = "\n正在数据处理中......请耐心等候......"
    display_area.insert(tk.END, output_working)
    root.update_idletasks()

    save_path = ".\work_database"
    if not os.path.exists(save_path):
        os.makedirs(save_path)

    # 使用线程来执行耗时的数据库合并操作
    run_merge_dbs_in_thread(wx_db_paths, save_path)

    # 注意：不要在这里调用任何后续操作，因为数据库合并现在是在后台线程中执行的
    # 后续操作应该放在 on_database_merged 函数中
    




# 创建主窗口
root = tk.Tk()
root.title("微信数据处理by_zhy")
root.geometry('800x400')

# 创建一个Text控件，作为显示区域
display_area = tk.Text(root, height=25, width=60)
display_area.pack()

# 创建一个按钮，当被点击时，会调用custom_function
button = tk.Button(root, text="启动！", command=zhy_main)
button.pack(side=tk.LEFT, padx=80, pady=20)

# 启动事件循环
root.mainloop()
