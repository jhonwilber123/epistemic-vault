from src.cache.vault import EpistemicVault
from src.llm.generator import RigorousGenerator
from src.llm.judge import AdmissionJudge
from src.agent.arxiv_tool import ArxivTool

class ScientificAgent:
    """
    El Orquestador: Conecta la Bóveda Epistémica con la Investigación Externa.
    Flujo: Pregunta -> Bóveda -> (Si Miss) -> Arxiv -> Generador -> Juez -> Bóveda
    """
    def __init__(self):
        print("[SISTEMA] Inicializando Agente Científico...")
        self.vault = EpistemicVault()
            
        self.generator = RigorousGenerator()
        self.judge = AdmissionJudge()
        self.search_tool = ArxivTool()

    def process_query(self, user_query: str) -> str:
        print(f"\n==================================================")
        print(f"Usuario: '{user_query}'")
        print(f"==================================================")
        
        # 1. Intentar el caché estricto (Bóveda Epistémica)
        print("[AGENTE] Consultando Bóveda Epistémica...")
        cached_response = self.vault.get(user_query)
        
        if cached_response:
            print("[AGENTE] ¡Conocimiento Validado Encontrado! Devolviendo instantáneamente.")
            return cached_response
            
        print("[AGENTE] Cache Miss. Iniciando investigación rigurosa...")
        
        # 2. Investigar en literatura científica
        context = self.search_tool.search(user_query)
        
        # 3. Preparar prompt para el LLM estricto
        rigorous_prompt = f"""
Basándote ESTRICTAMENTE en el siguiente contexto científico, responde la pregunta del usuario.
Si el contexto no tiene la respuesta, debes indicar FALTA_INFORMACION.

Contexto:
{context}

Pregunta del usuario: {user_query}
"""
        
        # 4. Generar respuesta determinista
        print("[AGENTE] Sintetizando respuesta basada en papers...")
        response = self.generator.generate(rigorous_prompt)
        print(f"\n[GENERADOR] Posible Respuesta:\n{response}\n")
        
        # 5. Pasar por el Juez de Admisión
        print("[AGENTE] Evaluando respuesta generada con el Juez de Admisión...")
        if self.judge.is_cacheable(user_query, response):
            print("[JUEZ] APROBADO. El conocimiento es riguroso y verificable.")
            # 6. Almacenar el nuevo conocimiento en la Bóveda para el futuro
            self.vault.store(user_query, response)
            return response
        else:
            print("[JUEZ] RECHAZADO. La respuesta contiene incertidumbre o rechaza la premisa.")
            # Se la devolvemos al usuario, pero NO la guardamos en la bóveda
            return response
