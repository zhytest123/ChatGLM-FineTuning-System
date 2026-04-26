from rest_framework import serializers
from .models import CheckpointFile, TxtCsv, Savefile, HistoryRecord


class SavefileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Savefile
        fields = ['id', 'user', 'file', 'uploaded_time']

    def create(self, validated_data):
        return Savefile.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.user = validated_data.get('user', instance.user)
        instance.file = validated_data.get('file', instance.file)
        instance.uploaded_time = validated_data.get('uploaded_time', instance.uploaded_time)
        instance.save()
        return instance


class CheckpointFileSerializer(serializers.Serializer):
    class Meta:
        model = CheckpointFile
        fields = ['id', 'password', 'file_pth', 'author_db']

    def create(self, validated_data):
        return CheckpointFile.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.password = validated_data.get('password', instance.password)
        instance.file_pth = validated_data.get('file_pth', instance.file_pth)
        instance.author_db = validated_data.get('author_db', instance.author_db)
        instance.save()
        return instance


class TxtCsvSerializer(serializers.Serializer):
    class Meta:
        model = TxtCsv
        fields = ['id', 'file_csv', 'file_txt', 'file_train', 'file_val', 'author_db']

    def create(self, validated_data):
        return TxtCsv.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.file_csv = validated_data.get('file_csv', instance.file_csv)
        instance.file_txt = validated_data.get('file_txt', instance.file_txt)
        instance.file_train = validated_data.get('file_train', instance.file_train)
        instance.file_val = validated_data.get('file_val', instance.file_val)
        instance.author_db = validated_data.get('author_db', instance.author_db)
        instance.save()
        return instance


class HistoryRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoryRecord
        fields = ['id', 'role', 'content', 'author_db']

    def create(self, validated_data):
        return HistoryRecord.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.role = validated_data.get('role', instance.role)
        instance.content = validated_data.get('content', instance.content)
        instance.author_db = validated_data.get('author_db', instance.author_db)
        instance.save()
        return instance
