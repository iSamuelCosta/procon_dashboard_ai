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
from components import *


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


df_data = conn.query(query_datas(), ttl=60)

with last_coco:
    col1, col3 = st.columns([5, 1])
    with col1:
        st.text("")
        data_filtro = st.date_input(
            "Selecione um período",
            (df_data["menor_data"].min(), df_data["maior_data"].max()),
            format="DD/MM/YYYY",
        )
    with col3:
        st.text("")
        st.text("")
        st.text("")
        if st.button("🔄", help="Limpar cache e recarregar dados"):
            st.cache_data.clear()
            st.rerun()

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
    
    ############################################################################################################################################
    with st.container(border=True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Processos Registrados")
        with col2:

            info_tooltip("As informações são referentes os processos registrados no período selecionado.")

            
        n_reclamacao_individual_aberta = conn.query(
            query_conta_processo_aberto(
                "(20)", data_filtro[0], data_filtro[1], "process_individual"
            ),
            ttl=60,
        )
        n_processos_administrativo_aberta = conn.query(
            query_conta_processo_aberto(
                "(2, 263, 268, 6)", data_filtro[0], data_filtro[1], "process_administrative"
            ),
            ttl=60,
        )
        n_simpels_consulta_aberta = conn.query(
            query_conta_processo_aberto(
                "(150)", data_filtro[0], data_filtro[1], "process_simple_query"
            ),
            ttl=60,
        )
        n_reclamacao_denuncia_aberta = conn.query(
            query_conta_processo_aberto(
                "(3)", data_filtro[0], data_filtro[1], "process_report"
            ),
            ttl=60,
        )
        n_begociacao_aberta = conn.query(
            query_conta_processo_aberto(
                "(151, 174)", data_filtro[0], data_filtro[1], "process_debt_negotiation"
            ),
            ttl=60,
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
            # Se for Series/DataFrame, verifica se está vazio, senão trata como escalar
            if isinstance(data_series, (pd.Series, pd.DataFrame)):
                if not data_series.empty:
                    st.metric(metric_name, data_series.iloc[0] if isinstance(data_series, pd.Series) else data_series.values[0][0])
                else:
                    st.metric(metric_name, 0)
            else:
                # Se for escalar (int, float, numpy.int64, etc.)
                st.metric(metric_name, data_series if data_series is not None else 0)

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
        
        co1, col2, col3, col4, col5 = st.columns(
        5, vertical_alignment="bottom", gap="large"
         )
    
        with co1:
            qtd_demanda = conn.query(
                query_conta_processo_aberto(
                    "(4)", data_filtro[0], data_filtro[1], "process_demand"
                ),
                ttl=60,
            )
            display_metric(
                "Nº de Demandas",
                qtd_demanda["Numero de Processos"],
            )
        with col2:
            qtd_fiscalizacao = conn.query(
                query_conta_processo_aberto(
                    "(7,8)", data_filtro[0], data_filtro[1], "process_inspection"
                ),
                ttl=60,
            )
            display_metric(
                "Nº de Fiscalizações",
                qtd_fiscalizacao["Numero de Processos"],
            )
        with col3:
            qtd_auto_constatacao = conn.query(
                query_conta_auto_constatacao(
                    data_filtro[0], data_filtro[1], ("(7)")
                ),
                ttl=60
            )
            display_metric(
                "Nº de Autos de Constatação",
                qtd_auto_constatacao["COUNT(*)"],
            )
        with col4:
            qtd_auto_infracao = conn.query(
                query_conta_auto_constatacao(
                    data_filtro[0], data_filtro[1], ("(6,267)")
                ),
                ttl=60
            )
            display_metric(
                "Nº de Autos de Infração",
                qtd_auto_infracao["COUNT(*)"],
            )

        with col5:
            qtd_auto_apreensao = conn.query(
                query_conta_auto_constatacao(
                    data_filtro[0], data_filtro[1], ("(8)")
                ),
                ttl=60
            )
            display_metric(
                "Nº de Autos de Apreensão",
                qtd_auto_apreensao["COUNT(*)"],
            )
           
        


        
        origem_processo = conn.query(
            querry_origem_processo(data_filtro[0], data_filtro[1]), ttl=60
        )

        fig_origem_2 = cria_grafico_pizza_plotly(
            origem_processo["Origem"],
            origem_processo["Numero de Processos"],
            "Processos por origem",
            altura=500,
        )
        with st.container( border=True):
            co1, col2 = st.columns([5, 1])
            with co1:
                st.plotly_chart(fig_origem_2, use_container_width=True)
            with col2:
                # Exibe os dados de origem_processo em cards Markdown
                for idx, row in origem_processo.iterrows():
                    st.markdown(
                        f"""
                        <div style="background-color:#f8f9fa; border-radius:10px; padding:5px; margin-bottom:10px; box-shadow:0 2px 6px rgba(0,0,0,0.05);">
                            <h4 style="margin:0; color:#333;">{row['Origem']}</h4>
                            <p style="font-size:15px; font-weight:bold; margin:0; color:#007bff;">{row['Numero de Processos']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            st.info("São considerados apenas Simples Consultas e Reclamações Individuais")

    

    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Processos Atuais")
        with col2:
            info_tooltip("As informações são referentes os processos que estão em aberto atualmente.")

        
        n_reclamacao_individual = conn.query(
            query_conta_processo_especifico(
                2, "process_individual"
            ),
            ttl=60,
        )
        n_processos_administrativo = conn.query(
            query_conta_processo_especifico(
                1, "process_administrative"
            ),
            ttl=60,
        )
        n_simpels_consulta = conn.query(
            query_conta_processo_especifico(
                3, "process_simple_query"
            ),
            ttl=60,
        )
        n_reclamacao_denuncia = conn.query(
            query_conta_processo_especifico(
                6, "process_report"
            ),
            ttl=60,
        )
        n_begociacao = conn.query(
            query_conta_processo_especifico(
                4, "process_debt_negotiation"
            ),
            ttl=60,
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

        # col21, col22 = st.columns(2)
        
        
        # with col21:
        #     st.altair_chart(fig_tipo_processo, use_container_width=True)
    


    acordos_celebrados = conn.query(
        acordos_celebrados_por_tipo_de_processo(data_filtro[0], data_filtro[1]), ttl=60
    )
    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Acordos Celebrados")
        with col2:
            info_tooltip("As informações são referentes os acordos celebrados no período selecionado.")
        col1, col2, col3, col4, col5, col6, col7 = st.columns(
            7, vertical_alignment="bottom", gap="large")
        
        with col1:
            total_reclamacoes_individuais = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Reclamação Individual"]["Processos"].sum()
            total_reclamacoes_individuais_series = pd.Series([total_reclamacoes_individuais])

            display_metric(
                "Reclamações Individuais",
                total_reclamacoes_individuais_series,
            )

        with col2:
            total_processos_administrativos = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Negociação de Dívida"]["Processos"].sum()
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
            total_negociacoes = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Processo Administrativo"]["Processos"].sum()
            total_negociacoes_series = pd.Series([total_negociacoes])

            display_metric(
                "Negociação de Dívida",
                total_negociacoes_series,
            )
        
        with col6:
            total_denuncias = acordos_celebrados[acordos_celebrados["Tipo de Processo"] == "Denúncia"]["Processos"].sum()
            total_denuncias_series = pd.Series([total_denuncias])
            display_metric(
                "Denúncia",
                total_denuncias_series,
            )
        with col7:
            total_acordos = acordos_celebrados["Processos"].sum()
            total_acordos_series = pd.Series([total_acordos])
            display_metric(
                "Total de Acordos Celebrados",
                total_acordos_series,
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


    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Audiências")
        with col2:
            info_tooltip("As informações são referentes as audiências realizadas no período selecionado.")
        audiencias = conn.query(
            audiencias_por_status(data_filtro[0], data_filtro[1]), ttl=60
        )
        audiencias = audiencias[audiencias["Status"] != "Feriado"]

        fig_audiencias = cria_grafico_pizza(
            audiencias,
            "Audiências",
            "Status",
            "Audiências por Status",
            80,
            "middle",
        )

        col1, col2 = st.columns([4, 1])

        with col1:
            with st.container(height=400, border=False):
                st.altair_chart(fig_audiencias, use_container_width=True)
            

            audiencias_ata = conn.query(
                audiencias_por_ata(data_filtro[0], data_filtro[1]), ttl=60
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
        with col2:
            
            qtd_realizada = audiencias[audiencias["Status"] == "Realizada"]["Audiências"].sum()

            
            qtd_cancelada = audiencias[audiencias["Status"] == "Cancelada"]["Audiências"].sum()
            qtd_reagenda = conn.query(
                query_conta_audiencia_remarcada(data_filtro[0], data_filtro[1]), ttl=60
            )["Número de Audiências Remarcadas"].values[0]
            display_metric("Nº de Audiências Realizadas", qtd_realizada)
            display_metric("Nº de Audiências Canceladas", qtd_cancelada)
            display_metric("Nº de Audiências Remarcadas", qtd_reagenda)
        ausencia = conn.query(
            query_conta_ausencia_fonecedor(data_filtro[0], data_filtro[1]), ttl=60
        )
        
        fig_ausencias = criar_grafico_horizontal(
            ausencia,
            "Número de Ausências",
            "Empresa",
            "Ausências por Fornecedor",
            altura_personalizada=True,
            altura=(ausencia.shape[0]) * 40,
        )
        with st.container(height=400, border=False):
            st.altair_chart(fig_ausencias, use_container_width=True)



            

    classifica = conn.query(querry_classifica(data_filtro[0], data_filtro[1]), ttl=60)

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
    with st.container(border=True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Classificações")
        with col2:
            info_tooltip("As informações são referentes as classificações dos processos no período selecionado.")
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
    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Processos por Mês")
        with col2:
            info_tooltip("As informações são referentes a todos os processos registrados")

        def juntar_colunas(row):
            return row["dia_da_semana"] + " " + row["nome_dia"]

        selecao_1_temp = st.selectbox(
            "Selecione a origem dos processos por mês", ("Por origem", "Todas as origens")
        )

        reclamacoes_mes = conn.query(querry_reclamacoes_por_mes(), ttl=60)
        reclamacao_mes_origem = conn.query(querry_reclamacoes_por_mes_origem(), ttl=60)

        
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
                reclamacao_mes_origem["DataOrdenada"] = pd.to_datetime(reclamacao_mes_origem["Data"], format="%m/%Y")
                reclamacao_mes_origem = reclamacao_mes_origem.sort_values("DataOrdenada")

                fig_reclamacoes_mes_origem = criar_grafico_varias_linhas_2(
                    reclamacao_mes_origem,
                    "DataOrdenada",
                    "Número de Processos",
                    "Processos por mês",
                    350,
                    "Origem",
                )

            with st.container(height=400, border=False):
                # Convert the "Data" column to datetime for proper sorting
                
                
                # Plot the chart
                st.altair_chart(fig_reclamacoes_mes_origem, use_container_width=True)
        
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Processos por Hora")
        with col2:
            info_tooltip("As informações são referentes aos processos registrados no período selecionado.")
            
        selecao_2_temp = st.selectbox(
            "Selecione a origem dos processos por hora", ("Por origem", "Todas as origens")
        )

        

        
        reclamacoes_hora = conn.query(
            querry_reclamacoes_por_hora(data_filtro[0], data_filtro[1]), ttl=60
        )
        reclamacao_hora_origem = conn.query(
            querry_reclamacoes_por_hora_origem(data_filtro[0], data_filtro[1]), ttl=60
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
        
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Processos por Dia da Semana")
        with col2:
            info_tooltip("As informações são referentes aos processos registrados no período selecionado.")

        selecao_3_temp = st.selectbox(
            "Selecione a origem dos processos por dia", ("Por origem", "Todas as origens")
        )

        reclamacao_dia = conn.query(
            reclamacao_dia_semana(data_filtro[0], data_filtro[1]), ttl=60
        )
        reclamacao_dia["dia_da_semana"] = reclamacao_dia["dia_da_semana"].astype(str)
        reclamacao_dia["Dia"] = reclamacao_dia.apply(juntar_colunas, axis=1)

        reclamacao_dia_origem = conn.query(
            reclamacao_dia_semana_origem(data_filtro[0], data_filtro[1]), ttl=60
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
    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Ranking de Empresas")
        with col2:
            info_tooltip("As informações são referentes as empresas que mais receberam reclamações no período selecionado.")
        cnpj_mais_reclamado_tipo = conn.query(
            query_processo_empresas_tipo(data_filtro[0], data_filtro[1]), ttl=60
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
    with st.container(border = True):
        col1, col2 = st.columns([9, 1]) 
        with col1:
            st.header("Triagens")
        with col2:
            info_tooltip("As informações são referentes as triagens realizadas no período selecionado.")
        triagens = conn.query(query_triagens(data_filtro[0], data_filtro[1]), ttl=60)
        


        
        
        tempo_medio_triagem = conn.query(
            query_tempo_medio_triagem(data_filtro[0], data_filtro[1]), ttl=60
        )

        fig_triagem_atendimento = criar_grafico_horizontal_segmento(
            triagens,
            "Triagens",
            "Area",
            "Triagens",
            "Status",
            "Status da Triagem",
            220,
            True,
            500
        
        )

        fig_triagem_outros = criar_grafico_horizontal_segmento(
            triagens,
            "Triagens",
            "Area",
            "Aréas com mais triagens",
            "Status",
            "Status da Triagem",
            220,
            True,
            280
        )



        col61, col62 = st.columns([5, 1])
        with col61:
            with st.container(height=600, border=False):
                
                st.altair_chart(fig_triagem_atendimento, use_container_width=True)
            # with st.container(height=300, border=False):
            #     st.altair_chart(fig_triagem_outros, use_container_width=True)
        with col62:
            total_triagens = triagens["Triagens"].sum()
            st.metric("Número de triagens", total_triagens)
            st.metric(
                "Tempo médio da triagem ao atendimento",
                str(int(tempo_medio_triagem["Tempo"].iloc[0])) + " Minutos",
            )
        
        triagens_mes = conn.query(querry_triagens_por_mes(), ttl=60)
        fig_triagens_mes = criar_grafico_linhas(
            triagens_mes, "Mês/Ano", "Número de Triagens", "Triagens por mês", 400
        )
        with st.container(height=400, border=False):
            st.altair_chart(fig_triagens_mes, use_container_width=True)
        ##################################################################################################

        triagens_hora = conn.query(
            querry_triagens_por_hora(data_filtro[0], data_filtro[1]), ttl=60
        )
        fig_triagens_hora = criar_grafico_linhas(
            triagens_hora, "Hora", "Número de Triagens", "Triagens por hora", 400
        )
        with st.container(height=400, border=False):
            st.altair_chart(fig_triagens_hora, use_container_width=True)
        ######################################################################################################

        triagens_dia = conn.query(
            query_triagens_por_dia(data_filtro[0], data_filtro[1]), ttl=60
        )
        
        triagens_dia["dia_da_semana"] = triagens_dia["dia_da_semana"].astype(str)
        triagens_dia["Dia"] = triagens_dia.apply(juntar_colunas, axis=1)
        fig_triagens_dia = criar_grafico_linhas(
            triagens_dia, "Dia", "Número de Triagens", "Triagens por dia da semana", 400
        )

        
        with st.container(height=400, border=False):
            st.altair_chart(fig_triagens_dia, use_container_width=True)

    #######################################################################################################

    tempo_medio_individual = conn.query(tempo_medio_resolucoes_certo(data_filtro[0], data_filtro[1], "(20, 172)", "(249, 240,111, 251, 74,12,10, 9, 173, 175, 294, 166, 201, 3)"), ttl=60)
    tempo_medio_administrativo = conn.query(tempo_medio_resolucoes_certo(data_filtro[0], data_filtro[1], "(2, 263, 268, 6, 173)", "(249, 240,111, 251, 74,12,10, 9, 173, 175, 294, 166, 201, 3)"), ttl=60)
    tempo_medio_simples = conn.query(tempo_medio_resolucoes_certo(data_filtro[0], data_filtro[1], "(150, 175)", "(249, 172, 251, 174, 111,24)"), ttl=60)
    tempo_medio_denuncia = conn.query(tempo_medio_resolucoes_certo(data_filtro[0], data_filtro[1], "(3)", "(346, 257, 172, 173)"), ttl=60)
    tempo_medio_negociacao = conn.query(tempo_medio_resolucoes_certo(data_filtro[0], data_filtro[1], "(151, 174)", "(201, 240, 249, 172,245)"), ttl=60)

    medida_tempo_individual = tempo_medio_individual["days_to_resolve"].mean()
    medida_tempo_administrativo = tempo_medio_administrativo["days_to_resolve"].mean()
    medida_tempo_simples = tempo_medio_simples["days_to_resolve"].mean()
    medida_tempo_denuncia = tempo_medio_denuncia["days_to_resolve"].mean()
    medida_tempo_negociacao = tempo_medio_negociacao["days_to_resolve"].mean()
    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:

            st.header("Média de Tempo de Resolução")
        with col2:
            info_tooltip("As informações são referentes a média de tempo de resolução do periodo selecionado.")
        col1, col2, col3, col4, col5 = st.columns(
            5, vertical_alignment="bottom", gap="large")
        with col1:
            st.metric(
                "Reclamações Individuais",
                str(int(medida_tempo_individual)) + " dias",
            )
        
        with col2:
            st.metric(
                "Processos Administrativos",
                str(int(medida_tempo_administrativo)) + " dias",
            )

        with col3:
            st.metric(
                "Simples Consultas",
                str(int(medida_tempo_simples)) + " dias",
            )

        with col4:
            st.metric(
                "Denúncias",
                str(int(medida_tempo_denuncia)) + " dias",
            )

        with col5:
            st.metric(
                "Negociações",
                str(int(medida_tempo_negociacao)) + " dias",
            )

    # Agrupando a quantidade de soluções por intervalo de tempo (0, 10, 20, ..., 50+ dias)
    # Criando intervalos de tempo para cada tipo de processo
        bins = [0, 10, 20, 30, 40, 50, float("inf")]
        labels = ["0-10 dias", "10-20 dias", "20-30 dias", "30-40 dias", "40-50 dias", "50+ dias"]

        # Processando Reclamações Individuais
        tempo_resolucao_individual = tempo_medio_individual.copy()
        tempo_resolucao_individual["intervalo"] = pd.cut(
            tempo_resolucao_individual["days_to_resolve"], bins=bins, labels=labels, right=False
        )
        solucoes_agrupadas_individual = tempo_resolucao_individual.groupby("intervalo").size()

        # Processando Processos Administrativos
        tempo_resolucao_administrativo = tempo_medio_administrativo.copy()
        tempo_resolucao_administrativo["intervalo"] = pd.cut(
            tempo_resolucao_administrativo["days_to_resolve"], bins=bins, labels=labels, right=False
        )
        solucoes_agrupadas_administrativo = tempo_resolucao_administrativo.groupby("intervalo").size()

        # Processando Simples Consultas
        tempo_resolucao_simples = tempo_medio_simples.copy()
        tempo_resolucao_simples["intervalo"] = pd.cut(
            tempo_resolucao_simples["days_to_resolve"], bins=bins, labels=labels, right=False
        )
        solucoes_agrupadas_simples = tempo_resolucao_simples.groupby("intervalo").size()

        # Processando Denúncias
        tempo_resolucao_denuncia = tempo_medio_denuncia.copy()
        tempo_resolucao_denuncia["intervalo"] = pd.cut(
            tempo_resolucao_denuncia["days_to_resolve"], bins=bins, labels=labels, right=False
        )
        solucoes_agrupadas_denuncia = tempo_resolucao_denuncia.groupby("intervalo").size()

        # Processando Negociações
        tempo_resolucao_negociacao = tempo_medio_negociacao.copy()
        tempo_resolucao_negociacao["intervalo"] = pd.cut(
            tempo_resolucao_negociacao["days_to_resolve"], bins=bins, labels=labels, right=False
        )
        solucoes_agrupadas_negociacao = tempo_resolucao_negociacao.groupby("intervalo").size()

        # Combinando os resultados em um único DataFrame
        distribuicao_tempo_resolucao = pd.DataFrame({
            "Intervalo": labels,
            "Reclamações Individuais": solucoes_agrupadas_individual.values,
            "Processos Administrativos": solucoes_agrupadas_administrativo.values,
            "Simples Consultas": solucoes_agrupadas_simples.values,
            "Denúncias": solucoes_agrupadas_denuncia.values,
            "Negociações": solucoes_agrupadas_negociacao.values,
        })

        
        fig_distribuicao_tempo_resolucao = px.bar(
            distribuicao_tempo_resolucao.melt(id_vars=["Intervalo"], var_name="Tipo de Processo", value_name="Quantidade"),
            x="Intervalo",
            y="Quantidade",
            color="Tipo de Processo",
            title="<b>Distribuição do Tempo de Resolução por Tipo de Processo</b>",
            labels={"Intervalo": "Intervalo de Tempo", "Quantidade": "Quantidade"},
            barmode="group",
            height=400
        )
        fig_distribuicao_tempo_resolucao.update_layout(title_x=0.3)

        st.plotly_chart(fig_distribuicao_tempo_resolucao, use_container_width=True)
    with st.container(border = True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Decisão de Arquivamento")
        with col2:
            info_tooltip("As informações são referentes as decisões de arquivamento dos processos registrados no período selecionado.")

        decisao_arquivamento = conn.query(query_decisao_de_arquivamento(data_filtro[0], data_filtro[1]), ttl=60)

        fig_decisao_arquivamento = criar_grafico_horizontal(decisao_arquivamento, "Qtd", "Interacao", "Decisão de Arquivamento")
    
    
        st.altair_chart(fig_decisao_arquivamento, use_container_width=True)

    with st.container(border=True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Termo de Ajustamento de Conduta ")
        with col2:
            info_tooltip("As informações são referentes os TACs registrados no período selecionado.")

        tac = conn.query(query_TACS(data_filtro[0], data_filtro[1]), ttl=60)
        
        col3, col4 = st.columns([3,1])
        with col3:
            st.dataframe(tac[['Empresa', 'Interação', 'Num Processo', 'Data']], height=300, use_container_width=True, hide_index=True)
        with col4:
            st.metric("Número de TACs", tac.shape[0])
            num_minutas = tac[tac["type_interaction_id"] == 305].shape[0]
            st.metric("Número de Minutas", num_minutas)
        
    with st.container(border=True):
        col1, col2 = st.columns([9, 1])
        with col1:
            st.header("Sanções Aplicadas")
        with col2:
            info_tooltip("As informações são refentes as sanções aplicadas no período selecionado.")
        sancao = conn.query(query_sacoes(data_filtro[0], data_filtro[1]), ttl=60)

        col3, col4 = st.columns([3,1])
        with col3:
            st.dataframe(sancao[['Empresa', 'Interação', 'Num Processo', 'Data']], height=300, use_container_width=True, hide_index=True)
        with col4:
            st.metric("Número de Sanções", sancao.shape[0])
    
    