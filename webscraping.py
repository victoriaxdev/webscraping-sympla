# Bibliotecas
import requests
from bs4 import BeautifulSoup
import sqlite3

# Request
url = "https://www.sympla.com.br/eventos/rio-de-janeiro-rj"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, headers=headers)

if response.status_code != 200:
    print("Erro ao acessar página:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")

# Scraping
cards = soup.find_all("div", class_="pn67h18")

eventos = []

for card in cards:
    try:
        nome = card.find("h3").get_text(strip=True)
        local = card.find("p").get_text(strip=True)

        data = card.find(
            "div",
            class_="qtfy415 qtfy413 qtfy416"
        ).get_text(strip=True)

        eventos.append((nome, data, local))

    except Exception as erro:
        print(erro)

# Remoção de duplicados
eventos = list(set(eventos))

# Banco de Dados
conexao = sqlite3.connect("eventos.db")
cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    tipo TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS DadosEventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_evento INTEGER,
    data TEXT,
    localizacao TEXT,
    FOREIGN KEY (id_evento) REFERENCES Eventos(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Metadados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_evento INTEGER,
    metadado TEXT,
    FOREIGN KEY (id_evento) REFERENCES Eventos(id)
)
""")

# Função de classificação do tipo de evento
def classificar_tipo(nome):
    nome = nome.lower()

    if any(p in nome for p in [
        "música", "violões", "concerto",
        "orquestra", "symphonic", "rock",
        "bee gees", "pearl jam"
    ]):
        return "Música"

    elif "cabaret" in nome or "teatro" in nome:
        return "Teatro"

    elif "circo" in nome:
        return "Arte Circense"

    elif "festival" in nome:
        return "Festival"

    elif "curso" in nome or "aula" in nome:
        return "Educacional"

    elif any(p in nome for p in ["show", "festa"]):
        return "Evento Musical"

    else:
        return "Outros"

# Função de metadados do local do evento
def gerar_metadado(nome, local):
    texto = (nome + " " + local).lower()

    if any(p in texto for p in [
        "arena",
        "parque",
        "praia",
        "jardim",
        "areninha",
        "circo"
    ]):
        return "Ao ar livre"

    return "Ambiente fechado"

# Inserção de dados no banco
for nome, data, local in eventos:

    tipo = classificar_tipo(nome)
    metadado = gerar_metadado(nome, local)

    cursor.execute(
        "INSERT INTO Eventos (nome, tipo) VALUES (?, ?)",
        (nome, tipo)
    )

    id_evento = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO DadosEventos (id_evento, data, localizacao)
        VALUES (?, ?, ?)
        """,
        (id_evento, data, local)
    )

    cursor.execute(
        """
        INSERT INTO Metadados (id_evento, metadado)
        VALUES (?, ?)
        """,
        (id_evento, metadado)
    )

# Commit no banco
conexao.commit()

# CONSULTA 1 - dados completos dos eventos
cursor.execute("""
SELECT
e.nome,
e.tipo,
d.data,
d.localizacao
FROM Eventos e
INNER JOIN DadosEventos d
ON e.id = d.id_evento
""")

for linha in cursor.fetchall():
    print(linha)

# CONSULTA 2 - 2 primeiros eventos por data
cursor.execute("""
SELECT
e.nome,
d.data,
d.localizacao
FROM Eventos e
INNER JOIN DadosEventos d
ON e.id = d.id_evento
ORDER BY d.data ASC
LIMIT 2
""")

for linha in cursor.fetchall():
    print(linha)

# CONSULTA 3 - eventos do Rio de Janeiro
cursor.execute("""
SELECT
e.nome,
d.data,
d.localizacao
FROM Eventos e
INNER JOIN DadosEventos d
ON e.id = d.id_evento
WHERE LOWER(d.localizacao) LIKE '%rio de janeiro%'
""")

for linha in cursor.fetchall():
    print(linha)

# CONSULTA 4 - eventos ao ar livre
cursor.execute("""
SELECT
e.nome,
m.metadado
FROM Eventos e
INNER JOIN Metadados m
ON e.id = m.id_evento
WHERE LOWER(m.metadado) = 'ao ar livre'
""")

for linha in cursor.fetchall():
    print(linha)

# CONSULTA 5 - todos os metadados
cursor.execute("""
SELECT
e.nome,
m.metadado
FROM Eventos e
INNER JOIN Metadados m
ON e.id = m.id_evento
""")

for linha in cursor.fetchall():
    print(linha)

# Fechamento do banco
conexao.close()