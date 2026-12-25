from django.urls import path
from . import views


urlpatterns = [
    path('', views.Home, name='Home'),
    path('GetExplanation/', views.GetExplanation, name='GetExplanation'),
]