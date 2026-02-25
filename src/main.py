import os
import sys
from dotenv import load_dotenv

# Añadir el raíz del proyecto al path para poder importar src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agent.scientific_agent import ScientificAgent

def main():
    print("Iniciando The Epistemic Vault - Módulo 4 (Agente Científico End-to-End)\n")
    load_dotenv()
    
    try:
        agent = ScientificAgent()
    except Exception as e:
        print(f"[ERROR CRÍTICO] Falló la inicialización del Agente Científico.\n{e}")
        return

    # Usamos una pregunta compleja que no esté en la Bóveda inicialmente
    # pero que tenga respuesta clara en literatura física/astronómica reciente.
    query = "¿Cuál es el efecto estimado de la materia oscura en la formación de galaxias espirales según los modelos actuales?"
    
    print("\n\n========[ SIMULACIÓN: PRIMERA CONSULTA (COLD START) ]========")
    print("Esperamos: Cache Miss -> Búsqueda en Arxiv -> Síntesis de LLM -> Almacenamiento.")
    try:
        resultado_frio = agent.process_query(query)
        print(f"\n[SISTEMA] Respuesta Final Entregada al Usuario:\n{resultado_frio}")
    except Exception as e:
        print(f"Error durante Cold Start: {e}")
        return
        
    print("\n\n========[ SIMULACIÓN: SEGUNDA CONSULTA (WARM START) ]========")
    print("Esperamos: Cache Hit (Verificado por Cross-Encoder) -> Retorno instantáneo (Costo LLM $0, Costo API $0).")
    try:
        # Pregunta verbalizada ligeramente distinto para probar la robustez semántica (Fase 1) y lógica (Fase 2)
        query_similar = "¿Cómo afecta la materia oscura a la creación de las galaxias espirales?"
        resultado_caliente = agent.process_query(query_similar)
        print(f"\n[SISTEMA] Respuesta Final Entregada al Usuario:\n{resultado_caliente}")
    except Exception as e:
        print(f"Error durante Warm Start: {e}")

if __name__ == "__main__":
    main()
