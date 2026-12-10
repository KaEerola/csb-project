from django.urls import path
from . import views

app_name = 'polls'
urlpatterns = [
    path('', views.index, name='index'),
    path('create/', views.create_question, name='create'),
    path('<int:question_id>/', views.detail, name='detail'),
    path('<int:question_id>/results/', views.results, name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
    path('<int:question_id>/edit/', views.edit_question, name='edit'),
    path('<int:question_id>/delete/', views.delete_question, name='delete'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
]