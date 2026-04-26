import os


def dict_sort(folder_path):
    # 获取文件夹中的所有文件
    files = os.listdir(folder_path)
    # 对文件进行字典序排序
    sorted_files = sorted(files)

    # 输出字典序更大的文件
    if sorted_files:
        largest_file = sorted_files[-1]
        largest_file_path = os.path.join(folder_path, largest_file)
        return largest_file_path
