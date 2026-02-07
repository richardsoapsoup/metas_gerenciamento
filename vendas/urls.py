
from django.urls import path
from .views import FuncionarioListView, RemuneracaoDetailView

urlpatterns = [
    
    path('funcionarios/', FuncionarioListView.as_view(), name='funcionario-list'),
    
    
    path('remuneracao/<int:funcionario_id>/', RemuneracaoDetailView.as_view(), name='remuneracao-detail'),
]