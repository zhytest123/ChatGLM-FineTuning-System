from django.db import models
from django.conf import settings


# Create your models here.
class Savefile(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=None)
    file = models.FileField(upload_to='uploads/', default=None, blank=True)
    uploaded_time = models.DateTimeField(auto_now_add=True)


class TxtCsv(models.Model):
    file_txt = models.FileField(upload_to='txt_file/', default=None, blank=True)
    file_csv = models.FileField(upload_to='csv_file/', default=None, blank=True)
    file_train = models.FileField(upload_to='train/', default=None, blank=True)
    file_val = models.FileField(upload_to='val/', default=None, blank=True)
    author_db = models.ForeignKey(Savefile, on_delete=models.CASCADE, default=None)


class CheckpointFile(models.Model):
    value_name = models.CharField(max_length=50, default=None)
    password = models.CharField(max_length=7, default=None)
    # NickName = models.CharField(max_length=50)
    file_pth = models.FileField(upload_to='cks/', default=None, blank=True)
    author_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, default=None)


class HistoryRecord(models.Model):
    content_user = models.CharField(max_length=200, default=None)
    content_bot = models.CharField(max_length=200, default=None)
    author_db = models.ForeignKey(CheckpointFile, on_delete=models.CASCADE, default=None)
    max_length = models.IntegerField(null=True, blank=True,default=None)
