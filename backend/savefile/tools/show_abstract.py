import sqlite3
import time


def get_top_ten_duplicate_rows(conn, table_name, column_name):
    cur = conn.cursor()

    # 构建子查询以找到重复最多的前十个值及其计数
    duplicates_query = f'''
    SELECT {column_name}, COUNT(*) as cnt
    FROM {table_name}
    GROUP BY {column_name}
    HAVING COUNT(*) > 1
    ORDER BY cnt DESC
    LIMIT 10
    '''

    # 构建窗口函数查询，为每个重复组分配行号
    row_number_query = f'''
    SELECT *, ROW_NUMBER() OVER (PARTITION BY {column_name}) as rn
    FROM {table_name}
    '''

    # 构建最终查询，结合子查询和窗口函数查询，只选择每个组中的第一行以及计数
    final_query = f'''
    SELECT a.*, b.cnt
    FROM ({row_number_query}) a
    JOIN ({duplicates_query}) b ON a.{column_name} = b.{column_name}
    WHERE a.rn = 1
    '''

    # 执行查询
    cur.execute(final_query)
    # 获取查询结果
    results = cur.fetchall()

    # 返回结果
    return results


def display_rows(rows, index=0):
    txt_tmp = []
    for row in rows:
        output_show = "微信号：" + row[1] + " 备注为:" + row[4] + " 微信昵称是:" + row[5] + " 聊天次数为：" + str(
            row[-1])
        txt_tmp.append(output_show)
    final_txt = '\n'.join(txt_tmp)
    return final_txt


def show(db_path):
    conn = sqlite3.connect(db_path)

    # 统计
    top_duplicate_rows = get_top_ten_duplicate_rows(conn, 'merge_table', 'UserName')
    output_tongji = "\n进行聊天次数统计...您聊天最多的人是："

    # 打印展示
    row_message = display_rows(top_duplicate_rows)
    conn.close()
    final_message = output_tongji + '\n' + row_message
    return final_message
