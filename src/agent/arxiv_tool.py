import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

class ArxivTool:
    """
    Herramienta simple para buscar papers en Arxiv vía su API pública.
    """
    def __init__(self, max_results: int = 3):
        self.base_url = 'http://export.arxiv.org/api/query?'
        self.max_results = max_results

    def search(self, query: str) -> str:
        """Busca papers y retorna un resumen consolidado de los abstracts."""
        print(f"[ARXIV TOOL] Buscando literatura científica sobre: '{query}'...")
        
        # Formatear la query para la URL
        safe_query = urllib.parse.quote(query)
        url = f"{self.base_url}search_query=all:{safe_query}&start=0&max_results={self.max_results}"

        try:
            response = urllib.request.urlopen(url)
            xml_data = response.read()
            root = ET.fromstring(xml_data)
            
            # Namespace de Atom/Arxiv
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', ns)
            
            if not entries:
                return "No se encontraron papers relevantes en Arxiv para esta consulta."
                
            papers_context = "Contexto científico recuperado de Arxiv:\n\n"
            for i, entry in enumerate(entries, 1):
                title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
                summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
                papers_context += f"Paper {i}:\nTítulo: {title}\nAbstract: {summary}\n\n"
                
            return papers_context
            
        except Exception as e:
            return f"Error consultando Arxiv: {str(e)}"
