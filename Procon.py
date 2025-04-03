# Importando as bibliotecas necessarias
from sqlalchemy import create_engine
import pandas as pd
import numpy as np
import requests
import plotly.express as px
import streamlit as st
import plotly.graph_objects as go
import secrets
import altair as alt
import time

from cria_imagens import *
import streamlit as st
from fpdf import FPDF
import base64
from gerar_pdf import PDF
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import plotly.express as px
from greenlet import getcurrent
import MySQLdb
import jwt
import kaleido
from PIL import Image

from gerar_relatorio_geral_imagens import *

from novas_querys import *
alt.renderers.set_embed_options(actions=False)
# setando a configuração da pagina
st.set_page_config(layout="wide", page_title="Procon Uberlandia")


#@st.cache_data
def converte_csv(df):
    return df.to_csv(index=False).encode("utf-8")


def local_css(file_name):
    with open(file_name) as f:
        st.markdown("<style>{}</style>".format(f.read()), unsafe_allow_html=True)


local_css("styles.css")

conn = st.connection("mysql", type="sql")
conn2 = st.connection("mysql_2", type="sql")


#################################################
####### Construindo os filtros ##################
#################################################
#####################################
########Criando o dash###############
#####################################
left_co, cent_co, last_coco = st.columns([1, 1, 1])
caminho_imagens_uberlandia = "imagens/Logos PROCON-02 4.svg"
with cent_co:
    st.image(caminho_imagens_uberlandia)


df_data = conn.query(query_datas(), ttl=600)

with last_coco:

    data_filtro = st.date_input(
        "Selecione um período",
        (df_data["menor_data"].min(), df_data["maior_data"].max()),
        format="DD/MM/YYYY",
    )

##################


@st.dialog(
    "Usuário não autorizado",
    width="large",
)
def auth_dialog():
    st.write(
        "Caso deseje solicitar acesso entre em contato com procon@uberlandia.mg.gov.br"
    )
    st.button("Sair")
    st.stop()

    # Atalho para comentar várias linhas no Visual Studio:
    # Selecione as linhas que deseja comentar e pressione `Ctrl + K, Ctrl + C` para comentar.
    # Para descomentar, pressione `Ctrl + K, Ctrl + U`.
try:
    session = st.query_params["session"]
    # session = jwt.encode({"session": session}, "38c0d94037434816b99f51ea5051ffea", algorithm="HS256")
    session = jwt.decode(
        session, "38c0d94037434816b99f51ea5051ffea", algorithms="HS256"
    )
    print(session)
    user_authenticated = conn.query(validate_user_session(session["session"]))
    print(user_authenticated)
except:
    auth_dialog()


if len(user_authenticated) == 0:
    auth_dialog()

if len(data_filtro) < 2:

    with st.spinner("Esperando uma segunda data..."):
        time.sleep(5)

