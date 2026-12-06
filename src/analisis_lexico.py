import re
try:
    from .database import obtener_conexion
    from .procesamiento import normalizar_texto
except ImportError:
    from database import obtener_conexion
    from procesamiento import normalizar_texto

NEGACIONES = {'no', 'nunca', 'jamas', 'tampoco'}
INTENSIFICADORES = {'muy': 1.5, 'demasiado': 1.7, 'bastante': 1.3, 'sumamente': 1.8, 'poco': -0.7}


def cargar_vocabulario(sector='general'):
    conexion = obtener_conexion()
    try:
        resultados = []
        for tabla, campo in [('palabras_clave', 'palabra'), ('expresiones', 'expresion')]:
            filas = conexion.execute(f'''SELECT p.{campo}, c.codigo, p.puntuacion, p.sector
                FROM {tabla} p JOIN categorias c ON p.categoria_id = c.id
                WHERE p.activo = 1 AND p.sector IN ('general', ?)
                ORDER BY CASE WHEN p.sector = ? THEN 1 ELSE 0 END''', (sector, sector)).fetchall()
            vocabulario = {}
            for fila in filas:
                registro = dict(fila)
                clave = normalizar_texto(registro[campo])
                if clave:
                    registro[campo] = clave
                    vocabulario[clave] = registro
            resultados.append(list(vocabulario.values()))
        return tuple(resultados)
    finally:
        conexion.close()


def clasificar_puntuacion(puntuacion, positivos, negativos):
    if positivos and negativos:
        return 'mixto'
    if positivos:
        return 'positivo'
    if negativos:
        return 'negativo'
    return 'neutro'


def analizar_sentimiento(comentario, sector='general'):
    if not isinstance(comentario, str) or not comentario.strip():
        raise ValueError('El comentario esta vacio.')
    texto = normalizar_texto(comentario)
    palabras, expresiones = cargar_vocabulario(sector)
    entradas = {}
    for filas, campo in [(palabras, 'palabra'), (expresiones, 'expresion')]:
        for fila in filas:
            clave = tuple(fila[campo].split())
            entradas[clave] = (campo, float(fila['puntuacion']))
    longitudes = sorted({len(k) for k in entradas}, reverse=True)
    coincidencias = []
    # Conservar limites antes de eliminar la puntuacion.
    original = re.sub(r'https?://\S+', ' ', comentario)
    for fragmento in re.split(r'[.!?;,:\n]+', original):
        normalizado = normalizar_texto(fragmento)
        normalizado = re.sub(r'\bno (?:solo|solamente)\b', ' ', normalizado)
        for clausula in re.split(r'\b(?:pero|sino|aunque|sin embargo|y|ni)\b', normalizado):
            tokens = clausula.split()
            i = 0
            limite = 0
            while i < len(tokens):
                clave = next((tuple(tokens[i:i+n]) for n in longitudes if i+n <= len(tokens) and tuple(tokens[i:i+n]) in entradas), None)
                if clave is None:
                    i += 1
                    continue
                tipo, valor = entradas[clave]
                contexto = tokens[max(limite, i-4):i]
                if contexto and contexto[-1] in INTENSIFICADORES:
                    valor *= INTENSIFICADORES[contexto[-1]]
                if any(t in NEGACIONES for t in contexto):
                    valor *= -1
                coincidencias.append({'texto': ' '.join(clave), 'tipo': tipo,
                    'sentimiento': 'positivo' if valor > 0 else 'negativo' if valor < 0 else 'neutro',
                    'puntuacion': round(valor, 2)})
                i += len(clave)
                limite = i
    positivos = sum(c['sentimiento'] == 'positivo' for c in coincidencias)
    negativos = sum(c['sentimiento'] == 'negativo' for c in coincidencias)
    puntuacion = round(sum(c['puntuacion'] for c in coincidencias), 2)
    return {'comentario': comentario, 'normalizado': texto,
            'sentimiento': clasificar_puntuacion(puntuacion, positivos, negativos),
            'puntuacion': puntuacion, 'coincidencias': coincidencias,
            'evidencia_lexica': bool(coincidencias)}


if __name__ == '__main__':
    for comentario in ['La comida esta buena', 'La comida no esta buena', 'La comida no esta nada buena', 'La comida no esta mala', 'La atencion fue horrible', 'El servicio fue excelente', 'No me gusto nada', 'La atencion fue buena pero la comida fue horrible']:
        print(analizar_sentimiento(comentario))
