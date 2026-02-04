i = atividade
j = predecessora(atividade anterior)
p = precedencia

Desempenho médio(dm) = trabalho/tempo
CPM
    duração(D) = trabalho/dm
    ef = es + D
    ls = lf - D
    deltaDm = DmReal - DmPlanejado
    deltaPrazo = trabalho/dmReal - trabalho/dmPlanejado

    custos com cpm
        Kr = custos por unidade de tempo (dia/hora)
        qir = custo do recurso(r) usado na atividade(i) => r pode ser func, maq ou equipamentos

        r pertence a R -> R é lista de recursos
        Custo da atividade(Ci) = somátorio de recursos -> qir * kr * Di ou 
        Ci = somátorio de recursos qir * Kr * trabalho/dm
PERT
    tempo otimista(to) -> to = trabalho/dmOtimista
    tempo mais provavel(tm) -> tm = trabalho/dmMaisProvavel
    tempo pessimista(tp) -> tp = trabalho/dmPessimista

    faixa assimétrica a partir do tempo real (tm):
        tm = tempo_real
        to = tm * (1 - p_otimista)
        tp = tm * (1 + p_pessimista)

    cenários automáticos:
        com histórico (usa deltaDM):
            deltaDM = |dm_real - dm_planejado| / dm_planejado
            conservador -> p_o = deltaDM × 0.5,  p_p = deltaDM × 2.0
            equilibrado -> p_o = deltaDM × 0.75, p_p = deltaDM × 1.5
            agressivo   -> p_o = deltaDM × 1.0,  p_p = deltaDM × 1.0
        
        sem histórico (percentuais fixos):
            conservador -> p_otimista=0.10, p_pessimista=0.30
            equilibrado -> p_otimista=0.15, p_pessimista=0.30
            agressivo   -> p_otimista=0.20, p_pessimista=0.25

    funcionamento do p (percentual de variação):
        p_otimista reduz o tempo real para estimar o cenário otimista
        p_pessimista aumenta o tempo real para estimar o cenário pessimista
        exemplo: tempo_real=100, p_otimista=0.15, p_pessimista=0.30
            to = 85, tm = 100, tp = 130

    como escolher cenários:
        use cenários automáticos (conservador, equilibrado, agressivo)
        com histórico: baseado em deltaDM observado
        sem histórico: usa percentuais fixos do cenário escolhido
        regra de consistência:
            p_pessimista deve ser maior que p_otimista

    tempo esperado por atividade(te) = (to+4tm+tp)/6

    variancia(var^2) = ((tp-to)/6)^2

    desvio padrão = (tp-to)/6

    tempo por projeto(Te) = somátorio de atividades pertencentes cp(caminho crítico) * te,i(atividades)

    variancia(var^2) = somátorio de atividades pertencentes a cp variancia^2 i(atividade) + 2 somátorio de i<j p de i,j * var i * var j

    desvio padrão (dpT)= raiz do somátorio de i pertencente a cp variancia i + 2 somátorio de i<j p ij * variancia i * variancia j

    probabilidade de conclusão até data esperada :
        Td = tempo desejado
        Te = tempo esperado (média)
        dpT = desvio padrão do projeto
        P80 = Te + 0.84 * dpT (80º percentil)
        
        Z = (Td - P80) / dpT
        
        Usa-se P80 em vez de Te para oferecer margem de segurança realista:
        - 80% de confiança de conclusão até P80
        - Evita superestimar prazos com apenas a média (Te)

    custos com PERT
        Ci = custo total aleatório -> só é aleatório porque o tempo tambem é
        Kir = custo de recurso por unidade de tempo
        Di = duração aleatoria

        valor esperado do custo(E): E[Ci] = somátorio de r pertencente a R qir * Kir * E[Di] -> E[Di] é igual a te,i (tempo esperado por atividade)

        variancia(var^2): variancia[Ci](somátorio de r pertencente a R qir*kir)^2 * variancia de Di

        valor esperado do custo do projeto:
            E[Cprojeto] = somátorio de r pertencente a R E[Ci]

        variancia:
            variancia(Cprojeto) = somátorio de i(atividades) pertencentes a CP (Ci) + 2 somátorio i<j pij*dp de i*dp de j

        desvio padrao(dp):
            dp = Somátorio de variancia(Ci) + 2 somátorio i<j pij*dp(Ci)*dp(Cj)

        probabilidade de não estourar orçamento:
            Cd = orçamento desejado

            Zc = (Cd-E[Cprojeto])/dpC