# Dashboard Financeiro Pessoal

Aplicativo em Python para importar CSV de banco ou cartão, tratar dados financeiros, salvar em SQLite, visualizar indicadores e gráficos com Plotly, e gerar alertas e previsões.

## Requisitos

- Python 3.11+ recomendado
- Streamlit
- Pandas
- Plotly
- NumPy

## Instalação

1. Abra o terminal no diretório do projeto:

```powershell
cd C:\Users\arirb\OneDrive\Documentos\Projetos\dashboard-financeiro
```

2. Crie e ative o ambiente virtual:

```powershell
python -m venv venv
venv\Scripts\activate
```

3. Instale as dependências:

```powershell
pip install -r requirements.txt
```

## Executar o projeto

```powershell
streamlit run app.py
```

## Funcionalidades

- Upload de CSV com diferentes nomes de colunas
- Tratamento de dados: datas, valores, limpeza, deduplicação e categorização
- Persistência em banco de dados SQLite local
- Dashboard com indicadores financeiros
- Gráficos interativos com Plotly
- Filtros no sidebar por período, categoria, tipo, valor e descrição
- Alertas automáticos de gastos
- Previsão simples para o próximo mês
- Exportação de dados, resumo e alertas em CSV

## Como usar

1. Faça upload de um arquivo CSV.
2. A aplicação extrai e padroniza colunas de data, descrição, valor e categoria.
3. Utilize os filtros na barra lateral para refinar análise.
4. Veja os indicadores, gráficos, alertas e resumo inteligente.
5. Exporte os dados filtrados e relatórios em CSV.

## Melhorias futuras

- Login de usuário e perfil financeiro individual
- Integração com APIs bancárias para importação automática
- Categorização com IA para maior precisão
- Relatórios em PDF e envio por e-mail
- Dashboard em nuvem com acesso remoto
