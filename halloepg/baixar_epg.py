import re
import html
import urllib.request
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

# URL exata onde fica a grade horária da HALLO TV
URL = "http://hallo.tv.br/programacao.php"
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
pagina = urllib.request.urlopen(req).read().decode('utf-8', errors='ignore')
soup = BeautifulSoup(pagina, 'html.parser')

texto = soup.get_text(separator="\n")
linhas = [l.strip() for l in texto.split("\n") if l.strip()]

canais = [
    "Hallo Classic", "Hallo Series", "Hallo Anime",
    "Hallo Doc", "Hallo Movies", "Hallo Dorama",
    "Hallo Movies 2", "Hallo Brasil", "Hallo Music"
]

hoje = datetime.now()
amanha = hoje + timedelta(days=1)

xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="HalloEPG">']

for c in canais:
    cid = c.lower().replace(" ", "_")
    xml.append(f'  <channel id="{cid}"><display-name>{html.escape(c)}</display-name></channel>')

canal_atual = None
programas_encontrados = 0

for i, linha in enumerate(linhas):
    # Identifica o canal atual
    if linha in canais:
        canal_atual = linha.lower().replace(" ", "_")
        continue

    if not canal_atual:
        continue

    # Caso 1: O horário está numa linha sozinho (ex: "17:00–18:20") e o título na linha anterior
    match_sozinho = re.match(r"^(\d{2}:\d{2})\s*[–-]\s*(\d{2}:\d{2})$", linha)
    # Caso 2: O título e o horário vieram na mesma linha (ex: "Drama de Estúdio 17:00–18:20")
    match_junto = re.match(r"^(.+?)\s+(\d{2}:\d{2})\s*[–-]\s*(\d{2}:\d{2})$", linha)

    if match_sozinho and i > 0:
        titulo = linhas[i - 1]
        inicio, fim = match_sozinho.groups()
    elif match_junto:
        titulo, inicio, fim = match_junto.groups()
    else:
        continue

    # Evita pegar o nome do canal como título por engano
    if titulo in canais:
        continue

    data_inicio = hoje.strftime("%Y%m%d")
    # Se o programa terminar depois da meia-noite (ex: 23:00–00:30), ajusta a data final para o dia seguinte
    data_fim = amanha.strftime("%Y%m%d") if fim < inicio else data_inicio

    start_str = f"{data_inicio}{inicio.replace(':', '')}00 -0300"
    stop_str = f"{data_fim}{fim.replace(':', '')}00 -0300"

    xml.append(f'  <programme start="{start_str}" stop="{stop_str}" channel="{canal_atual}">')
    xml.append(f'    <title lang="pt">{html.escape(titulo)}</title>')
    xml.append('  </programme>')
    programas_encontrados += 1

xml.append('</tv>')

with open("hallo_epg.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(xml))

print(f"Sucesso! {programas_encontrados} programas salvos em hallo_epg.xml.")
