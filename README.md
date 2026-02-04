# chronoX - Simulador de Cronogramas e Análise de Riscos

## 📋 Descrição

**chronoX** é um software profissional de simulação de cronogramas, análise de riscos e planejamento de manutenção preditiva com KPIs futuramente, utilizado por empresas e profissionais do mercado de construção e projetos.

Este repositório apresenta **apenas** as **funções essenciais** do sistema:
- 📊 **Desempenho Médio (DM)** - Análise de produtividade
- 🎯 **PERT** (Program Evaluation and Review Technique) - Estimação estatística de durações
- 📈 **CPM** (Critical Path Method) - Identificação do caminho crítico
- ⚠️ **Análise de Riscos** - Metrificação e classificação simplificada
- 📉 **Simulação de Cenários** - Tomada de decisão baseada em múltiplas perspectivas

## 🔧 Funcionalidades Principais

### 1. **Estimação Automática de Tempos (Faixa Assimétrica)**
O sistema calcula automaticamente tempos otimista, mais provável e pessimista a partir de:
- Tempo real de execução
- Cenários predefinidos (Conservador, Equilibrado, Agressivo)
- Detecção automática de histórico de dados

### 2. **Probabilidade com P80 (80º Percentil)**
Oferece estimativas realistas de conclusão com 80% de confiança, evitando probabilidades irreais.

### 3. **Análise Dinâmica de Gargalos**
Identifica automaticamente:
- Atividades críticas
- Impacto de cada tarefa no cronograma
- Oportunidades de otimização

### 4. **Simulação de Cenários**
Compare diferentes estratégias:
- **Conservador**: Maior margem de segurança
- **Equilibrado**: Balanço entre risco e eficiência
- **Agressivo**: Otimização de recursos

## 📚 Cálculos e Metodologia

Todos os cálculos utilizados estão documentados em **[docs/calculos.md](docs/calculos.md)**:
- Fórmulas de PERT
- Cálculo de P80 (80º percentil)
- Variância e desvio padrão
- Metodologia de cenários com histórico vs sem histórico

## 🚀 Como Usar

### Estrutura do Projeto

```
chronoX/
├── domain/core/
│   ├── pertEngine.py          # Motor PERT com estimações
│   ├── cpmEngine.py           # Análise de caminho crítico
│   ├── dmEngine.py            # Cálculo de desempenho médio
│   └── integratedEngine.py    # Integração de todas as engines
├── tests/
│   ├── test_obra_scenario.py     # Teste com 4 atividades (COM histórico)
│   ├── test_cenario_simples.py   # Teste com 3 atividades (SEM histórico)
│   ├── data/
│   │   ├── obra_scenario.json       # Dados do cenário complexo
│   │   └── cenario_simples.json     # Dados do cenário simples
│   └── test_core_engines.py      # Testes unitários
├── docs/
│   └── calculos.md            # Documentação técnica dos cálculos
└── requirements.txt           # Dependências Python
```

### Executar os Testes

#### **Teste 1: Cenário Complexo (COM Histórico)**
Simula uma obra com 4 atividades sequenciais onde há histórico de execução:

```bash
python tests/test_obra_scenario.py
```

**Saída:**
- Tempos por atividade (Otimista, Mais Provável, Pessimista)
- Custos por cenário
- Análise de probabilidade com P80
- Gargalo identificado automaticamente
- Recomendações de otimização dinâmicas

**Arquivo de configuração:** `tests/data/obra_scenario.json`
- Cenário: Equilibrado
- Atividades: A, B, C, D
- Prazo desejado: 100 dias

#### **Teste 2: Cenário Simples (SEM Histórico)**
Simula uma obra com 3 atividades sem dados históricos prévios:

```bash
python tests/test_cenario_simples.py
```

**Saída:**
- Análise completa similar ao teste 1
- Demonstra como o sistema funciona com dados novos
- Percentuais conservadores (sem histórico)

**Arquivo de configuração:** `tests/data/cenario_simples.json`
- Cenário: Conservador
- Atividades: Fundação, Estrutura, Acabamento
- Prazo desejado: 50 dias

### Personalizar Cenários

Para criar seu próprio cenário, edite ou crie um arquivo JSON em `tests/data/`:

```json
{
  "descricao": "Meu cenário",
  "cenario": "Descrição detalhada do cenário",
  "custo_diario_trabalhador": 90,
  "cenario_variacao": "equilibrado",
  "atividades": [
    {
      "id": 1,
      "nome": "Atividade 1",
      "trabalho": 400,
      "tempo_real": 80,
      "tempo_planejado": 75,
      "recursos_cpm": [{"qir": 2, "kr": 90}],
      "recursos_pert": [{"qir": 2, "kir": 90}]
    }
  ],
  "prazo_desejado_dias": 50
}
```

Depois execute:
```python
from domain.core.integratedEngine import integratedEngine
# Seu código de análise...
```

## 📊 Exemplos de Saída

### Probabilidade de Conclusão
```
Prazo Desejado:    100 dias
P80 Esperado:      84.31 dias
Probabilidade:     100.00%
Classificação:     FOLGA EXCESSIVA
```

### Recomendações de Otimização
```
Exemplo de Otimização:
• Atividade crítica: D (58.2% do tempo)
• Reduzir de 3 para 2 trabalhador(es)
• Economia estimada: R$ 2,823.78
• Impacto no prazo: +3.1 dias (ainda dentro do prazo)
```

## 🔍 Cenários Disponíveis

| Cenário | Com Histórico | Sem Histórico | Uso |
|---------|:-------------:|:-------------:|-----|
| **Conservador** | Δ × 0.5 : Δ × 2.0 | 5% : 10% | Projetos de alto risco |
| **Equilibrado** | Δ × 0.75 : Δ × 1.5 | 15% : 30% | Projeto padrão |
| **Agressivo** | Δ × 1.0 : Δ × 1.0 | 20% : 40% | Projetos com margem |

*Δ = ΔDM (variação entre tempo_real e tempo_planejado)*

## 📖 Documentação Técnica

Para entender os cálculos em detalhes, consulte:
- **[docs/calculos.md](docs/calculos.md)** - Fórmulas completas e explicações

## 🛠️ Dependências

- Python 3.11+
- SciPy (para cálculos estatísticos)

Instale com:
```bash
pip install -r requirements.txt
```

## 📝 Notas

- Os percentuais de risco são **ajustáveis** para cada cenário
- O sistema **detecta automaticamente** se há histórico de execução
- Recomendações de otimização são **dinâmicas** baseadas nos dados
- Todos os cálculos seguem metodologia PERT/CPM consagrada

## � Licença

Este projeto está licenciado sob a **Licença MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## 👤 Autor

chronoX é um software profissional de gestão de cronogramas e riscos.
feito por Samuel Hiroshi Pires Yatabe.

---

**Última atualização:** Fevereiro 2026
