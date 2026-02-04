from typing import Iterable, Optional, Dict, Any

from .dmEngine import dmEngine

## CPM = caminho crítico médio
#EarlyFinish = ef
#EarlyStart = es
#LateFinish = lf
#LateStart = ls

class cpmEngine:
    @staticmethod
    def calcular_duracao(trabalho: float, dm: dmEngine.DM) -> float:
        return trabalho / dm

    @staticmethod
    def calcular_ef(es: float, duracao: float) -> float:
        return es + duracao

    @staticmethod
    def calcular_ls(lf: float, duracao: float) -> float:
        return lf - duracao

    @staticmethod
    def calcular_delta_dm(dm_real: float, dm_planejado: float) -> float:
        return dm_real - dm_planejado

    @staticmethod
    def calcular_delta_prazo(trabalho: float, dm_real: float, dm_planejado: float) -> float:
        return (trabalho / dm_real) - (trabalho / dm_planejado)

    @staticmethod
    def calcular_custo_atividade(trabalho: float, dm: float, recursos: Iterable[Dict[str, Any]]) -> float:
        """
        Custo da atividade (Ci) = somatório de recursos (qir * Kr * Di)
        Di = trabalho / dm
        """
        duracao = cpmEngine.calcular_duracao(trabalho, dm)
        custo = 0.0
        for recurso in recursos:
            qir = float(recurso.get("qir", 0))
            kr = float(recurso.get("kr", 0))
            custo += qir * kr * duracao
        return custo

    @staticmethod
    def calcular_custo_atividade_planejado_real(
        trabalho: float,
        dm_planejado: float,
        dm_real: float,
        recursos: Iterable[Dict[str, Any]]
    ) -> Dict[str, float]:
        return {
            "custo_planejado": cpmEngine.calcular_custo_atividade(trabalho, dm_planejado, recursos),
            "custo_real": cpmEngine.calcular_custo_atividade(trabalho, dm_real, recursos)
        }

    @staticmethod
    def calcular_cpm(
        atividade: int,
        dm_real: float,
        dm_planejado: float,
        trabalho: float,
        es: float = 0.0,
        lf: Optional[float] = None,
        recursos: Optional[Iterable[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Calcula o CPM (Caminho Crítico Médio) com análise de desvios e custo.

        - duração (D) = trabalho / dm
        - ef = es + D
        - ls = lf - D
        - deltaDm = DmReal - DmPlanejado
        - deltaPrazo = trabalho/dmReal - trabalho/dmPlanejado
        - custo atividade (Ci) = somatório(qir * Kr * D)
        """
        duracao_planejada = cpmEngine.calcular_duracao(trabalho, dm_planejado)
        duracao_real = cpmEngine.calcular_duracao(trabalho, dm_real)

        desvio_duracao = cpmEngine.calcular_delta_dm(dm_real, dm_planejado)
        desvio_prazo = cpmEngine.calcular_delta_prazo(trabalho, dm_real, dm_planejado)

        ef = cpmEngine.calcular_ef(es, duracao_real)
        ls = cpmEngine.calcular_ls(lf, duracao_real) if lf is not None else None

        folga = (lf - ef) if lf is not None else None
        eh_critico = folga == 0 if folga is not None else None

        custos = None
        if recursos is not None:
            custos = cpmEngine.calcular_custo_atividade_planejado_real(
                trabalho, dm_planejado, dm_real, recursos
            )

        return {
            "atividade": atividade,
            "duracao_planejada": duracao_planejada,
            "duracao_real": duracao_real,
            "desvio_duracao": desvio_duracao,
            "desvio_prazo": desvio_prazo,
            "es": es,
            "ef": ef,
            "ls": ls,
            "lf": lf,
            "folga": folga,
            "eh_critico": eh_critico,
            "dm_planejado": dm_planejado,
            "dm_real": dm_real,
            "trabalho": trabalho,
            "custos": custos
        }