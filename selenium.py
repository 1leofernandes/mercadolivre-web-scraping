import requests
from bs4 import BeautifulSoup
import pandas as pd
 
lista_produtos = []
 
url_base = 'https://lista.mercadolivre.com.br/'
 
produto_busca = input('Qual produto você deseja? ')
 
resposta = requests.get(url_base + produto_busca)
 
 
site = BeautifulSoup(resposta.text, 'html.parser')
 
produtos = site.findAll('div', attrs={'class': "andes-card ui-search-result ui-search-result--core andes-card--flat andes-card--padding-16"})
 
for produto in produtos:
 
    titulo = produto.find('h2', attrs={'class': 'ui-search-item__title'})
 
    link = produto.find('a', attrs={'class': 'ui-search-item__group__element ui-search-link__title-card ui-search-link'})
 
    real = produto.find('span', attrs={'class': 'andes-money-amount__fraction'})
    centavos = produto.find('span', attrs={'class': 'andes-money-amount__cents andes-money-amount__cents--superscript-24'})
 
    # print(produto.prettify())
    # print('Título do produto:', titulo.text)
    # print('Link do produto:', link['href'])
    if(centavos):
        lista_produtos.append([titulo.text, link['href'], real.text + ',' + centavos.text])
        # print('Preço do produto: R$', real.text + ',' + centavos.text)
    else:
        lista_produtos.append([titulo.text, link['href'], real.text + ',00'])
        # print('Preço do produto: R$', real.text)
    print('\n')
 
lista = pd.DataFrame(lista_produtos, columns=['Nome', 'Link', 'Preço'])
 
lista.to_csv('Lista.csv', index=False)
 
print(lista)