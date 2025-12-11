import requests
from bs4 import BeautifulSoup
import pandas as pd
import time  # Para adicionar um atraso entre requisições, se necessário

# Lista para armazenar os produtos
lista_produtos = []

# URL base para a busca
url_base = 'https://lista.mercadolivre.com.br/'

# Obter o produto desejado do usuário
produto_busca = input('Qual produto você deseja? ')

# Número da página inicial
pagina_atual = 1

while True:
    # Constrói a URL com o parâmetro de paginação
    url_pagina = f'{url_base}{produto_busca}_Desde_{(pagina_atual - 1) * 50 + 1}'
    
    # Realiza a requisição
    resposta = requests.get(url_pagina)
    site = BeautifulSoup(resposta.text, 'html.parser')
    
    # Encontra os produtos na página
    produtos = site.findAll('div', attrs={'class': "andes-card ui-search-result ui-search-result--core andes-card--flat andes-card--padding-16"})
    
    # Se não houver produtos, interrompe o loop
    if not produtos:
        break
    
    # Coleta informações de cada produto
    for produto in produtos:
        titulo = produto.find('h2', attrs={'class': 'ui-search-item__title'})
        link = produto.find('a', attrs={'class': 'ui-search-item__group__element ui-search-link__title-card ui-search-link'})
        real = produto.find('span', attrs={'class': 'andes-money-amount__fraction'})
        centavos = produto.find('span', attrs={'class': 'andes-money-amount__cents andes-money-amount__cents--superscript-24'})
        
        # Adiciona os produtos na lista
        if centavos:
            lista_produtos.append([titulo.text, link['href'], real.text + ',' + centavos.text])
        else:
            lista_produtos.append([titulo.text, link['href'], real.text + ',00'])
    
    print(f'Página {pagina_atual} processada.')
    
    # Incrementa o número da página
    pagina_atual += 1

    # Adiciona um atraso para evitar sobrecarga no servidor (opcional)
    time.sleep(1)

# Cria o DataFrame
listamp = pd.DataFrame(lista_produtos, columns=['Nome', 'Link', 'Preço'])

# Salva o DataFrame em um arquivo CSV
listamp.to_csv('Listamp.csv', index=False)

# Exibe o DataFrame
print(listamp)

