import sys
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from domain.core.integratedEngine import integratedEngine
from domain.core.pertEngine import pertEngine
from scipy import stats

DATA_PATH = Path(__file__).resolve().parent / "data" / "cenario_simples.json"
with open(DATA_PATH, "r", encoding="utf-8") as f:
    dados = json.load(f)

cenario_variacao = dados.get("cenario_variacao")

atividade_resultados = []
for atividade in dados["atividades"]:
    atividade_resultados.append(
        integratedEngine.calcular_integrado(
            atividade=atividade["id"],
            trabalho=atividade["trabalho"],
            tempo_real=atividade["tempo_real"],
            tempo_planejado=atividade.get("tempo_planejado"),
            cenario=cenario_variacao,
            es=0,
            lf=None,
            recursos_cpm=atividade.get("recursos_cpm", []),
            recursos_pert=atividade.get("recursos_pert", [])
        )
    )

# Cálculo do tempo e custos nos 3 cenários
print("=" * 80)
print("ANÁLISE DE OBRA - CENÁRIO SIMPLES (SEM HISTÓRICO)")
print("=" * 80)
print(f"\n📋 Descrição: {dados.get('descricao')}")
print(f"🎯 Cenário: {dados.get('cenario')}")
print(f"📊 Modelo PERT: {dados.get('cenario_variacao').upper()}")
print(f"💰 Custo diário: R$ {dados.get('custo_diario_trabalhador')}/trabalhador")
print("=" * 80)

# Exibir os percentuais que serão usados
from domain.core.pertEngine import pertEngine
cenario_usado = dados.get("cenario_variacao")
percentuais_com_hist = pertEngine.obter_percentuais_cenario(cenario_usado, com_historico=True, delta_dm=0.1)
percentuais_sem_hist = pertEngine.obter_percentuais_cenario(cenario_usado, com_historico=False, delta_dm=None)
print(f"\n⚙️  PERCENTUAIS DO CENÁRIO '{cenario_usado.upper()}':")
print(f"   Sem histórico: p_o={percentuais_sem_hist['p_otimista']:.2%}, p_p={percentuais_sem_hist['p_pessimista']:.2%}")
print(f"   Com histórico (ex. ΔDM=10%): p_o={percentuais_com_hist['p_otimista']:.2%}, p_p={percentuais_com_hist['p_pessimista']:.2%}")
print("=" * 80)

# Extrair tempos esperados por atividade
atividades_pert = [a["pert"]["atividade"] for a in atividade_resultados]

# Tempos em cada cenário (otimista, mais provável, pessimista)
cenarios = {
    "otimista": [a["pert"]["atividade"]["to"] for a in atividade_resultados],
    "mais_provavel": [a["pert"]["atividade"]["tm"] for a in atividade_resultados],
    "pessimista": [a["pert"]["atividade"]["tp"] for a in atividade_resultados]
}

print("\n1. TEMPOS POR ATIVIDADE")
print("-" * 80)
print(f"{'Atividade':<15} {'Otimista (h)':<15} {'Mais Provável (h)':<18} {'Pessimista (h)':<15}")
print("-" * 80)
atividades_nomes = [a["nome"] for a in dados["atividades"]]
for i, nome in enumerate(atividades_nomes):
    print(f"{nome:<15} {cenarios['otimista'][i]:<15.2f} {cenarios['mais_provavel'][i]:<18.2f} {cenarios['pessimista'][i]:<15.2f}")

# Tempo total (soma sequencial em horas, depois converter para dias)
tempo_total_otimista = sum(cenarios["otimista"]) / 8  # em dias
tempo_total_provavel = sum(cenarios["mais_provavel"]) / 8  # em dias
tempo_total_pessimista = sum(cenarios["pessimista"]) / 8  # em dias

