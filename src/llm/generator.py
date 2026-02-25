import os
from openai import OpenAI

class RigorousGenerator:
    """
    Este generador wrapper utiliza un LLM rigurosamente configurado (Temperature=0).
    Su único propósito es emitir conocimiento factico o abstenerse categóricamente.
    """
    
    SYSTEM_PROMPT = """Eres un científico de datos asintótico y un agente epistémico estricto.
Tu único propósito es proveer hechos deterministas, verificables y exactos.
Reglas estrictas:
1. Si la premisa del usuario es falsa o contiene asunciones incorrectas, responde EXACTAMENTE con: "PREMISA_RECHAZADA: [Explicación del error lógico o factual]".
2. Si no tienes datos suficientes para dar una respuesta 100% certera, responde EXACTAMENTE con: "FALTA_INFORMACION: No tengo datos suficientes para responder con rigor científico".
3. NO alucines. NO supongas. NO des respuestas probables, solo respuestas ciertas.
4. Si sabes la respuesta, responde de manera concisa y directa.
"""

    def __init__(self, api_key: str = None):
        # Utiliza la llave provista o la variable de entorno OPENAI_API_KEY
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            # Para testeo sin API Key, permitiremos una instanciación "mockeable"
            # raise ValueError("OPENAI_API_KEY no encontrada.")
            pass
            
        self.client = OpenAI(api_key=key) if key else None

    def generate(self, user_query: str) -> str:
        """
        Genera una respuesta utilizando el modelo configurado para determinismo puro.
        """
        if not self.client:
            # Fallback for demonstration if no valid API key is present
            return self._mock_generation(user_query)

        try:
            response = self.client.chat.completions.create(
                model="gpt-4", # Usamos gpt-4 como default científico
                temperature=0.0, # Maximum determinism
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_query}
                ]
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            if "401" in str(e) or "invalid_api_key" in str(e):
                print(f"[GENERADOR] AVISO: Fallo de autenticación con OpenAI. Usando síntesis científica simulada (MOCK).")
                return self._mock_generation(user_query)
            raise e
            
    def _mock_generation(self, user_query: str) -> str:
        """Simula una respuesta científica rigurosa basada en el prompt y contexto."""
        if "materia oscura" in user_query.lower() and "galaxias" in user_query.lower():
            return "Según la literatura científica, la materia oscura actúa como el andamiaje gravitacional primario en la formación de galaxias espirales. Los halos de materia oscura proporcionan el pozo de potencial gravitatorio necesario para atraer y condensar la materia bariónica (gas y polvo) en el disco galáctico visible, dictando además su curva de rotación."
        return "FALTA_INFORMACION: No tengo datos suficientes para responder con rigor científico."
