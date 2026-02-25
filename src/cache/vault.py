import json
import numpy as np
from sentence_transformers import SentenceTransformer, CrossEncoder
from typing import Optional, Tuple
import hashlib

class EpistemicVault:
    """
    La Bóveda Epistémica: Un Semantic Cache que prioriza la precisión absoluta sobre el recall.
    """
    
    def __init__(self, 
                 embedded_model_name: str = 'all-MiniLM-L6-v2',
                 cross_encoder_name: str = 'cross-encoder/stsb-distilroberta-base',
                 similarity_threshold: float = 0.75, # Bajamos el Bi-Encoder (Recall Stage)
                 strict_rejection_threshold: float = 0.60): # Ajustado para la demo de Módulo 4
                 
        # Almacenamiento "Mock" en memoria RAM
        self._storage = {}
        self.namespace = "epistemic_vault:cache:"
        
        # 1. Recuperador (Bi-Encoder): Rápido, busca similitud semántica gruesa
        print(f"Cargando Bi-Encoder (Recuperador): {embedded_model_name}...")
        self.encoder = SentenceTransformer(embedded_model_name)
        
        # 2. Juez Lógico (Cross-Encoder): Lento pero evalúa equivalencia estructural
        print(f"Cargando Cross-Encoder (Juez): {cross_encoder_name}...")
        self.cross_encoder = CrossEncoder(cross_encoder_name)
        
        self.similarity_threshold = similarity_threshold
        self.strict_rejection_threshold = strict_rejection_threshold

    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calcula la similitud coseno entre dos vectores."""
        dot_product = np.dot(vec1, vec2)
        norm_a = np.linalg.norm(vec1)
        norm_b = np.linalg.norm(vec2)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)

    def get(self, query: str) -> Optional[str]:
        """
        Busca en el caché usando 2 fases: Recuperación (Vectores) y Re-Ranking (Lógica).
        """
        query_embedding = self.encoder.encode(query)
        
        candidates = []
        
        # FASE 1: Recuperación Vectorial (Alto Recall)
        for key, payload_json in self._storage.items():
            if not key.startswith(self.namespace):
                continue
                
            data = json.loads(payload_json)
            cached_embedding = np.array(data['embedding'])
            
            similarity = self._cosine_similarity(query_embedding, cached_embedding)
            
            if similarity >= self.similarity_threshold:
                candidates.append({
                    'cached_query': data['query'],
                    'response': data['response'],
                    'vector_similarity': similarity
                })
                
        if not candidates:
            print(f"[CACHE MISS - FASE 1] Ningún vector superó el umbral base de {self.similarity_threshold}")
            return None
            
        # FASE 2: La Región de Rechazo Estricta (Cross-Encoder)
        best_candidate = None
        best_logical_score = -1.0
        
        for candidate in candidates:
            # El Cross-Encoder evalúa (Query del Usuario, Query en Caché) en conjunto
            score = self.cross_encoder.predict([query, candidate['cached_query']])
            
            if score > best_logical_score:
                best_logical_score = score
                best_candidate = candidate
                
        if best_logical_score >= self.strict_rejection_threshold:
            print(f"[CACHE HIT] Verificado por el Juez Lógico. Score Lógico: {best_logical_score:.4f} (>{self.strict_rejection_threshold})")
            return best_candidate['response']
            
        print(f"[CACHE MISS - FASE 2] Rechazado por el Juez Lógico. Máximo Score: {best_logical_score:.4f} (<{self.strict_rejection_threshold})")
        return None

    def store(self, query: str, response: str) -> None:
        """
        Guarda un nuevo hecho verificado en la Bóveda en memoria.
        """
        embedding = self.encoder.encode(query).tolist()
        
        query_hash = hashlib.md5(query.encode('utf-8')).hexdigest()
        key = f"{self.namespace}{query_hash}"
        
        payload = {
            'query': query,
            'response': response,
            'embedding': embedding
        }
        
        self._storage[key] = json.dumps(payload)
        print(f"[CACHE STORE] Hecho guardado en la Bóveda Epistémica (RAM).")