print("\n2. TEMPO TOTAL DO PROJETO")
print("-" * 80)
print(f"Cenário Otimista:       {sum(cenarios['otimista']):.2f}h = {tempo_total_otimista:.2f} dias")
print(f"Cenário Mais Provável:  {sum(cenarios['mais_provavel']):.2f}h = {tempo_total_provavel:.2f} dias")
print(f"Cenário Pessimista:     {sum(cenarios['pessimista']):.2f}h = {tempo_total_pessimista:.2f} dias")

# Custo por atividade (2 trabalhadores × R$90/dia × dias)
print("\n3. CUSTOS POR CENÁRIO")
print("-" * 80)

custos_cenarios = {
    "otimista": 0,
    "mais_provavel": 0,
    "pessimista": 0
}

custo_diario = 2 * dados["custo_diario_trabalhador"]  # 2 trabalhadores × custo diário

for cenario_nome, tempos_horas in cenarios.items():
    custo_total = 0
    print(f"\n{cenario_nome.upper()}:")
    print(f"  {'Atividade':<15} {'Horas':<10} {'Dias':<10} {'Custo':<15}")
    print(f"  " + "-" * 50)
    
    for i, nome in enumerate(atividades_nomes):
        horas = tempos_horas[i]
        dias = horas / 8
        custo_atividade = dias * custo_diario
        custo_total += custo_atividade
        print(f"  {nome:<15} {horas:<10.2f} {dias:<10.2f} R$ {custo_atividade:>12,.2f}")
    
    print(f"  " + "-" * 50)
    print(f"  {'TOTAL':<15} {sum(tempos_horas):<10.2f} {sum(tempos_horas)/8:<10.2f} R$ {custo_total:>12,.2f}")
    custos_cenarios[cenario_nome] = custo_total

# Cálculo de probabilidade usando PERT
print("\n4. ANÁLISE DE PROBABILIDADE (PERT)")
print("-" * 80)

# Calcular tempo esperado e variância do projeto
tempo_esperado_projeto = pertEngine.calcular_tempo_projeto(atividades_pert)
variancia_projeto = pertEngine.calcular_variancia_projeto(atividades_pert)
dp_projeto = pertEngine.calcular_dp_projeto(variancia_projeto)
p80_projeto = pertEngine.calcular_p80(tempo_esperado_projeto, dp_projeto)

# Converter para dias
tempo_esperado_dias = tempo_esperado_projeto / 8
dp_projeto_dias = dp_projeto / 8
p80_projeto_dias = p80_projeto / 8

print(f"\nTempo Esperado (TE):    {tempo_esperado_projeto:.2f}h = {tempo_esperado_dias:.2f} dias")
print(f"Desvio Padrão (σ):      {dp_projeto:.4f}h = {dp_projeto_dias:.4f} dias")
print(f"P80 (80º percentil):    {p80_projeto:.2f}h = {p80_projeto_dias:.2f} dias")

# Probabilidade de concluir usando P80
prazo_desejado_dias = dados.get("prazo_desejado_dias", 100)
prazo_desejado_horas = prazo_desejado_dias * 8

z = (prazo_desejado_horas - p80_projeto) / dp_projeto
probabilidade = stats.norm.cdf(z)

print(f"\n5. PROBABILIDADE DE CONCLUSÃO")
print("-" * 80)
print(f"Prazo Desejado:         {prazo_desejado_dias} dias")
print(f"P80 Esperado:           {p80_projeto_dias:.2f} dias")
print(f"Z-score (P80):          {z:.4f}")
print(f"Probabilidade (P(T ≤ prazo)): {probabilidade * 100:.2f}%")

# Cálculo de folga e classificação de risco
folga_dias = prazo_desejado_dias - p80_projeto_dias
desvio_percentual = (folga_dias / p80_projeto_dias) * 100 if p80_projeto_dias > 0 else 0

# Classificação de risco/prazo
def classificar_risco(prob, folga):
    """Classifica o risco/prazo da obra"""
    if prob <= 0.10:
        return "PRAZO IMPOSSÍVEL"
    elif prob <= 0.20:
        return "RISCO EXTREMO"
    elif prob <= 0.35:
        return "RISCO ALTO"
    elif prob <= 0.50:
        return "RISCO MODERADO"
    elif prob <= 0.65:
        return "PRAZO FRÁGIL"
    elif prob <= 0.80:
        return "PRAZO ACEITÁVEL"
    elif prob <= 0.95:
        return "PRAZO SEGURO"
    else:
        return "FOLGA EXCESSIVA"

