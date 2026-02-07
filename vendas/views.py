from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Funcionario
from .serializers import FuncionarioSerializer, ResultadoRemuneracaoSerializer
from .calculadora import MotorCalculoRemuneracao
from datetime import date
from decimal import Decimal


class FuncionarioListView(APIView):
    
    def get(self, request, *args, **kwargs):
        funcionarios = Funcionario.objects.all()
        serializer = FuncionarioSerializer(funcionarios, many=True)
        return Response(serializer.data)





class RemuneracaoDetailView(APIView):
    
    def get(self, request, funcionario_id, *args, **kwargs):
       
        funcionario = get_object_or_404(Funcionario, id=funcionario_id)
        
        
        data_inicio = request.query_params.get('inicio')
        data_fim = request.query_params.get('fim')
        
        
        if not data_inicio or not data_fim:
            return Response(
                {"error": "Os parâmetros 'inicio' and 'fim' (AAAA-MM-DD) são obrigatórios."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            
            motor = MotorCalculoRemuneracao(
                data_inicio=data_inicio, 
                data_fim=data_fim, 
                funcionario=funcionario
            )
            
            
            resultado = motor.calcular_remuneracao_funcionario()
            
            serializer = ResultadoRemuneracaoSerializer(resultado)
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except ValueError as e:
            
            return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            
            return Response({'error': f"Erro interno: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)