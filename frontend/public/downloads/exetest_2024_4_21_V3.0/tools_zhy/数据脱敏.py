import sqlite3
from anti_sensitive import AntiSensitive  

# 数据库连接和脱敏设置
DATABASE_PATH = './work_database/data.db'
TABLE_NAME = 'merge_table'
COLUMN_NAME = 'StrContent'  # 要脱敏的列名
flags = {'ip': True, 'url': True, 'phone': True, 'fixed_line': True, 'email': True, 'personal_id': True, 'keywords': True}
keywords_file = 'ban_keywords.txt'

# 初始化脱敏对象
anti_sensitive = AntiSensitive(keywords_file, flags)

# 连接到数据库
conn = sqlite3.connect(DATABASE_PATH)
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
cursor.close()
conn.close()