else:
    st.markdown("#")
    ############################################################################################################################################
    st.header("Processos Registrados")
    n_reclamacao_individual_aberta = conn.query(
        query_conta_processo_aberto(
            "(20)", data_filtro[0], data_filtro[1], "process_individual"
        ),
        ttl=600,
    )
    n_processos_administrativo_aberta = conn.query(
        query_conta_processo_aberto(
            "(2, 263, 268)", data_filtro[0], data_filtro[1], "process_administrative"
        ),
        ttl=600,
    )
    n_simpels_consulta_aberta = conn.query(
        query_conta_processo_aberto(
            "(150)", data_filtro[0], data_filtro[1], "process_simple_query"
        ),
        ttl=600,
    )
    n_reclamacao_denuncia_aberta = conn.query(
        query_conta_processo_aberto(
            "(3)", data_filtro[0], data_filtro[1], "process_report"
        ),
        ttl=600,
    )
    n_begociacao_aberta = conn.query(
        query_conta_processo_aberto(
            "(151)", data_filtro[0], data_filtro[1], "process_debt_negotiation"
        ),
        ttl=600,
    )

    tipo_processo_aberta = pd.concat(
        [
            n_reclamacao_individual_aberta,
            n_simpels_consulta_aberta,
            n_reclamacao_denuncia_aberta,
            n_begociacao_aberta,
        ]
    )

    col11, col12, col13, col14, col15 = st.columns(
        5, vertical_alignment="bottom", gap="large"
    )

    def display_metric(metric_name, data_series):
        if not data_series.empty and all(
            isinstance(val, (int, float, str, type(None))) for val in data_series
        ):
            st.metric(metric_name, data_series)
        else:
            # Se o DataFrame ou Series estiver vazio, exibe a métrica com valor 0
            st.metric(metric_name, 0)

    with col11:
        display_metric(
            "Nº de Reclamações Individuais",
            n_reclamacao_individual_aberta["Numero de Processos"],
        )
    with col12:
        display_metric(
            "Nº de Processos Administrativos",
            n_processos_administrativo_aberta["Numero de Processos"],
        )
    with col13:
        display_metric(
            "Nº de Simples Consultas", n_simpels_consulta_aberta["Numero de Processos"]
        )
    with col14:
        display_metric(
            "Nº de Denúncias", n_reclamacao_denuncia_aberta["Numero de Processos"]
        )
    with col15:
        display_metric("Nº de Negociações", n_begociacao_aberta["Numero de Processos"])

    st.header("Processos Atuais")
    n_reclamacao_individual = conn.query(
        query_conta_processo_especifico(
            2, "process_individual"
        ),
        ttl=600,
    )
    n_processos_administrativo = conn.query(
        query_conta_processo_especifico(
            1, "process_administrative"
        ),
        ttl=600,
    )
    n_simpels_consulta = conn.query(
        query_conta_processo_especifico(
            3, "process_simple_query"
        ),
        ttl=600,
    )
    n_reclamacao_denuncia = conn.query(
        query_conta_processo_especifico(
            6, "process_report"
        ),
        ttl=600,
    )
    n_begociacao = conn.query(
        query_conta_processo_especifico(
            4, "process_debt_negotiation"
        ),
        ttl=600,
    )

    tipo_processo = pd.concat(
        [
            n_reclamacao_individual,
            n_simpels_consulta,
            n_reclamacao_denuncia,
            n_begociacao,
        ]
    )

    col11, col12, col13, col14, col15 = st.columns(
        5, vertical_alignment="bottom", gap="large"
    )

    with col11:
        display_metric(
            "Nº de Reclamações Individuais",
            n_reclamacao_individual["Numero de Processos"],
        )
    with col12:
        display_metric(
            "Nº de Processos Administrativos",
            n_processos_administrativo["Numero de Processos"],
        )
    with col13:
        display_metric(
            "Nº de Simples Consultas", n_simpels_consulta["Numero de Processos"]
        )
    with col14:
        display_metric("Nº de Denúncias", n_reclamacao_denuncia["Numero de Processos"])
    with col15:
        display_metric("Nº de Negociações", n_begociacao["Numero de Processos"])

    origem_processo = conn.query(
        querry_origem_processo(data_filtro[0], data_filtro[1]), ttl=600
    )

    fig_origem_2 = cria_grafico_pizza_plotly(
        origem_processo["Origem"],
        origem_processo["Numero de Processos"],
        "Processos por origem",
        altura=410,
    )
    
    fig_origem = cria_grafico_pizza(
        origem_processo,
        "Numero de Processos",
        "Origem",
        "Processos por origem",
        80,
        "middle",
    )


    fig_tipo_processo = criar_grafico_horizontal(
        tipo_processo,
        "Numero de Processos",
        "Tipo de Processo",
        "Tipos de Processo",
        altura_personalizada=True,
        altura=400,
    )

    col21, col22 = st.columns(2)
    with col22:
        st.plotly_chart(fig_origem_2, use_container_width=True)
    with col21:
        st.altair_chart(fig_tipo_processo, use_container_width=True)

    acordos_celebrados = conn.query(
        acordos_celebrados_por_tipo_de_processo(data_filtro[0], data_filtro[1]), ttl=600
    )
    

    st.header("Acordos Celebrados")
    col1, col2, col3, col4, col5 = st.columns(
        5, vertical_alignment="bottom", gap="large")
    
    with col1:
        total_reclamacoes_individuais = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Reclamação Individual"]["Processos"].sum()
        total_reclamacoes_individuais_series = pd.Series([total_reclamacoes_individuais])

        display_metric(
            "Reclamações Individuais",
            total_reclamacoes_individuais_series,
        )

    with col2:
        total_processos_administrativos = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Processo Administrativo"]["Processos"].sum()
        total_processos_administrativos_series = pd.Series([total_processos_administrativos])

        display_metric(
            "Processos Administrativos",
            total_processos_administrativos_series,
        )
    
    with col3:
        total_simples_consultas = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Simples Consulta"]["Processos"].sum()
        total_simples_consultas_series = pd.Series([total_simples_consultas])

        display_metric(
            "Simples Consultas",
            total_simples_consultas_series,
        )
    
    with col4:
        total_denuncias = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Demanda"]["Processos"].sum()
        total_denuncias_series = pd.Series([total_denuncias])

        display_metric(
            "Demanda",
            total_denuncias_series,
        )
    
    with col5:
        total_negociacoes = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Negociação de Dívida"]["Processos"].sum()
        total_negociacoes_series = pd.Series([total_negociacoes])

        display_metric(
            "Negociação de Dívida",
            total_negociacoes_series,
        )

    
    fig_acordos_celebrados = criar_grafico_horizontal_segmento(
        acordos_celebrados,
        "Processos",
        "Tipo de Processo",
        "Acordos Celebrados",
        "Origem",
        "Origem",
        220,
        True,
        300,
        700
    )

    with st.container(height=320, border=False):
        st.altair_chart(fig_acordos_celebrados, use_container_width=True)

    audiencias = conn.query(
        audiencias_por_status(data_filtro[0], data_filtro[1]), ttl=600
    )
    audiencias = audiencias[audiencias["Status"] != "Feriado"]

    fig_audiencias = criar_grafico_horizontal(
        audiencias,
        "Audiências",
        "Status",
        "Audiências",
        altura_personalizada=True,
        altura=400,
    )

    with st.container(height=400, border=False):
        st.altair_chart(fig_audiencias, use_container_width=True)
    

    audiencias_ata = conn.query(
        audiencias_por_ata(data_filtro[0], data_filtro[1]), ttl=600
    )
    audiencias_ata["Ata de Audiência"] = audiencias_ata["Ata de Audiência"].str.replace(
        "Ata - ", "", regex=False
    )

    
    fig_audiencias_ata = criar_grafico_horizontal(
        audiencias_ata,
        "Número de Audiências",
        "Ata de Audiência",
        "Audiências por Ata",
        altura_personalizada=True,
        altura=400,
    )

    with st.container(height=400, border=False):
        st.altair_chart(fig_audiencias_ata, use_container_width=True)

    classifica = conn.query(querry_classifica(data_filtro[0], data_filtro[1]), ttl=600)

    classifica["all"] = "Classificações"
    fig_classifica = cria_tree_map(
        classifica,
        [
            "all",
            "Classificação 1",
            "Classificação 2",
            "Classificação 3",
            "Classificação 4",
        ],
        "Total",
        1000,
    )

    with st.container(height=1000, border=False):
        st.plotly_chart(fig_classifica, use_container_width=True)

    classifica2 = conn.query(
        query_classificacao_empresa(data_filtro[0], data_filtro[1]),
    )

    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        selecao1 = st.selectbox("Selecione a classificação 1", ["Todos"] + list(classifica2["Classificação 1"].unique()))
        if selecao1 != "Todos":
            classifica2 = classifica2[classifica2["Classificação 1"] == selecao1]
            classifica2 = classifica2.drop(columns=["Classificação 1"])
    
    with col2:
        selecao2 = st.selectbox("Selecione a classificação 2", ["Todos"] + list(classifica2["Classificação 2"].unique()))
        if selecao2 != "Todos":
            classifica2 = classifica2[classifica2["Classificação 2"] == selecao2]
            classifica2 = classifica2.drop(columns=["Classificação 2"])
    
    with col3:
        selecao3 = st.selectbox("Selecione a classificação 3", ["Todos"] + list(classifica2["Classificação 3"].unique()))
        if selecao3 != "Todos":
            classifica2 = classifica2[classifica2["Classificação 3"] == selecao3]
            classifica2 = classifica2.drop(columns=["Classificação 3"])
    
    with col4:
        selecao4 = st.selectbox("Selecione o tipo de processo", ["Todos"] + list(classifica2["Tipo de Processo"].unique()))
        if selecao4 != "Todos":
            classifica2 = classifica2[classifica2["Tipo de Processo"] == selecao4]
            

    with st.container(height=600, border=False):
        classifica2.index += 1

        st.dataframe(
            classifica2,
            height=600,
            use_container_width=True,
        )

        classificacao_unicos = classifica["Classificação 1"].unique()

    st.header("Processos por Mês/Dia/Hora")

    def juntar_colunas(row):
        return row["dia_da_semana"] + " " + row["nome_dia"]

    selecao_1_temp = st.selectbox(
        "Selecione a origem dos processos por mês", ("Por origem", "Todas as origens")
    )

    reclamacoes_mes = conn.query(querry_reclamacoes_por_mes(), ttl=600)
    reclamacao_mes_origem = conn.query(querry_reclamacoes_por_mes_origem(), ttl=600)
    fig_reclamacoes_mes = criar_grafico_linhas(
        reclamacoes_mes, "Mês/Ano", "Número de Processos", "Processos por mês", 350)
    

    if selecao_1_temp == "Todas as origens":
        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_mes, use_container_width=True)

    if selecao_1_temp == "Por origem":
        options_1 = st.multiselect(
            "Escolha a origem para análise mensal",
            reclamacao_mes_origem["Origem"].unique(),
            default=reclamacao_mes_origem["Origem"].unique(),
        )

        if options_1:
            reclamacao_mes_origem = reclamacao_mes_origem[
                reclamacao_mes_origem["Origem"].isin(options_1)
            ]
            fig_reclamacoes_mes_origem = criar_grafico_varias_linhas(
                reclamacao_mes_origem,
                "Data",
                "Número de Processos",
                "Processos por mês",
                350,
                "Origem",
            )

        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_mes_origem, use_container_width=True)
          
    selecao_2_temp = st.selectbox(
        "Selecione a origem dos processos por hora", ("Por origem", "Todas as origens")
    )

      

    
    reclamacoes_hora = conn.query(
        querry_reclamacoes_por_hora(data_filtro[0], data_filtro[1]), ttl=600
    )
    reclamacao_hora_origem = conn.query(
        querry_reclamacoes_por_hora_origem(data_filtro[0], data_filtro[1]), ttl=600
    )
    fig_reclamacoes_hora = criar_grafico_linhas(
        reclamacoes_hora, "Hora", "Número de Reclamações", "Reclamações por hora", 350
    )

    if selecao_2_temp == "Todas as origens":
        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_hora, use_container_width=True)

    if selecao_2_temp == "Por origem":
        options_2 = st.multiselect(
            "Escolha a origem para análise por hora",
            reclamacao_hora_origem["Origem"].unique(),
            default=reclamacao_hora_origem["Origem"].unique(),
        )

        if options_2:
            reclamacao_hora_origem = reclamacao_hora_origem[
                reclamacao_hora_origem["Origem"].isin(options_2)
            ]
            fig_reclamacoes_hora_origem = criar_grafico_varias_linhas(
                reclamacao_hora_origem,
                "Hora",
                "Número de Processos",
                "Processos por hora",
                350,
                "Origem",
            )

        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_hora_origem, use_container_width=True)

    selecao_3_temp = st.selectbox(
        "Selecione a origem dos processos por dia", ("Por origem", "Todas as origens")
    )

    reclamacao_dia = conn.query(
        reclamacao_dia_semana(data_filtro[0], data_filtro[1]), ttl=600
    )
    reclamacao_dia["dia_da_semana"] = reclamacao_dia["dia_da_semana"].astype(str)
    reclamacao_dia["Dia"] = reclamacao_dia.apply(juntar_colunas, axis=1)

    reclamacao_dia_origem = conn.query(
        reclamacao_dia_semana_origem(data_filtro[0], data_filtro[1]), ttl=600
    )
    reclamacao_dia_origem["dia_da_semana"] = reclamacao_dia_origem[
        "dia_da_semana"
    ].astype(str)
    reclamacao_dia_origem["Dia"] = reclamacao_dia_origem.apply(juntar_colunas, axis=1)

    fig_reclamacoes_dia = criar_grafico_linhas(
        reclamacao_dia, "Dia", "Número de Processos", "Processos por dia da semana", 350
    )

    if selecao_3_temp == "Todas as origens":
        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_dia, use_container_width=True)

    if selecao_3_temp == "Por origem":
        options_3 = st.multiselect(
            "Escolha a origem para análise por dia",
            reclamacao_dia_origem["Origem"].unique(),
            default=reclamacao_dia_origem["Origem"].unique(),
        )

        if options_3:
            reclamacao_dia_origem = reclamacao_dia_origem[
                reclamacao_dia_origem["Origem"].isin(options_3)
            ]
            fig_reclamacoes_dia_origem = criar_grafico_varias_linhas(
                reclamacao_dia_origem,
                "Dia",
                "Número de Processos",
                "Processos por dia da semana",
                350,
                "Origem",
            )

        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_dia_origem, use_container_width=True)
    
    st.header("Ranking de Empresas")
    cnpj_mais_reclamado_tipo = conn.query(
        query_processo_empresas_tipo(data_filtro[0], data_filtro[1]), ttl=600
    ).head(1000)
    selecao_12_temp = st.multiselect(
        "Selecione o tipo dos processos",
        cnpj_mais_reclamado_tipo["Tipo"].unique(),
        cnpj_mais_reclamado_tipo["Tipo"].unique(),
    )

    cnpj_mais_reclamado_tipo.index += 1

    empresas_mais_reclamadas = cnpj_mais_reclamado_tipo[
        cnpj_mais_reclamado_tipo["Tipo"].isin(selecao_12_temp)
    ].sort_values(by="Processos", ascending=False)

    fig_empresas_reclamadas_tip = criar_grafico_horizontal_segmento(
        empresas_mais_reclamadas,
        "Processos",
        "" "Nome",
        "Empresas com mais processos",
        "Tipo",
        "Tipo de Processo",
        180,
        True,
        (empresas_mais_reclamadas.shape[0]) * 22,
    )
    
    with st.container(height=400, border=False):
        st.altair_chart(fig_empresas_reclamadas_tip, use_container_width=True)
    
    empresas_mais_reclamadas_certo = empresas_mais_reclamadas.drop(columns=["Tipo"])
    empresas_agrupadas = empresas_mais_reclamadas.groupby("Nome", as_index=False)["Processos"].sum()
    empresas_agrupadas = empresas_agrupadas.sort_values(by="Processos", ascending=False)

    st.dataframe(empresas_agrupadas.reset_index(drop=True), height=400, use_container_width=True, hide_index=True)

    st.header("Triagens")
    triagens = conn.query(query_triagens(data_filtro[0], data_filtro[1]), ttl=600)
    tempo_medio_triagem = conn.query(
        query_tempo_medio_triagem(data_filtro[0], data_filtro[1]), ttl=600
    )

    fig_triagem = criar_grafico_horizontal_segmento(
        triagens,
        "Triagens",
        "Area",
        "Aréas com mais triagens",
        "Status",
        "Status da Triagem",
        220,
        True,
        500
    )

    col61, col62 = st.columns([5, 1])
    with col61:
        with st.container(height=550, border=False):
            st.altair_chart(fig_triagem, use_container_width=True)
    with col62:
        total_triagens = triagens["Triagens"].sum()
        st.metric("Número de triagens", total_triagens)
        st.metric(
            "Tempo médio da triagem ao atendimento",
            str(int(tempo_medio_triagem["Tempo"].iloc[0])) + " Minutos",
        )
    
    triagens_mes = conn.query(querry_triagens_por_mes(), ttl=600)
    fig_triagens_mes = criar_grafico_linhas(
        triagens_mes, "Mês/Ano", "Número de Triagens", "Triagens por mês", 400
    )
    with st.container(height=400, border=False):
        st.altair_chart(fig_triagens_mes, use_container_width=True)
    ##################################################################################################

    triagens_hora = conn.query(
        querry_triagens_por_hora(data_filtro[0], data_filtro[1]), ttl=600
    )
    fig_triagens_hora = criar_grafico_linhas(
        triagens_hora, "Hora", "Número de Triagens", "Triagens por hora", 400
    )
    with st.container(height=400, border=False):
        st.altair_chart(fig_triagens_hora, use_container_width=True)
    ######################################################################################################

    triagens_dia = conn.query(
        query_triagens_por_dia(data_filtro[0], data_filtro[1]), ttl=600
    )
    triagens_dia["dia_da_semana"] = triagens_dia["dia_da_semana"].astype(str)
    triagens_dia["Dia"] = triagens_dia.apply(juntar_colunas, axis=1)
    fig_triagens_dia = criar_grafico_linhas(
        triagens_dia, "Dia", "Número de Triagens", "Triagens por dia da semana", 400
    )

    
    with st.container(height=400, border=False):
        st.altair_chart(fig_triagens_dia, use_container_width=True)