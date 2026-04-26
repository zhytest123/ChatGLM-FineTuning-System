# upload/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_file, name='upload_file'),
    path('process/', views.db_to_txt, name='process_file'),
    path('question/', views.predict_model, name='infer'),
    # path('sse/', views.sse_view, name='sse'),
]
