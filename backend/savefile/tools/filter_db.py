import sqlite3
import csv


def save_filtered_rows_to_csv(db_path, table_name, conlumn_name, name_value, time_column, output_csv_path):
    # 连接到SQLite数据库
    db_path=f"/root/my_test/{db_path}"
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 准备SQL查询，按name字段筛选并按time字段升序排序
    query = f'''
    SELECT *
    FROM {table_name}
    WHERE {conlumn_name} = ?
    ORDER BY {time_column} ASC
    '''

    # 执行查询
    cur.execute(query, (name_value,))

    # 获取查询结果
    rows = cur.fetchall()

    # 获取列名
    column_names = [description[0] for description in cur.description]

    # 将查询结果写入CSV文件
    with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as csv_file:
        csv_writer = csv.writer(csv_file)
        # 写入列名作为CSV文件的头部
        csv_writer.writerow(column_names)
        # 写入所有行
        csv_writer.writerows(rows)

    # 关闭数据库连接
    conn.close()
    print(f"Data saved to {output_csv_path}")