classificacao = classificar_risco(probabilidade, folga_dias)

# Preparar dados de atividades para análises subsequentes
tempos_atividades = {}
for i, nome in enumerate(atividades_nomes):
    tempos_atividades[nome] = cenarios["mais_provavel"][i]

tempo_total_provavel_horas = sum(cenarios["mais_provavel"])

# Calcular gargalo (atividade com maior impacto) antes de usar
atividades_sorted = sorted(tempos_atividades.items(), key=lambda x: x[1], reverse=True)
gargalo_nome = atividades_sorted[0][0]
gargalo_horas = atividades_sorted[0][1]
gargalo_percentual = (gargalo_horas / tempo_total_provavel_horas) * 100

print(f"\n{'Análise de Risco/Prazo:'}")
print(f"  Folga:                  {folga_dias:.2f} dias ({desvio_percentual:.2f}%)")
print(f"  Classificação:          {classificacao}")
print(f"  Margem de Segurança:    {probabilidade * 100:.2f}%")

# Análise de esforço excessivo quando probabilidade > 90%
if probabilidade > 0.90:
    print(f"\n{'⚠️  ALERTA DE FOLGA EXCESSIVA:'}")
    print(f"  A probabilidade de conclusão ({probabilidade * 100:.2f}%) está acima de 90%.")
    print(f"  Isso indica que há margem para otimização de recursos.\n")
    
    print(f"{'  ANÁLISE DE ESFORÇO EXCESSIVO:'}")
    print(f"  {'-' * 76}")
    
    # Calcular margem por atividade (quanto tempo sobra se reduzirmos recursos)
    analise_esforco = []
    for nome, horas in tempos_atividades.items():
        dias = horas / 8
        percentual = (horas / tempo_total_provavel_horas) * 100
        
        # Atividades com baixo percentual mas usando recursos podem ser otimizadas
        if percentual < 15:  # Atividades que representam menos de 15% do tempo
            analise_esforco.append({
                "atividade": nome,
                "dias": dias,
                "percentual": percentual,
                "tipo": "Baixo Impacto"
            })
        elif percentual < 30:
            analise_esforco.append({
                "atividade": nome,
                "dias": dias,
                "percentual": percentual,
                "tipo": "Impacto Moderado"
            })
    
    if analise_esforco:
        print(f"  {'Atividade':<12} {'Dias':<12} {'% Tempo':<12} {'Avaliação':<20}")
        print(f"  {'-' * 76}")
        for item in analise_esforco:
            print(f"  {item['atividade']:<12} {item['dias']:<12.2f} {item['percentual']:<11.2f}% {item['tipo']:<20}")
        
        print(f"\n  {'Recomendações de Otimização:'}")
        print(f"  • Considere realocar recursos das atividades de baixo impacto")
        print(f"  • Folga de {folga_dias:.2f} dias permite redução de custos")
        
        # Calcular economia potencial (dinâmico) na atividade com maior impacto
        atividade_gargalo = next((a for a in dados["atividades"] if a["nome"] == gargalo_nome), None)
        if atividade_gargalo:
            recursos_gargalo = atividade_gargalo.get("recursos_cpm", [{}])
            qir_gargalo = recursos_gargalo[0].get("qir", 2) if recursos_gargalo else 2
            recursos_atuais = int(qir_gargalo)
            custo_diario_trabalhador = dados["custo_diario_trabalhador"]
            
            if recursos_atuais > 1:
                economia_potencial = folga_dias * (recursos_atuais - 1) * custo_diario_trabalhador
                
                print(f"\n  {'Exemplo de Otimização:'}")
                print(f"  • Atividade crítica: {gargalo_nome} ({gargalo_percentual:.1f}% do tempo)")
                print(f"  • Reduzir de {recursos_atuais} para {recursos_atuais - 1} trabalhador(es)")
                print(f"  • Economia estimada: R$ {economia_potencial:,.2f}")
                print(f"  • Impacto no prazo: +{(folga_dias * 0.2):.1f} dias (ainda dentro do prazo)")
    else:
        print(f"  Todas as atividades têm impacto significativo no cronograma.")
        print(f"  Considere reduzir recursos proporcionalmente em todas as atividades.")

