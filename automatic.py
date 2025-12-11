import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import pymysql
import schedule

# Configurações do banco de dados MySQL
db_host = 'localhost'  # Endereço do servidor MySQL
db_user = 'root'  # Usuário do MySQL
db_password = 'leonardo1234'  # Substitua pela senha que você configurou
db_name = 'automaticws'  # Nome do banco de dados que você criou
db_table = 'produtos'  # Nome da tabela onde os dados serão armazenados

# Conectar ao banco de dados e criar tabela se não existir
def conectar_banco():
    conn = pymysql.connect(host=db_host, user=db_user, password=db_password, database=db_name)
    cursor = conn.cursor()
    cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {db_table} (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nome VARCHAR(255),
            link TEXT UNIQUE,
            preco VARCHAR(50),
            data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

# Função para verificar se o produto já está na tabela
def produto_existe(cursor, link):
    cursor.execute(f"SELECT * FROM {db_table} WHERE link = %s", (link,))
    return cursor.fetchone() is not None

# Função de scraping
def realizar_scraping():
    conn = conectar_banco()
    cursor = conn.cursor()

    lista_produtos = []
    url_base = 'https://lista.mercadolivre.com.br/'
    produto_busca = 'redmi'  # Substitua pelo produto desejado
    pagina_atual = 1

    while True:
        url_pagina = f'{url_base}{produto_busca}_Desde_{(pagina_atual - 1) * 50 + 1}'
        resposta = requests.get(url_pagina)
        site = BeautifulSoup(resposta.text, 'html.parser')
        produtos = site.findAll('div', attrs={'class': "andes-card ui-search-result ui-search-result--core andes-card--flat andes-card--padding-16"})

        if not produtos:
            break

        for produto in produtos:
            titulo = produto.find('h2', attrs={'class': 'ui-search-item__title'})
            link = produto.find('a', attrs={'class': 'ui-search-item__group__element ui-search-link__title-card ui-search-link'})['href']
            real = produto.find('span', attrs={'class': 'andes-money-amount__fraction'})
            centavos = produto.find('span', attrs={'class': 'andes-money-amount__cents andes-money-amount__cents--superscript-24'})

            preco = real.text + ',' + (centavos.text if centavos else '00')
            
            # Verificar se o produto já existe no banco de dados
            if not produto_existe(cursor, link):
                lista_produtos.append((titulo.text, link, preco))
            else:
                print(f"Produto já existente: {titulo.text}")

        pagina_atual += 1
        time.sleep(1)

    # Inserir os produtos novos no banco de dados
    for produto in lista_produtos:
        cursor.execute(f'''
            INSERT INTO {db_table} (nome, link, preco) VALUES (%s, %s, %s)
        ''', produto)
    
    conn.commit()
    cursor.close()
    conn.close()

# Agendamento
schedule.every(2).minutes.do(realizar_scraping)

# Loop de execução contínua
while True:
    schedule.run_pending()
    time.sleep(1)
