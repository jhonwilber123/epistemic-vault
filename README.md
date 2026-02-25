# The Epistemic Vault

**The Epistemic Vault** es una arquitectura avanzada de IA diseñada para resolver la tensión fundamental entre la generación probabilística (LLMs) y la recuperación determinista del conocimiento. 

Este proyecto implementa un **Semantic Cache riguroso** que garantiza cero Falsos Positivos, filtrando alucinaciones y ambigüedades mediante un pipeline de verificación estricto de dos fases.

---

## 🚀 Arquitectura del Sistema

El sistema está compuesto por cuatro módulos principales que interactúan para garantizar la verdad epistémica:

### 1. El Filtro de Entrada (Rigorous Generator & Admission Judge)
*   **`RigorousGenerator`**: Un wrapper sobre la API de OpenAI configurado con `temperature=0.0` y un prompt de sistema inquebrantable que obliga al modelo a generar solo hechos comprobables o admitir falta de información.
*   **`AdmissionJudge`**: Un guardia de seguridad léxico. Inspecciona la respuesta del generador. Si detecta marcadores de incertidumbre (ej. "quizás", "probablemente") o rechazos de premisa (ej. preguntar por "la gravedad cero en la Tierra"), se niega a almacenar la información en La Bóveda. 

### 2. La Región de Rechazo Estricta (El Caché de 2 Fases)
A diferencia de los RAGs tradicionales que sufren de **Errores Tipo I (Falsos Positivos)** al usar similitud de cosenos simple, nuestra bóveda usa un pipeline a prueba de balas:
*   **Fase 1 (Alto Recall - Bi-Encoder)**: Usa `all-MiniLM-L6-v2` con un umbral bajo (`0.75`) para recuperar todos los candidatos semánticamente relacionados.
*   **Fase 2 (Precisión Absoluta - Cross-Encoder)**: Usa `stsb-distilroberta-base`. En lugar de vectores aislados, lee la pregunta del usuario *junto* a la respuesta en caché y puntúa su equivalencia lógica real. Solo con un puntaje mayor a `0.98` permite el codiciado "Cache Hit".

### 3. El Agente Científico (Scientific Agent)
Un orquestador que implementa el patrón "Miss-to-Learn":
1. El usuario hace una pregunta.
2. Si La Bóveda la conoce (Cache Hit), responde al instante y a costo $0.
3. Si es un Cache Miss, el Agente usa `ArxivTool` para buscar literatura científica (papers) en la API pública de Arxiv.
4. Pasa los *abstracts* recuperados al Generador Riguroso para que sintetice una verdad basada exclusivamente en la ciencia.
5. El Juez evalúa la síntesis y, si es perfecta, la almacena en La Bóveda para la eternidad.

---

## ⚙️ Requisitos e Instalación

1. Clona el repositorio e instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. (Opcional) Configura Redis:
   Si deseas correr la bóveda en Redis en lugar la Memoria RAM (Mock Actual), levanta el contenedor:
   ```bash
   docker-compose up -d
   ```
   *Nota: Acuérdate de descomentar la lógica de `redis_client` en `src/cache/vault.py`.*

3. Configura tu API Key:
   Agrega tu clave de OpenAI en un archivo `.env` en la raíz del proyecto.
   ```env
   OPENAI_API_KEY="tu_clave_real_aqui"
   ```

---

## 🔬 Uso y Demostración

Para ver la arquitectura completa en acción, puedes correr el punto de entrada principal del proyecto:

```bash
python src/main.py
```

### Qué verás en la prueba:
El script realizará dos consultas complejas (Cold Start y Warm Start).
1. **Cold Start**: `¿Cuál es el efecto estimado de la materia oscura...?`
   Demostrará un Cache Miss, la extracción de papers reales desde Arxiv, la síntesis científica estricta de OpenAI y su posterior guardado en memoria.
2. **Warm Start**: `¿Cómo afecta la materia oscura...?` 
   Misma pregunta, fraseada distinto. El sistema calculará la matriz semántica de Fase 1, aplicará la lógica deductiva del Cross-Encoder de Fase 2 (Aprobando el Hit) y devolverá el conocimiento instantáneamente sin usar la API de OpenAI ni de Arxiv.

---

## 📊 Experimentos de Medición (Módulo 2)
Si deseas comprobar matemáticamente por qué los umbrales de caché RAG de la industria (`0.85`) son peligrosos y cómo The Epistemic Vault los derrota, corre el banco de pruebas:

```bash
python experiments/measure_precision.py
```
Este script usa un Dataset Trampa `dataset.json` (Ej: *"Uranio-235"* vs *"Uranio Empobrecido"*) para demostrar la supresión total de Falsos Positivos usando Cross-Encoders.
