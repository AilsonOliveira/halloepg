import re
import html
import urllib.request
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

URL = "http://hallo.tv.br"
req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
pagina = urllib.request.urlopen(req).read().decode('utf-8', errors='ignore')
soup = BeautifulSoup(pagina, 'html.parser')

texto = soup.get_text(separator="\n")
linhas = [l.strip() for l in texto.split("\n") if l.strip()]

# 1. Captura a data exata que o site está exibindo (ex: "28/11" e "2026")
data_base = datetime.now() - timedelta(hours=3)  # Horário de Brasília
for linha in linhas[:15]:
    match_data = re.search(r"(\d{2})/(\d{2})", linha)
    if match_data:
        dia, mes = map(int, match_data.groups())
        ano_match = re.search(r"(20\d{2})", linha)
        ano = int(ano_match.group(1)) if ano_match else data_base.year
        data_base = datetime(ano, mes, dia)
        break

canais_info = {
    "Hallo Classic": "http://hallo.tv.br",
    "Hallo Series": "http://hallo.tv.br",
    "Hallo Anime": "http://hallo.tv.br",
    "Hallo Doc": "http://hallo.tv.br",
    "Hallo Movies": "http://hallo.tv.br",
    "Hallo Dorama": "http://hallo.tv.br",
    "Hallo Movies 2": "http://hallo.tv.br",
    "Hallo Brasil": "http://hallo.tv.br",
    "Hallo Music": "http://hallo.tv.br"
}

xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<!DOCTYPE tv SYSTEM "xmltv.dtd">',
    '<tv generator-info-name="HalloEPG" generator-info-url="http://hallo.tv.br">'
]

for nome, logo in canais_info.items():
    cid = nome.lower().replace(" ", "_")
    xml.append(f'  <channel id="{cid}">')
    xml.append(f'    <display-name lang="pt">{html.escape(nome)}</display-name>')
    xml.append(f'    <icon src="{logo}"/>')
    xml.append('  </channel>')

canal_atual = None
programas_encontrados = 0

for i, linha in enumerate(linhas):
    if linha in canais_info:
        canal_atual = linha.lower().replace(" ", "_")
        continue

    if not canal_atual:
        continue

    # Captura horário no formato 17:00–18:20 ou 17:00-18:20
    match_hora = re.match(r"^(\d{2}:\d{2})\s*[–-]\s*(\d{2}:\d{2})$", linha)
    if match_hora and i > 0:
        titulo = linhas[i - 1]
        if titulo in canais_info:
            continue

        inicio, fim = match_hora.groups()
        data_inicio_str = data_base.strftime("%Y%m%d")

        # Se virar a meia-noite (ex: 23:00–00:30), soma 1 dia no término
        if fim < inicio:
            data_fim_str = (data_base + timedelta(days=1)).strftime("%Y%m%d")
        else:
            data_fim_str = data_inicio_str

        start_str = f"{data_inicio_str}{inicio.replace(':', '')}00 -0300"
        stop_str = f"{data_fim_str}{fim.replace(':', '')}00 -0300"

        xml.append(f'  <programme start="{start_str}" stop="{stop_str}" channel="{canal_atual}">')
        xml.append(f'    <title lang="pt">{html.escape(titulo)}</title>')
        xml.append(f'    <desc lang="pt">Programação oficial {html.escape(titulo)} na HALLO TV.</desc>')
        xml.append('  </programme>')
        programas_encontrados += 1

xml.append('</tv>')

with open("hallo_epg.xml", "w", encoding="utf-8") as f:
    f.write("\n".join(xml))

print(f"Data base: {data_base.strftime('%d/%m/%Y')} | Total de programas: {programas_encontrados}")
