class AdmissionJudge:
    """
    El Protocolo de Admisión para La Bóveda Epistémica.
    Este juez evalúa si una respuesta generada es digna de ser cacheada (considerada como un 'hecho verificable').
    """

    def __init__(self):
        # Palabras clave que indican que el modelo se rehusó a contestar factualmente
        self.rejection_keywords = [
            "FALTA_INFORMACION",
            "PREMISA_RECHAZADA",
            "No tengo datos suficientes",
            "No tengo información",
            "Como modelo de lenguaje"
        ]

    def is_cacheable(self, question: str, response: str) -> bool:
        """
        Determina si una respuesta dada a una pregunta pasa el umbral de rigor para ser guardada en la base de datos vectorial.
        
        Args:
            question (str): La pregunta original (útil si el juez fuera otro LLM o cross-encoder).
            response (str): La respuesta que se pretende cachear.
            
        Returns:
            bool: True si la respuesta es segura y rigurosa, False si contiene incertidumbre o rechazo.
        """
        
        # Filtro 1: Incertidumbre explícita y rechazos definidos en el prompt
        for keyword in self.rejection_keywords:
            if keyword.lower() in response.lower():
                return False
                
        # Filtro 2: Podría ser una regla de longitud mínima, o ausencia de palabras mitigadoras
        # (e.g. "podría", "quizás", "probablemente").
        uncertainty_modifiers = ["quizás", "tal vez", "probablemente", "podría ser", "parece que"]
        for modifier in uncertainty_modifiers:
            # Implementamos un chequeo básico. En un futuro, el Juez podría ser otro LLM pequeño
            if f" {modifier} " in f" {response.lower()} ":
                return False

        # Si pasa todas las pruebas de rigor, es cacheable.
        return True
