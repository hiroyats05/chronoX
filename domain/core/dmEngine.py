## DM = desempenho médio

class dmEngine:
    DM = float

    @staticmethod
    def calcular_dm(trabalho: float, tempo: float) -> DM:
        if tempo == 0:
            raise ValueError("tempo não pode ser zero")
        return trabalho / tempo