from rest_framework import serializers
from .models import Funcionario

class FuncionarioSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Funcionario
        fields = ['id', 'nome', 'funcao', 'filial_vinculada', 'base_salarial']

class ResultadoRemuneracaoSerializer(serializers.Serializer):
  
    funcionario = serializers.CharField()
    funcao = serializers.CharField()
    remuneracao_bruta = serializers.DecimalField(max_digits=10, decimal_places=2)
    comissao_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    premio_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    
    
    metas_atingimento = serializers.DictField(read_only=True)
    comissoes_detalhe = serializers.ListField(read_only=True)
    premiacoes_detalhe = serializers.ListField(read_only=True)