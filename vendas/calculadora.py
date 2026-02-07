from .models import DadosTransicionais, RegraRemuneracao, MetaConfig, Funcionario
from decimal import Decimal

class MotorCalculoRemuneracao:
    
    def __init__(self, data_inicio, data_fim, funcionario):
        self.data_inicio = data_inicio
        self.data_fim = data_fim
        self.funcionario = funcionario

       
        self.dados_loja = DadosTransicionais.objects.filter(
            data_inicio=data_inicio,
            data_fim=data_fim,
            funcionario__isnull=True
        ).first()

        
        self.dados_individuais = DadosTransicionais.objects.filter(
            data_inicio=data_inicio,
            data_fim=data_fim,
            funcionario=funcionario
        ).first()

       
        if not self.dados_loja:
            raise ValueError(f"Dados globais da loja não encontrados para o período {data_inicio} a {data_fim}")
        
        
        if funcionario.funcao == 'VENDEDOR' and not self.dados_individuais:
             raise ValueError(f"Dados de venda individual não encontrados para {funcionario.nome}")

        self.regras_remuneracao = RegraRemuneracao.objects.all()
        self.regras_metas = MetaConfig.objects.all()
        
       
        self.resultado_metas = self._calcular_metas()

    def _checar_condicao(self, valor, operador, limite):
        if operador == '=': return valor == limite
        elif operador == '>=': return valor >= limite
        elif operador == '>': return valor > limite
        elif operador == '<=': return valor <= limite
        elif operador == '<': return valor < limite
        return False

    def _calcular_metas(self):
        """Calcula o atingimento das metas da FILIAL (Dados Globais)."""
        resultados = {}
        d = self.dados_loja

        
        ating_prod = (d.venda_total_produtos / d.meta_venda_produtos * 100) if d.meta_venda_produtos else Decimal(0)
        resultados['Meta_Venda_Produtos'] = {
            'atingimento': round(ating_prod, 2),
            'meta_alvo': round(d.meta_venda_produtos, 2),
            'realizado': round(d.venda_total_produtos, 2),
            'batida': ating_prod >= 100
        }

        
        meta_serv_cfg = self.regras_metas.filter(tipo_meta='SERVICOS').first()
        if meta_serv_cfg:
            meta_alvo = d.venda_total_produtos * (meta_serv_cfg.valor_percentual / Decimal(100))
            ating = (d.venda_realizada_servicos / meta_alvo * 100) if meta_alvo else Decimal(0)
            resultados['Meta_Servicos'] = {
                'atingimento': round(ating, 2),
                'meta_alvo': round(meta_alvo, 2),
                'batida': ating >= 100
            }

        
        meta_rent_cfg = self.regras_metas.filter(tipo_meta='RENTABILIDADE').first()
        if meta_rent_cfg:
            ating = d.indice_rentabilidade_filial
            resultados['Meta_Rentabilidade'] = {
                'atingimento': round(ating, 2),
                'batida': self._checar_condicao(ating, meta_rent_cfg.operador, meta_rent_cfg.valor_percentual)
            }

       
        for tipo, campo, label in [
            ('ESTOQUE_FL', d.valor_estoque_fora_linha, 'Meta_Estoque_Fora_Linha'),
            ('ESTOQUE_SG', d.valor_estoque_sem_giro_90dias, 'Meta_Estoque_Sem_Giro')
        ]:
            cfg = self.regras_metas.filter(tipo_meta=tipo).first()
            if cfg:
                ating_perc = (campo / d.valor_estoque_geral * 100) if d.valor_estoque_geral else Decimal(0)
                resultados[label] = {
                    'atingimento_atual': round(ating_perc, 2),
                    'batida': self._checar_condicao(ating_perc, cfg.operador, cfg.valor_percentual)
                }
        
        return resultados

    def calcular_remuneracao_funcionario(self):
        funcionario = self.funcionario
        regras_aplicaveis = self.regras_remuneracao.filter(vinculo=funcionario.funcao)

        comissoes_calculadas = []
        premiacoes_calculadas = []
        comissao_total_liquida_produtos = Decimal(0)

        
        for regra in regras_aplicaveis.filter(tipo='COMISSAO'):
            base_valor = self._obter_base_calculo_valor(regra.base_calculo)
            valor_calculado = base_valor * (regra.quantia / Decimal(100))
            comissoes_calculadas.append({'nome': regra.nome_regra, 'resultado': round(valor_calculado, 2)})
            if 'PRODUTO' in regra.base_calculo.upper():
                comissao_total_liquida_produtos += valor_calculado

        
        metas = self.resultado_metas

        for regra in regras_aplicaveis.filter(tipo='PREMIACAO'):
            base_premio = regra.base_calculo.upper()
            valor_premio = Decimal(0)
            condicao_batida = False

            
            if 'RENTABILIDADE' in base_premio or 'RENTABILIDADE' in regra.nome_regra.upper():
                ating = metas['Meta_Rentabilidade']['atingimento']
                if self._checar_condicao(ating, regra.operador_condicao, regra.limite_atingimento):
                    base_calculo_v = funcionario.base_salarial if 'SALARIAL' in base_premio else comissao_total_liquida_produtos
                    valor_premio = base_calculo_v * (regra.quantia / Decimal(100)) if regra.eh_percentual else regra.quantia
                    condicao_batida = True

            
            elif 'ESTOQUE' in base_premio or 'ESTOQUE' in regra.nome_regra.upper():
                
                chave_meta = 'Meta_Estoque_Fora_Linha' if 'FL' in regra.nome_regra.upper() else 'Meta_Estoque_Sem_Giro'
                ating = metas[chave_meta]['atingimento_atual']
                
                if self._checar_condicao(ating, regra.operador_condicao, regra.limite_atingimento):
                    valor_premio = funcionario.base_salarial * (regra.quantia / Decimal(100)) if regra.eh_percentual else regra.quantia
                    condicao_batida = True

           
            elif 'COMISSÃO LÍQUIDA' in base_premio or 'BASE SALARIAL' in base_premio:
                ating_venda = metas['Meta_Venda_Produtos']['atingimento']
                if self._checar_condicao(ating_venda, regra.operador_condicao, regra.limite_atingimento):
                    base_calculo_v = funcionario.base_salarial if 'BASE SALARIAL' in base_premio else comissao_total_liquida_produtos
                    valor_premio = base_calculo_v * (regra.quantia / Decimal(100)) if regra.eh_percentual else regra.quantia
                    condicao_batida = True

            if condicao_batida:
                premiacoes_calculadas.append({
                    'nome': regra.nome_regra,
                    'resultado': round(valor_premio, 2)
                })

        total_c = sum(item['resultado'] for item in comissoes_calculadas)
        total_p = sum(item['resultado'] for item in premiacoes_calculadas)

        return {
            'funcionario': funcionario.nome,
            'funcao': funcionario.funcao,
            'remuneracao_bruta': round(total_c + total_p, 2),
            'comissao_total': round(total_c, 2),
            'premio_total': round(total_p, 2),
            'metas_atingimento': metas,
            'comissoes_detalhe': comissoes_calculadas,
            'premiacoes_detalhe': premiacoes_calculadas
        }

    def _obter_base_calculo_valor(self, base_nome):
        """Mapeia o nome da base no Admin para o valor real nos Dados Individuais."""
        d = self.dados_individuais
        if not d: return Decimal(0)
        
        nome = base_nome.upper().strip()
        if 'GRUPO 01' in nome: return d.venda_produtos_grupo_01
        if 'GRUPO 02' in nome: return d.venda_produtos_grupo_02
        if 'SERVIÇOS' in nome: return d.venda_realizada_servicos
        return Decimal(0)