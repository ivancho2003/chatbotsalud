import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

CHUNK_SIZE = 500
DOCS_DIR = "documentos"


class RAGEngine:
    def __init__(self):
        self.fragmentos = []
        self.vectorizer = None
        self.tfidf_matrix = None

    def cargar_documentos(self):
        textos = []
        if not os.path.exists(DOCS_DIR):
            return textos
        for archivo in sorted(os.listdir(DOCS_DIR)):
            if archivo.endswith(".txt"):
                ruta = os.path.join(DOCS_DIR, archivo)
                with open(ruta, "r", encoding="utf-8") as f:
                    contenido = f.read()
                parrafos = [p.strip() for p in contenido.split("\n\n") if p.strip()]
                for parrafo in parrafos:
                    if len(parrafo) > 50:
                        textos.append(parrafo)
        return textos

    def chunk_texto(self, texto):
        palabras = texto.split()
        chunks = []
        actual = []
        largo = 0
        for palabra in palabras:
            largo += len(palabra) + 1
            if largo > CHUNK_SIZE and actual:
                chunks.append(" ".join(actual))
                actual = [palabra]
                largo = len(palabra)
            else:
                actual.append(palabra)
        if actual:
            chunks.append(" ".join(actual))
        return chunks

    def inicializar(self):
        print("Cargando documentos de salud...")
        textos = self.cargar_documentos()
        print(f"Documentos cargados: {len(textos)} párrafos")

        todos_chunks = []
        for texto in textos:
            todos_chunks.extend(self.chunk_texto(texto))

        self.fragmentos = todos_chunks
        print(f"Indexando {len(self.fragmentos)} fragmentos con TF-IDF...")

        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words=["de", "la", "que", "el", "en", "y", "a", "los", "del", "se",
                        "las", "por", "un", "para", "con", "no", "una", "su", "al",
                        "es", "lo", "como", "más", "o", "pero", "sus", "le", "ya",
                        "este", "entre", "porque", "este", "esta", "estos", "estas"]
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(self.fragmentos)
        print(f"RAG listo: {len(self.fragmentos)} fragmentos indexados")
        return self

    def buscar(self, consulta, n=3):
        if not self.fragmentos:
            return ""

        consulta_vec = self.vectorizer.transform([consulta])
        similitudes = cosine_similarity(consulta_vec, self.tfidf_matrix)[0]
        indices = np.argsort(similitudes)[-n:][::-1]
        contextos = [self.fragmentos[i] for i in indices if similitudes[i] > 0.1]

        return "\n\n".join(contextos) if contextos else ""


rag = RAGEngine()
