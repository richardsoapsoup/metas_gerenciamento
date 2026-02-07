from django.contrib import admin
from .models import Regional, Funcionario, MetaConfig, RegraRemuneracao, DadosTransicionais

@admin.register(Regional)
class RegionalAdmin(admin.ModelAdmin):
    list_display = ("nome",)

@admin.register(Funcionario)
class FuncionarioAdmin(admin.ModelAdmin):
    list_display = ('nome', 'funcao', 'filial_vinculada', 'regional', 'base_salarial')
    list_filter = ('funcao', 'regional', 'filial_vinculada')
    search_fields = ('nome', 'filial_vinculada')

@admin.register(MetaConfig)
class MetaConfigAdmin(admin.ModelAdmin):
    list_display = ('tipo_meta', 'operador', 'valor_percentual', 'base_calculo')
    list_filter = ('tipo_meta', 'operador')

@admin.register(RegraRemuneracao)
class RegraRemuneracaoAdmin(admin.ModelAdmin):
    list_display = ('nome_regra', 'vinculo', 'tipo', 'base_calculo', 'quantia', 'eh_percentual', 'cumulativa')
    list_filter = ('vinculo', 'tipo', 'cumulativa', 'eh_percentual')
    search_fields = ('nome_regra', 'base_calculo')

@admin.register(DadosTransicionais)
class DadosTransicionaisAdmin(admin.ModelAdmin):
    
    list_display = (
        'get_dono', 
        'data_inicio', 
        'data_fim', 
        'meta_venda_produtos', 
        'venda_total_produtos', 
        'indice_rentabilidade_filial'
    )
    
    
    list_filter = ('data_inicio', 'data_fim', 'funcionario')
    
    
    readonly_fields = ('id',)

    
    def get_dono(self, obj):
        if obj.funcionario:
            return f"{obj.funcionario.nome}"
        return "GLOBAL / LOJA"
    
    get_dono.short_description = "Responsável/Tipo"