# Análise de gargalo ou métricas (depende da probabilidade)
if probabilidade < 0.40:
    print(f"\n6. ANÁLISE DE GARGALO (BOTTLENECK)")
    titulo_secao = "GARGALO CRÍTICO"
else:
    print(f"\n6. MÉTRICAS DE ATIVIDADES")
    titulo_secao = "ATIVIDADE MAIS LONGA"

print("-" * 80)

print(f"\n{'Atividade':<12} {'Horas':<12} {'Dias':<12} {'% do Total':<15} {'Impacto':<15}")
print("-" * 80)

for nome, horas in atividades_sorted:
    dias = horas / 8
    percentual = (horas / tempo_total_provavel_horas) * 100
    
    if percentual > 50:
        impacto = "⚠️  CRÍTICO"
    elif percentual > 25:
        impacto = "🔴 ALTO"
    elif percentual > 10:
        impacto = "🟡 MODERADO"
    else:
        impacto = "🟢 BAIXO"
    
    print(f"{nome:<12} {horas:<12.2f} {dias:<12.2f} {percentual:<14.2f}% {impacto:<15}")

print(f"\n{titulo_secao + ':':<30}")
print(f"  Atividade:              {gargalo_nome}")
print(f"  Tempo:                  {gargalo_horas:.2f}h ({gargalo_horas/8:.2f} dias)")
print(f"  Percentual do Total:    {gargalo_percentual:.2f}%")

if probabilidade < 0.40:
    print(f"\n  {'Recomendação CRÍTICA:'}")
    if gargalo_percentual > 70:
        print(f"    ⚠️  CRÍTICO: Esta atividade é o gargalo extremo.")
        print(f"        Aumentar recursos nesta atividade é ESSENCIAL.")
        dias_ganho_necessario = (tempo_esperado_dias - prazo_desejado_dias)
        print(f"        Precisa reduzir em ~{dias_ganho_necessario:.2f} dias.")
    elif gargalo_percentual > 50:
        print(f"    🔴 Esta atividade consome mais de 50% do tempo.")
        print(f"        Otimizações aqui têm alto impacto no cronograma.")
    else:
        print(f"    Balancear recursos entre atividades críticas.")
else:
    print(f"\n  {'Observação:'}")
    print(f"    Esta atividade representa a maior parcela do tempo.")
    print(f"    Cronograma está sob controle (probabilidade: {probabilidade * 100:.2f}%).")
    if gargalo_percentual > 50:
        print(f"    Considere monitorar esta atividade de perto.")

print("\n" + "=" * 80)
print("RESUMO EXECUTIVO")
print("=" * 80)
print(f"Tempo (Otimista):       {tempo_total_otimista:.2f} dias")
print(f"Tempo (Mais Provável):  {tempo_total_provavel:.2f} dias")
print(f"Tempo (Pessimista):     {tempo_total_pessimista:.2f} dias")
print(f"\nCusto (Otimista):       R$ {custos_cenarios['otimista']:,.2f}")
print(f"Custo (Mais Provável):  R$ {custos_cenarios['mais_provavel']:,.2f}")
print(f"Custo (Pessimista):     R$ {custos_cenarios['pessimista']:,.2f}")
print(f"\n📊 PROBABILIDADE (P80):")
print(f"P80 Esperado:           {p80_projeto_dias:.2f} dias")
print(f"Prazo Desejado:         {prazo_desejado_dias} dias")
print(f"Probabilidade:          {probabilidade * 100:.2f}%")
print("=" * 80)
print("=" * 80)
