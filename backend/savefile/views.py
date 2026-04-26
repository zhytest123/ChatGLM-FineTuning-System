from .models import Savefile, TxtCsv, CheckpointFile, HistoryRecord
import json
from savefile.tools.filter_db import save_filtered_rows_to_csv
from savefile.tools.csv_to_txt import data_clean
from savefile.tools.select import split_dataset
from savefile.tools.random_password import random_num
from savefile.core.train_main import train_by_txt
# from django_sse.views import BaseSseView
from savefile.core.infer_main import predict
from savefile.tools.show_abstract import show
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from savefile.tools.sort_dict import dict_sort


def save_ck(password, save_path, user_instance, value_name):
    # 创建一个新的 txt_checkpoint_csv 实例
    file_record = CheckpointFile.objects.create(
        value_name=value_name,
        password=password,
        file_pth=save_path,
        author_user=user_instance,
    )
    # 保存记录到数据库中
    file_record.save()


# def save_ck(password, save_path, file_instance):
#     # 创建一个新的 txt_checkpoint_csv 实例
#     file_record = CheckpointFile.objects.create(
#         password=password,
#         file_pth=save_path,
#         # author_db=file_instance
#     )
#     # 保存记录到数据库中
#     file_record.save()

def save_txt_csv(csv_path, txt_path, train_path, val_path, db_instance):
    # 创建一个新的 txt_checkpoint_csv 实例
    file_record = TxtCsv.objects.create(
        file_csv=csv_path,
        file_txt=txt_path,
        file_train=train_path,
        file_val=val_path,
        author_db=db_instance
    )
    # 保存记录到数据库中
    file_record.save()


# class sse_view(BaseSseView):
#
#     def send_event(self, event_name, data):
#         message = 'data: {}\n\n'.format(data)
#         for client in self.clients:
#             client.send_event(event_name, message)
#
#
# sse = sse_view()


@api_view(['POST', 'OPTIONS'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def upload_file(request):
    if request.method == 'OPTIONS':
        response = JsonResponse({}, status=200)
        response["Access-Control-Allow-Origin"] = "*"
        response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        return response

    if request.method == 'POST':
        file = request.FILES.get('file')
        if file:
            file_name = file.name

            # 检查数据库中是否已存在相同文件名的记录
            if Savefile.objects.filter(file="uploads/" + file_name, user=request.user).exists():
                abstract_txt = show(f"/root/my_test/uploads/{file_name}")
                return Response({'message': 'File with the same name already exists.', 'body': abstract_txt},
                                status=status.HTTP_200_OK)

            # 创建Savefile实例并关联当前用户
            uploaded_file = Savefile(user=request.user, file=file)
            uploaded_file.save()
            abstract_txt = show(f"/root/my_test/uploads/{file_name}")
            return Response({'message': 'File uploaded successfully.', 'body': abstract_txt}, status=status.HTTP_200_OK)
        else:
            return Response({'message': 'No file uploaded.', 'body': ''}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def db_to_txt(request):
    table_name = 'merge_table'  # 表名
    time_column = 'Sequence'
    if request.method == 'POST':
        last_record = Savefile.objects.filter(user=request.user).latest('uploaded_time')
        if last_record is not None:
            db = last_record.file
            db_path = db.name
            # 从请求中获取 JSON 数据
            data = json.loads(request.body)
            # 提取数据
            conlumn_name = data.get('region')
            name_value = data.get('name')
            output_csv_path = 'csv_file/' + name_value + '_output.csv'
            if not TxtCsv.objects.filter(file_csv=output_csv_path).exists():
                save_filtered_rows_to_csv(db_path, table_name, conlumn_name, name_value, time_column, output_csv_path)
                # sse_view.send_event('sse', '数据已经转化为csv')
                txt_path = 'txt_file/' + name_value + '_raw.txt'
                data_clean(output_csv_path, txt_path)
                # sse_view.send_event('sse', '数据已经处理并转化为txt')
                train_path, val_path = split_dataset(txt_path, name_value)
                # sse_view.send_event('sse', '训练验证拆分')
                tmp_num = random_num()
                save_path = f'cks/{tmp_num}.pth'
                train_by_txt(save_path, val_path, train_path)
                save_txt_csv(output_csv_path, txt_path, train_path, val_path, last_record)
                save_ck(tmp_num, save_path, request.user, name_value)
                response_data = {'message': '数据处理完成', 'random_password': tmp_num}
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                record = TxtCsv.objects.get(file_csv=output_csv_path)
                val_path = record.file_val
                train_path = record.file_train
                tmp_num = random_num()
                save_path = f'cks/{tmp_num}.pth'
                train_by_txt(save_path, val_path, train_path)
                save_ck(tmp_num, save_path, request.user, name_value)
                response_data = {'message': '数据处理完成', 'random_password': tmp_num}
                return Response(response_data, status=status.HTTP_200_OK)
        else:
            return Response({'message': '请先上传db文件'}, status=status.HTTP_200_OK)

    else:
        # 如果不是 POST 请求，返回错误响应
        return Response({'error': '仅接受POST请求'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def predict_model(request):
    history = []
    # filepath = "../checkpoint1400.pth"  # 设置文件路径，这里需要根据您的实际情况设置
    # checkpoint_file = CheckpointFile.objects.get(file_pth=filepath)
    checkpoint_file = CheckpointFile.objects.filter(author_user=request.user).last()
    filepath = checkpoint_file.file_pth
    folder_path_name = filepath.name
    print(folder_path_name)
    file_path_name = dict_sort(f'/root/my_test/{folder_path_name}')
    print(file_path_name)
    request_data = request.data.get('message')
    records = HistoryRecord.objects.filter(author_db__file_pth=filepath)
    max_length = 0
    if records.exists():
        for record in records:
            temp_tuple = (record.content_user, record.content_bot)
            history.append(temp_tuple)
        max_length = records.last().max_length
        # 调用 predict 函数来处理请求数据
    response, history, max_length = predict(file_path_name, request_data, history, max_length)
    HistoryRecord.objects.filter(author_db__file_pth=filepath).delete()
    for record in history:
        new_record = HistoryRecord(content_user=record[0], content_bot=record[1], author_db=checkpoint_file)
        new_record.save()
    last_record = HistoryRecord.objects.filter(author_db=checkpoint_file).last()
    last_record.max_length = max_length
    last_record.save()
    return Response({"content": response}, status=status.HTTP_200_OK)

# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def load_ckpoint(request):
# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def delete_ck(request):
