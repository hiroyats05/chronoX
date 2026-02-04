from typing import Dict, Any, Iterable, Optional, Tuple

from .dmEngine import dmEngine
from .cpmEngine import cpmEngine
from .pertEngine import pertEngine


class integratedEngine:
    @staticmethod
    def calcular_integrado(
        atividade: int,
        trabalho: float,
        tempo_real: float,
        tempo_planejado: Optional[float] = None,
        tempo_otimista: Optional[float] = None,
        tempo_mais_provavel: Optional[float] = None,
        tempo_pessimista: Optional[float] = None,
        cenario: Optional[str] = None,
        es: float = 0.0,
        lf: Optional[float] = None,
        recursos_cpm: Optional[Iterable[Dict[str, Any]]] = None,
        recursos_pert: Optional[Iterable[Dict[str, Any]]] = None,
        precedencias: Optional[Iterable[Tuple[int, int, float]]] = None,
        caminho_critico_ids: Optional[Iterable[int]] = None
    ) -> Dict[str, Any]:
        """
        Integra DM, CPM e PERT em um único cálculo.

        - DM real/planejado via tempo real/planejado
        - CPM usa DM real/planejado
        - PERT usa tempos otimista/mais provável/pessimista
        - Se tempo_planejado não for fornecido, usa tempo_real
        """
        # Se tempo_planejado não for fornecido, usa tempo_real (sem histórico)
        if tempo_planejado is None:
            tempo_planejado = tempo_real
            
        dm_real = dmEngine.calcular_dm(trabalho, tempo_real)
        dm_planejado = dmEngine.calcular_dm(trabalho, tempo_planejado)

        cpm = cpmEngine.calcular_cpm(
            atividade=atividade,
            dm_real=dm_real,
            dm_planejado=dm_planejado,
            trabalho=trabalho,
            es=es,
            lf=lf,
            recursos=recursos_cpm
        )

        if tempo_otimista is None or tempo_mais_provavel is None or tempo_pessimista is None:
            # Usar cenário padrão se não especificado
            cenario_usado = cenario or "equilibrado"
            
            # Calcular delta_dm se temos histórico
            delta_dm_calculado = None
            com_historico = False
            if tempo_planejado > 0 and tempo_real != tempo_planejado:
                delta_dm_calculado = abs(tempo_real - tempo_planejado) / tempo_planejado
                com_historico = True
            
            percentuais = pertEngine.obter_percentuais_cenario(
                cenario_usado,
                com_historico=com_historico,
                delta_dm=delta_dm_calculado
            )
            p_otimista = percentuais["p_otimista"]
            p_pessimista = percentuais["p_pessimista"]

            faixa = pertEngine.estimar_tempos_faixa_assimetrica(
                tempo_real=tempo_real,
                p_otimista=p_otimista,
                p_pessimista=p_pessimista
            )
            tempo_otimista = faixa["to"]
            tempo_mais_provavel = faixa["tm"]
            tempo_pessimista = faixa["tp"]

        pert_atividade = pertEngine.calcular_atividade(
            atividade=atividade,
            trabalho=trabalho,
            dm_otimista=dmEngine.calcular_dm(trabalho, tempo_otimista),
            dm_mais_provavel=dmEngine.calcular_dm(trabalho, tempo_mais_provavel),
            dm_pessimista=dmEngine.calcular_dm(trabalho, tempo_pessimista)
        )

        pert_tempo_projeto = pertEngine.calcular_tempo_projeto(
            [pert_atividade],
            caminho_critico_ids=caminho_critico_ids
        )

        pert_var_projeto = pertEngine.calcular_variancia_projeto(
            [pert_atividade],
            precedencias=precedencias,
            caminho_critico_ids=caminho_critico_ids
        )

        pert_dp_projeto = pertEngine.calcular_dp_projeto(pert_var_projeto)

        pert_custos = None
        if recursos_pert is not None:
            pert_custos = pertEngine.calcular_custos_projeto(
                [pert_atividade],
                {atividade: recursos_pert},
                precedencias=precedencias,
                caminho_critico_ids=caminho_critico_ids
            )

        return {
            "dm": {
                "dm_real": dm_real,
                "dm_planejado": dm_planejado
            },
            "cpm": cpm,
            "pert": {
                "atividade": pert_atividade,
                "tempo_projeto": pert_tempo_projeto,
                "variancia_projeto": pert_var_projeto,
                "dp_projeto": pert_dp_projeto,
                "custos": pert_custos
            }
        }