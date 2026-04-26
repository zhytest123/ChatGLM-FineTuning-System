import sqlite3



def create_merged_table(conn, Contact_table, MSG_table, merge_table):
    cur = conn.cursor()

    Contact_keep_list = ['UserName', 'Alias', 'EncryptUserName', 'Type', 'Remark', 'NickName', 'LabelIDList']
    MSG_keep_list = ['localId', 'TalkerId', 'MsgSvrID', 'Type', 'SubType', 'IsSender', 'CreateTime','Sequence',
                 'FlagEx', 'Status', 'MsgServerSeq', 'StrTalker', 'StrContent','DisplayContent', 'Reserved0',
                 'Reserved1', 'Reserved2', 'CompressContent', 'BytesExtra']

    # 检查合并表是否存在，如果存在，则删除
    cur.execute(f'DROP TABLE IF EXISTS {merge_table}')
    
    # 为Contact表中的列名创建字符串
    Contact_columns = ', '.join([f't1.{col}' for col in Contact_keep_list])
    
    # 为MSG表中的列名创建字符串，对于重复的列名添加前缀以避免冲突
    MSG_columns = ', '.join([f't2.{col}' for col in MSG_keep_list if col not in Contact_keep_list])
    
    # 构建SQL查询
    query = f'''
    SELECT {Contact_columns}, {MSG_columns}
    FROM {Contact_table} t1
    LEFT JOIN {MSG_table} t2 ON t1.UserName = t2.StrTalker
    '''
    
    # 执行SQL查询创建合并表
    cur.execute(f'CREATE TABLE {merge_table} AS {query}')
    # 提交更改
    conn.commit()



def delete_rows_containing_substring(conn, table_name, column_name, substring):
    cur = conn.cursor()
    # 使用LIKE操作符匹配包含子字符串的行
    sql = f"DELETE FROM {table_name} WHERE {column_name} LIKE ?"
    cur.execute(sql, ('%' + substring + '%',))
    conn.commit()




















