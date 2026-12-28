from django.urls import path
from . import views


urlpatterns = [
    path('', views.Home, name='Home'),
    path('GetExplanation/', views.GetExplanation, name='GetExplanation'),
    path('evaluate/', views.EvaluateAnswer, name='EvaluateAnswer'),
    path('dashboard/', views.Dashboard, name='Dashboard'),
    path('evaluation/', views.Evaluation, name='Evaluation'),
    path('adaptive-learning/', views.Adaptivelearning, name='Adaptivelearning'),
    path('experience-memory/', views.Experiencememory, name='Experiencememory'),
    path('quiz/', views.Quiz, name='Quiz'),
    path('generate-quiz/', views.Generatequiz, name='Generatequiz'),
    path('submit-quiz/', views.Submitquiz, name='Submitquiz'),
]