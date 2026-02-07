from django.db import models
from decimal import Decimal

class Regional(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.nome

class Funcionario(models.Model):
    FUNCAO_CHOICES = (
        ('VENDEDOR', 'Vendedor'),
        ('SUPERVISOR', 'Supervisor'), 
        ('GERENTE', 'Gerente')
    )

    nome = models.CharField(max_length=150)
    funcao = models.CharField(max_length=20, choices=FUNCAO_CHOICES)
    filial_vinculada = models.CharField(max_length=50)
    base_salarial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Valor da base salarial para calculos de prêmio",
        default=0.0
    )
    regional = models.ForeignKey(
        Regional, on_delete=models.SET_NULL, null=True, blank=True,
        help_text="Vinculo de regionais para agrupamento"
    )

    def __str__(self):
        return f"{self.nome} - {self.filial_vinculada}"

class MetaConfig(models.Model):
    TIPO_META_CHOICES = (
        ('SERVICOS', 'Meta de venda de Serviços'),
        ('RENTABILIDADE', 'Meta de rentabilidade do produto'),
        ('ESTOQUE_FL', 'Meta de estoque fora de linha'),
        ('ESTOQUE_SG', 'Meta de estoque sem giro'),
    ) 

    TIPO_BASE_CHOICES = (
        ('PRODUTO', 'Vendas realizadas de produto'),
        ('RENTABILIDADE', 'Rentabilidade de vendas realizadas por produtos'),
        ('ESTOQUE_TOTAL', 'Estoque total de Mercadorias'),
    ) 

    OPERADOR_CHOICES = (
        ('=', '='),
        ('>=', '>='),
        ('>', '>'),
        ('<=', '<='),
        ('<', '<'),
    ) 

    tipo_meta = models.CharField(max_length=30, choices=TIPO_META_CHOICES, unique=True)
    operador = models.CharField(max_length=2, choices=OPERADOR_CHOICES, help_text="Ex: =, >=, < etc")
    valor_percentual = models.DecimalField(max_digits=5, decimal_places=2, help_text="Ex: 50.00 para 50%")
    base_calculo = models.CharField(max_length=50, choices=TIPO_BASE_CHOICES, help_text="De que? ex: Venda de produtos")

    def __str__(self):
        return f"Regra {self.tipo_meta}: {self.operador} {self.valor_percentual}% da {self.base_calculo}"

class RegraRemuneracao(models.Model):
    TIPO_REGRA_CHOICES= (
        ('COMISSAO', 'Comissão'),
        ('PREMIACAO', 'Premiação'),
    )  

    VINCULO_CHOCIES=(
        ('VENDEDOR', 'Vendedor'),
        ('SUPERVISOR', 'Supervisor')
    )

    nome_regra=models.CharField(max_length=150, help_text="Nome da regra (Ex: COMISSAO DO PRODUTO V G1)")  
    tipo = models.CharField(max_length=10, choices=TIPO_REGRA_CHOICES)
    vinculo = models.CharField(max_length=10, choices=VINCULO_CHOCIES, help_text="A quem se aplica: Vendedor ou Supervisor")  

    operador_condicao = models.CharField(max_length=2, choices=MetaConfig.OPERADOR_CHOICES, default='>=', help_text="Condição para atingimento (>=, >, <= etc)")
    limite_atingimento = models.DecimalField(max_digits=5, decimal_places=2, default=0.0, help_text="Limite percentual para acionar o premio, Ex: 100 para 100% da meta")

    quantia = models.DecimalField(max_digits=5, decimal_places=2, help_text="Valor em % ou R$")
    eh_percentual = models.BooleanField(default=True, help_text="True se a quantia for %, False se for R$")

    base_calculo = models.CharField(max_length=150, help_text="Qual a base? Ex: (Venda liquida grupo 01, Base salarial, Meta de venda de produtos)")

    cumulativa = models.BooleanField(default=False, help_text="True se for cumulativo, False se não")

    def __str__(self):
        return f"{self.nome_regra} ({self.vinculo}) - {self.quantia}% da {self.base_calculo}"

class DadosTransicionais(models.Model):
    
    data_inicio = models.DateField(help_text="Início do período de apuração")
    data_fim = models.DateField(help_text="Fim do período de apuração")
    
    funcionario = models.ForeignKey(
        Funcionario, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        help_text="Se nulo, os dados são considerados GLOBAIS da filial."
    )

    
    meta_venda_produtos = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    venda_total_produtos = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    venda_realizada_servicos = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    quantidade_lojas = models.IntegerField(default=30)
    valor_estoque_geral = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    valor_estoque_fora_linha = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    valor_estoque_sem_giro_90dias = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    indice_rentabilidade_filial = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    venda_produtos_grupo_01 = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    venda_produtos_grupo_02 = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    indice_inadimplencia = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        dono = self.funcionario.nome if self.funcionario else "GLOBAL/LOJA"
        return f"Dados {dono} ({self.data_inicio} a {self.data_fim})"