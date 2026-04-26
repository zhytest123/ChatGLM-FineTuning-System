import re
import numpy as np
import pandas as pd
from tqdm import trange


# # 导入前先将原文件另存为utf-8编码的csv文件，否则会报
# file_name = "a_小潘12_3_utf8.csv"


def convert_time(t):
    struct_time = t // 60
    # 只保留到分钟
    return np.array(struct_time)


def compare_time(sample, current_time, time_threshold):
    # 比较时间大小
    # sample的时间一定大于current时间
    if sample[-1] - current_time < time_threshold + 1:
        return True
    else:
        return False


def data_clean(filename, output_path):
    df = pd.DataFrame(pd.read_csv(filename, encoding='UTF-8-sig', low_memory=False))
    df = df.loc[:, ['talker', 'isSend', 'type', 'createTime', 'content']]
    df.dropna(axis=0, inplace=True)

    # 这里的contains()函数中输入对话对象的微信id（只有一个，注意观察）
    data = df.loc[:, ['isSend', 'type', 'createTime', 'content']]

    # 按消息发送时间升序排列
    # 一定要用稳定排序！！！（默认是快速排序）
    # 原文件中，同一createTime对应的消息，按照消息发送顺序升序排列，因此需要用稳定排序
    # data.sort_values(by='createTime', ascending=True, inplace=True, kind='mergesort')

    msg = data.loc[:, ['type', 'isSend', 'content']]

    times = np.array([convert_time(x) for x in data.loc[:, 'createTime']])
    # msg的每一行：type, isSend, content, tm
    # 每一行的最后两个元素代表小时和分钟
    msg = np.column_stack((msg, times))

    # 提取msg中的文本消息，即type=1对应的消息
    txt_list = msg[msg[:, 0].astype('int32') == 1, 1:]
    # 删除文本消息中的表情（[]）和换行符
    pattern = re.compile("(\[.+?\])")
    for i in trange(txt_list.shape[0]):
        txt_list[i, 1] = pattern.sub('', txt_list[i, 1]).replace("\n", "")
    txt_list = np.delete(txt_list, txt_list[:, 1] == '', 0)

    i = 0
    str_list = []
    # sentence_rows表示单独的一段训练语料应该包含多少次问答（这里设定不超过6次）
    sentence_rows = 0
    while i < len(txt_list):
        # 找到对方发送的消息，作为起始句子
        # 记录时间（分钟）
        flag = txt_list[i, 0]
        cur_tm = txt_list[i, -1]
        sentence = txt_list[i, 1]
        i += 1

        # 同一个人在3min内连续发的消息，视为同一个句子
        while i < len(txt_list) and txt_list[i, 0] == flag and compare_time(txt_list[i], cur_tm, time_threshold=20):
            sentence += '，' + txt_list[i, 1]
            cur_tm = txt_list[i, -1]
            i += 1
        if i > len(txt_list) - 1:
            break
        str_list.append(sentence + '\n')
        flag = txt_list[i, 0]
        k = 0
        while compare_time(txt_list[i], cur_tm, time_threshold=20):
            cur_tm = txt_list[i, -1]
            sentence = txt_list[i, 1]
            i += 1
            while i < len(txt_list) and txt_list[i, 0] == flag and compare_time(txt_list[i], cur_tm, time_threshold=20):
                sentence += '，' + txt_list[i, 1]
                cur_tm = txt_list[i, -1]
                i += 1

            if i > len(txt_list) - 1:
                break
            str_list.append(sentence + '\n')
            flag = txt_list[i, 0]
            k += 1
        if k == 0:
            str_list.pop()
        else:
            str_list.append("\n")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(str_list)
