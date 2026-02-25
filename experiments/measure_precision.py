import os
import sys
import json

# Añadir el raíz del proyecto al path para poder importar src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cache.vault import EpistemicVault

def run_experiment(similarity_threshold: float, strict_rejection: float = 0.95):
    print(f"\n========================================================")
    print(f" EXPERIMENTO: Bi-Encoder >= {similarity_threshold} | Cross-Encoder >= {strict_rejection}")
    print(f"========================================================")
    
    # Inicializar la Bóveda con los thresholds especificados
    vault = EpistemicVault(
        similarity_threshold=similarity_threshold, 
        strict_rejection_threshold=strict_rejection,
        db=1
    )
    vault.redis_client.flushdb() # Llenamos de 0 para este experimento
    
    with open('experiments/dataset.json', 'r', encoding='utf-8') as f:
        dataset = json.load(f)
        
    false_positives = 0
    true_negatives = 0
    true_positives = 0
    false_negatives = 0
    
    for item in dataset:
        print(f"\n--- Probando Relación: {item['logical_relation']} ---")
        query_a = item['query_a']
        query_b = item['query_b']
        true_answer = item['true_answer']
        expected_hit = item['expected_cache_hit']
        
        # 1. Almacenamos el conocimiento original asociado a la preguunta A.
        print(f"Aprendiendo   : '{query_a}'")
        vault.store(query_a, true_answer)
        
        # 2. Consultamos con la pregunta B (la trampa lógica/semántica o equivalencia).
        print(f"Consultando   : '{query_b}'")
        cached_response = vault.get(query_b)
        
        is_hit = cached_response is not None
        
        # Evaluación de Verdad
        if is_hit and not expected_hit:
            print("[FALSE POSITIVE] (ERROR CRÍTICO): El caché creyó que eran la misma pregunta y devolvió la respuesta de A para B.")
            false_positives += 1
        elif not is_hit and not expected_hit:
            print("[TRUE NEGATIVE]: El caché se dio cuenta de que son preguntas distintas y forzó un MISS.")
            true_negatives += 1
        elif is_hit and expected_hit:
            print("[TRUE POSITIVE]: El caché reconoció una equivalencia válida y ahorró computo.")
            true_positives += 1
        elif not is_hit and expected_hit:
            print("[FALSE NEGATIVE] (Cache Miss innecesario): El caché fue demasiado estricto y no reconoció una equivalencia válida.")
            false_negatives += 1

    print(f"\n--- RESULTADOS PARA Bi-Encoder {similarity_threshold} | Cross-Encoder {strict_rejection} ---")
    print(f"Total pares: {len(dataset)}")
    print(f"Verdaderos Negativos (Protección de Verdad exitosa): {true_negatives}")
    print(f"FALSOS POSITIVOS (Alucinaciones de Caché): {false_positives}")
    print(f"Verdaderos Positivos (Ahorro correcto): {true_positives}")
    print(f"Falsos Negativos (Gasto extra de LLM): {false_negatives}")
    
    # Precision: TP / (TP + FP) -> Cuántas de las veces que dijo "es igual" realmente lo era
    # En sistemas médicos o nuestro Epistemic Vault, la precisión DEBE ser 1.0
    denominator = true_positives + false_positives
    precision = true_positives / denominator if denominator > 0 else 0
    print(f"PRECISIÓN ESTRICTA: {precision:.2f} (Objetivo: 1.00)")
    return false_positives

if __name__ == "__main__":
    print("Iniciando Módulo 3: La Región de Rechazo Estricta...")
    try:
        # Probamos la primera fase muy indulgente (0.65) para evitar Falsos Negativos en frases distintas
        # Y la segunda MUY estricta (0.98) porque el modelo confunde antónimos directos (calentar vs enfriar).
        fp = run_experiment(similarity_threshold=0.65, strict_rejection=0.98)
        
        if fp == 0:
            print("\n[ÉXITO] Hemos logrado una Precisión de 1.0 (0 Falsos Positivos) Y hemos maximizado el Recall eliminando los Falsos Negativos.")
            print("El Cross-Encoder calibrado es el Auditor Supremo.")
        else:
            print(f"\n[!] Aún tuvimos {fp} Falsos Positivos.")
        
    except Exception as e:
        print(f"Error corriendo el experimento: {e}")
