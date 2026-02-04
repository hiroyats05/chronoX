from typing import Iterable, Dict, Any, Optional, Tuple
import math


class pertEngine:
	@staticmethod
	def obter_percentuais_cenario(
		cenario: str,
		com_historico: bool = False,
		delta_dm: Optional[float] = None
	) -> Dict[str, float]:
		"""
		Retorna percentuais p_otimista e p_pessimista por cenário de variação.

		Cenários disponíveis: "conservador", "equilibrado", "agressivo".

		Com histórico: usa delta_dm com multiplicadores.
		Sem histórico: usa percentuais fixos.
		"""
		cenario_norm = (cenario or "").strip().lower()
		
		if com_historico and delta_dm is not None:
			# Multiplicadores por cenário (com histórico)
			multiplicadores = {
				"conservador": {"m_otimista": 0.5, "m_pessimista": 2.0},
				"equilibrado": {"m_otimista": 0.75, "m_pessimista": 1.5},
				"agressivo": {"m_otimista": 1.0, "m_pessimista": 1.0}
			}
			if cenario_norm not in multiplicadores:
				raise ValueError("cenario inválido. Use: conservador, equilibrado, agressivo")
			
			m = multiplicadores[cenario_norm]
			return {
				"p_otimista": abs(delta_dm) * m["m_otimista"],
				"p_pessimista": abs(delta_dm) * m["m_pessimista"]
			}
		else:
			# Percentuais fixos (sem histórico)
			mapa = {
				"conservador": {"p_otimista": 0.10, "p_pessimista": 0.30},
				"equilibrado": {"p_otimista": 0.15, "p_pessimista": 0.30},
				"agressivo": {"p_otimista": 0.20, "p_pessimista": 0.25}
			}
			if cenario_norm not in mapa:
				raise ValueError("cenario inválido. Use: conservador, equilibrado, agressivo")
			return mapa[cenario_norm]

	@staticmethod
	def estimar_tempos_faixa_assimetrica(
		tempo_real: float,
		p_otimista: float,
		p_pessimista: float
	) -> Dict[str, float]:
		"""
		Estima tempos PERT a partir do tempo real (mais provável)
		usando faixa assimétrica.

		to = tm * (1 - p_otimista)
		tp = tm * (1 + p_pessimista)
		
		Use obter_percentuais_cenario() para calcular p_otimista e p_pessimista.
		"""
		if tempo_real <= 0:
			raise ValueError("tempo_real deve ser maior que zero")
		if p_otimista < 0 or p_pessimista < 0:
			raise ValueError("percentuais não podem ser negativos")

		tm = tempo_real
		to = tm * (1 - p_otimista)
		tp = tm * (1 + p_pessimista)
		return {"to": to, "tm": tm, "tp": tp}
	@staticmethod
	def calcular_to(trabalho: float, dm_otimista: float) -> float:
		return trabalho / dm_otimista

	@staticmethod
	def calcular_tm(trabalho: float, dm_mais_provavel: float) -> float:
		return trabalho / dm_mais_provavel

	@staticmethod
	def calcular_tp(trabalho: float, dm_pessimista: float) -> float:
		return trabalho / dm_pessimista

	@staticmethod
	def calcular_te(to: float, tm: float, tp: float) -> float:
		return (to + 4 * tm + tp) / 6

	@staticmethod
	def calcular_p80(te: float, dp: float) -> float:
		"""Calcula o 80º percentil (P80) do tempo esperado.
		
		P80 = te + 0.84 * sigma
		Oferece 80% de confiança de conclusão até esse tempo.
		"""
		return te + (0.84 * dp)

	@staticmethod
	def calcular_variancia(to: float, tp: float) -> float:
		return ((tp - to) / 6) ** 2

	@staticmethod
	def calcular_dp(to: float, tp: float) -> float:
		return (tp - to) / 6

	@staticmethod
	def calcular_atividade(
		atividade: int,
		trabalho: float,
		dm_otimista: float,
		dm_mais_provavel: float,
		dm_pessimista: float
	) -> Dict[str, Any]:
		to = pertEngine.calcular_to(trabalho, dm_otimista)
		tm = pertEngine.calcular_tm(trabalho, dm_mais_provavel)
		tp = pertEngine.calcular_tp(trabalho, dm_pessimista)
		te = pertEngine.calcular_te(to, tm, tp)
		variancia = pertEngine.calcular_variancia(to, tp)
		dp = pertEngine.calcular_dp(to, tp)

		return {
			"atividade": atividade,
			"to": to,
			"tm": tm,
			"tp": tp,
			"te": te,
			"variancia": variancia,
			"dp": dp,
			"trabalho": trabalho,
			"dm_otimista": dm_otimista,
			"dm_mais_provavel": dm_mais_provavel,
			"dm_pessimista": dm_pessimista
		}

	@staticmethod
	def _filtrar_atividades(
		atividades: Iterable[Dict[str, Any]],
		caminho_critico_ids: Optional[Iterable[int]]
	) -> Dict[int, Dict[str, Any]]:
		atividades_map = {a["atividade"]: a for a in atividades}
		if caminho_critico_ids is None:
			return atividades_map
		return {i: atividades_map[i] for i in caminho_critico_ids if i in atividades_map}

	@staticmethod
	def calcular_tempo_projeto(
		atividades: Iterable[Dict[str, Any]],
		caminho_critico_ids: Optional[Iterable[int]] = None
	) -> float:
		atividades_map = pertEngine._filtrar_atividades(atividades, caminho_critico_ids)
		return sum(a["te"] for a in atividades_map.values())

	@staticmethod
	def calcular_variancia_projeto(
		atividades: Iterable[Dict[str, Any]],
		precedencias: Optional[Iterable[Tuple[int, int, float]]] = None,
		caminho_critico_ids: Optional[Iterable[int]] = None
	) -> float:
		atividades_map = pertEngine._filtrar_atividades(atividades, caminho_critico_ids)
		variancia_total = sum(a["variancia"] for a in atividades_map.values())

		if precedencias:
			for i, j, p in precedencias:
				if i in atividades_map and j in atividades_map:
					dp_i = atividades_map[i]["dp"]
					dp_j = atividades_map[j]["dp"]
					variancia_total += 2 * p * dp_i * dp_j

		return variancia_total

	@staticmethod
	def calcular_dp_projeto(variancia_projeto: float) -> float:
		return math.sqrt(variancia_projeto)

	@staticmethod
	def calcular_z(Td: float, Te: float, dpT: float) -> float:
		if dpT == 0:
			raise ValueError("dpT não pode ser zero")
		return (Td - Te) / dpT

	@staticmethod
	def calcular_custo_atividade(
		recursos: Iterable[Dict[str, Any]],
		duracao_esperada: float
	) -> float:
		custo = 0.0
		for recurso in recursos:
			qir = float(recurso.get("qir", 0))
			kir = float(recurso.get("kir", 0))
			custo += qir * kir * duracao_esperada
		return custo

	@staticmethod
	def calcular_variancia_custo_atividade(
		recursos: Iterable[Dict[str, Any]],
		variancia_duracao: float
	) -> float:
		soma_recursos = 0.0
		for recurso in recursos:
			qir = float(recurso.get("qir", 0))
			kir = float(recurso.get("kir", 0))
			soma_recursos += qir * kir
		return (soma_recursos ** 2) * variancia_duracao

	@staticmethod
	def calcular_custos_projeto(
		atividades: Iterable[Dict[str, Any]],
		recursos_por_atividade: Dict[int, Iterable[Dict[str, Any]]],
		precedencias: Optional[Iterable[Tuple[int, int, float]]] = None,
		caminho_critico_ids: Optional[Iterable[int]] = None
	) -> Dict[str, float]:
		atividades_map = pertEngine._filtrar_atividades(atividades, caminho_critico_ids)

		custo_esperado = 0.0
		variancia_total = 0.0
		dp_map: Dict[int, float] = {}

		for atividade_id, atividade in atividades_map.items():
			recursos = recursos_por_atividade.get(atividade_id, [])
			custo_i = pertEngine.calcular_custo_atividade(recursos, atividade["te"])
			var_i = pertEngine.calcular_variancia_custo_atividade(recursos, atividade["variancia"])
			custo_esperado += custo_i
			variancia_total += var_i
			dp_map[atividade_id] = math.sqrt(var_i)

		if precedencias:
			for i, j, p in precedencias:
				if i in dp_map and j in dp_map:
					variancia_total += 2 * p * dp_map[i] * dp_map[j]

		dpC = math.sqrt(variancia_total)
		return {
			"custo_esperado": custo_esperado,
			"variancia_custo": variancia_total,
			"dp_custo": dpC
		}

	@staticmethod
	def calcular_zc(Cd: float, custo_esperado: float, dpC: float) -> float:
		if dpC == 0:
			raise ValueError("dpC não pode ser zero")
		return (Cd - custo_esperado) / dpC
