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
from querys import *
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

alt.renderers.set_embed_options(actions=False)
# setando a configuração da pagina
st.set_page_config(layout="wide", page_title="Procon Uberlandia")


@st.cache_data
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
    st.header("Processos Abertos")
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
            "(6)", data_filtro[0], data_filtro[1], "process_report"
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

    ###################################################################################################

    st.header("Processos Atuais")
    n_reclamacao_individual = conn.query(
        query_conta_processo_especifico(
            2, data_filtro[0], data_filtro[1], "process_individual"
        ),
        ttl=600,
    )
    n_processos_administrativo = conn.query(
        query_conta_processo_especifico(
            1, data_filtro[0], data_filtro[1], "process_administrative"
        ),
        ttl=600,
    )
    n_simpels_consulta = conn.query(
        query_conta_processo_especifico(
            3, data_filtro[0], data_filtro[1], "process_simple_query"
        ),
        ttl=600,
    )
    n_reclamacao_denuncia = conn.query(
        query_conta_processo_especifico(
            6, data_filtro[0], data_filtro[1], "process_report"
        ),
        ttl=600,
    )
    n_begociacao = conn.query(
        query_conta_processo_especifico(
            4, data_filtro[0], data_filtro[1], "process_debt_negotiation"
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

    ###################################################################################################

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

    ##############################################################################################################

    acordos_celebrados = conn.query(
        acordos_celebrados_por_tipo_de_processo(data_filtro[0], data_filtro[1]), ttl=600
    )
    print(acordos_celebrados_por_tipo_de_processo(data_filtro[0], data_filtro[1]))
    fig_acordos_celebrados = criar_grafico_horizontal_segmento(
        acordos_celebrados,
        "Processos",
        "Tipo de Processo",
        "Acordos Celebrados",
        "Origem",
        "Origem",
        220,
        True,
        400,
    )

    with st.container(height=400, border=False):
        st.altair_chart(fig_acordos_celebrados, use_container_width=True)

    audiencias = conn.query(
        audiencias_por_status(data_filtro[0], data_filtro[1]), ttl=600
    )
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

    #############################################################################################################

    audiencias_ata = conn.query(
        audiencias_por_ata(data_filtro[0], data_filtro[1]), ttl=600
    )
    fig_audiencias = criar_grafico_horizontal(
        audiencias_ata,
        "Número de Audiências",
        "Ata de Audiência",
        "Audiências por Ata",
        altura_personalizada=True,
        altura=400,
    )

    with st.container(height=400, border=False):
        st.altair_chart(fig_audiencias, use_container_width=True)

    #############################################################################################################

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

    classifica2.index += 1

    st.dataframe(
        classifica2,
        height=600,
        use_container_width=True,
    )

    classificacao_unicos = classifica["Classificação 1"].unique()

    ##########################################################################################################
    st.header("Processos por Mês/Dia/Hora")

    def juntar_colunas(row):
        return row["dia_da_semana"] + " " + row["nome_dia"]

    selecao_1_temp = st.selectbox(
        "Selecione a origem dos processos por mês", ("Por origem", "Todas as origens")
    )

    reclamacoes_mes = conn.query(querry_reclamacoes_por_mes(), ttl=600)
    reclamacao_mes_origem = conn.query(querry_reclamacoes_por_mes_origem(), ttl=600)
    fig_reclamacoes_mes = criar_grafico_linhas(
        reclamacoes_mes, "Mês/Ano", "Número de Processos", "Processos por mês", 350
    )

    if selecao_1_temp == "Todas as origens":
        with st.container(height=400, border=False):
            st.altair_chart(fig_reclamacoes_mes, use_container_width=True)

    if selecao_1_temp == "Por origem":
        options_1 = st.multiselect(
            "Escolha de qual origem analizar por mês",
            reclamacao_mes_origem["Origem"].unique(),
            reclamacao_mes_origem["Origem"].unique(),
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

    ###########################################################################################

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
        reclamacoes_hora, "Hora", "Número de Processos", "Processos por hora", 350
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
            "Escolha de qual origem analizar por hora",
            reclamacao_hora_origem["Origem"].unique(),
            reclamacao_hora_origem["Origem"].unique(),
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

    ##########################################################################################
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
            "Escolha de qual origem analizar por dia",
            reclamacao_dia_origem["Origem"].unique(),
            reclamacao_dia_origem["Origem"].unique(),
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

    #####################################################################################################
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

    st.dataframe(empresas_mais_reclamadas, height=400, use_container_width=True)

    #######################################################################################################
    # cnpj_empresa_interecao = conn.query(query_empres_processos_ultima_interacao(data_filtro[0],data_filtro[1]), ttl=600)
    # empresa_reclamadas_interacao = pd.merge(cnpj_empresa_interecao, nomes_empresas, on='cnpj', how='inner')

    # fig_empresas_reclamadas_inte = criar_grafico_horizontal_segmento(empresa_reclamadas_interacao, 'Processos', 'Nome', "Processos por interação", 'tipo', "Ultima interação",180, True,  (empresa_reclamadas_interacao.shape[0])*22)
    # with st.container(height=400, border=False):
    #   st.altair_chart(fig_empresas_reclamadas_inte, use_container_width=True)

    ###########################################################################################################

    # mudaram_tipo_processo = conn.query(query_processos_mudaram_origem(), ttl=600)
    # fig_mudaras_tipo = criar_grafico_horizontal_segmento(
    #     mudaram_tipo_processo,
    #     "Interações",
    #     "Tipo",
    #     "Mudança de Categoria",
    #     "Origem",
    #     "Origem",
    #     220,
    #     True,
    #     250,
    # )
    # with st.container(height=300, border=False):
    #     st.altair_chart(fig_mudaras_tipo, use_container_width=True)

    #############################################################################################################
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
        200,
    )

    col61, col62 = st.columns([5, 1])
    with col61:
        with st.container(height=250, border=False):
            st.altair_chart(fig_triagem, use_container_width=True)
    with col62:
        total_triagens = triagens["Triagens"].sum()
        st.metric("Número de triagens", total_triagens)
        st.metric(
            "Tempo médio da triagem ao atendimento",
            str(int(tempo_medio_triagem["Tempo"].iloc[0])) + " Minutos",
        )
    ####################################################################################################################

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

    ###############################################################################################################
    st.header("Relatórios")
    with st.expander("Gerar relátorios"):
        operadores = conn.query(
            reclamacao_por_operador(data_filtro[0], data_filtro[1]), ttl=600
        )
        classificacao1 = conn.query(
            querry_classificacao(1, data_filtro[0], data_filtro[1]), ttl=600
        )
        classificacao2 = conn.query(
            querry_classificacao(2, data_filtro[0], data_filtro[1]), ttl=600
        )
        classificacao3 = conn.query(
            querry_classificacao(3, data_filtro[0], data_filtro[1]), ttl=600
        )
        st.text(
            "Nesse ponto você pode gerar o relátorio com as informações obtidas e ainda selecionar alguns filtros"
        )
        col51, col52 = st.columns([6, 4])
        with col51:

            with st.container(height=520, border=True):
                col551, col552 = st.columns(2)
                with col551:
                    escolhas = st.multiselect(
                        "Selecione caso queira um tipo de processo especifico",
                        empresas_mais_reclamadas["Tipo"].unique(),
                        placeholder="Todos os tipo de processos",
                    )

                with col552:
                    n_empresas = st.number_input(
                        "Quantas empresas no relatorio", value=10
                    )
                if escolhas:
                    empresas_com_mais_processos = empresas_mais_reclamadas[
                        empresas_mais_reclamadas["Tipo"].isin(escolhas)
                    ]

                with st.container(height=400, border=True):
                    st.write("  ")

                    if not escolhas:
                        empresas_com_mais_processos = (
                            empresas_mais_reclamadas.groupby("Nome")["Processos"]
                            .sum()
                            .reset_index()
                        )
                        st.dataframe(
                            empresas_com_mais_processos.sort_values(
                                by="Processos", ascending=False
                            ),
                            use_container_width=True,
                            height=350,
                        )
                    else:
                        # Exibir o DataFrame dentro de um contêiner com altura fixa
                        st.dataframe(
                            empresas_com_mais_processos[
                                ["Nome", "Tipo", "Processos"]
                            ].sort_values(by="Processos", ascending=False),
                            use_container_width=True,
                            height=350,
                        )
        with col52:
            with st.container(height=520, border=True):
                tem_classifica = st.toggle(
                    "Relátorio com as tabelas de classificação", value=True
                )

        def adiciona_tabela(titulo, data):

            pdf.set_font("Times", "B", 12)
            pdf.alias_nb_pages()
            pdf.cell(0, 10, f"{titulo}", 0, 0, "C")
            pdf.ln(10)
            pdf.create_table(data)

        dt_in = pd.to_datetime(data_filtro[0], format="%d/%m/%Y")
        dt_in = dt_in.strftime("%d/%m/%Y")
        dt_fin = pd.to_datetime(data_filtro[1], format="%d/%m/%Y")
        dt_fin = dt_fin.strftime("%d/%m/%Y")
        pdf = PDF(
            dt_in, dt_fin
        )  # Passando dt_in e dt_fin ao criar uma instância da classe PDF
        pdf.add_page()
        pdf.set_font("Times", "", 12)
        pdf.alias_nb_pages()

        # Chamar o método header sem passar dt_in e dt_fin
        pdf.create_table(tipo_processo)
        pdf.cell(0, 10, "Processos por tipo", 0, 0, "C")
        pdf.ln(10)
        pdf.create_table(origem_processo)
        pdf.cell(0, 10, "Processos por origem", 0, 0, "C")
        pdf.ln(10)
        if tem_classifica:
            for clas in classificacao_unicos:
                # Filter the DataFrame for the current unique value
                classifica_teste = classifica.loc[classifica["Classificação 1"] == clas]

                # Drop the specified columns if they exist in the DataFrame
                columns_to_drop = ["Classificação 1", "all"]
                existing_columns_to_drop = [
                    col for col in columns_to_drop if col in classifica_teste.columns
                ]
                classifica_teste = classifica_teste.drop(
                    columns=existing_columns_to_drop
                )
                pdf.add_page()
                adiciona_tabela(f"Processos por {clas}", classifica_teste)
        pdf.add_page()
        pdf.ln(10)
        pdf.create_table(reclamacoes_mes)
        pdf.cell(0, 10, "Processos por mês", 0, 0, "C")
        pdf.ln(10)
        pdf.create_table(reclamacao_dia[["nome_dia", "Número de Processos"]])
        pdf.cell(0, 10, "Processos por dia", 0, 0, "C")
        pdf.ln(10)
        pdf.add_page()
        if not escolhas:
            pdf.create_table(
                empresas_com_mais_processos.sort_values(
                    by="Processos", ascending=False
                ).head(n_empresas)
            )
        else:
            pdf.create_table(
                empresas_com_mais_processos[["Nome", "Tipo", "Processos"]]
                .sort_values(by="Processos", ascending=False)
                .head(n_empresas)
            )
        pdf.cell(0, 10, "Processos pro empresa", 0, 0, "C")
        pdf.add_page()
        # pdf.create_table(empresa_reclamadas_interacao[['Processos', 'Nome', 'tipo']].sort_values(by='Processos', ascending=False).head(n_empresas_interacao))
        # pdf.cell(0,10,'Processos pro empresa e ultima interação',0, 0, 'C')
        # plt.plot(reclamacoes_hora['hora'], reclamacoes_hora['Numero de Processos'])
        # Adicionar título e rótulos aos eixos
        # plt.title('Número de Processos por Hora')
        # plt.xlabel('Hora do Dia')
        # plt.ylabel('Número de Processos')

        # Melhorar a qualidade do gráfico
        # plt.grid(True)
        # plt.tight_layout()

        # plt.savefig('grafico_vendas.jpg', format='jpg', dpi=300)
        # pdf.add_page()
        # pdf.image('grafico_vendas.jpg', 10, 25, 180, 90)

        # Criando o pdf visual
        pdf2 = PDF(dt_in, data_filtro[1])

        def criar_pag(pdf2):
            pdf2.add_page()
            pdf2.set_draw_color(200)
            pdf2.set_fill_color(207, 241, 255)
            pdf2.rect(3, 3, 204, 291, style="D", round_corners=False)

        def cria_imagem_grafico_1(fig, self, nome, x, y, w, h):
            fig.write_image(f"imagens/imagens_geral/{nome}.png", scale=4)
            self.image(f"imagens/imagens_geral/{nome}.png", x=x, y=y, w=w, h=h)

        def cria_imagem_grafico(fig, self, nome, x, y, w, h):
            fig.save(f"imagens/imagens_geral/{nome}.png", ppi=350)
            self.image(f"imagens/imagens_geral/{nome}.png", x=x, y=y, w=w, h=h)

        criar_pag(pdf2)
        xa = 5
        ya = 40
        cria_imagem_grafico(
            fig_tipo_processo, pdf2, "fig_tipo_processo", x=xa, y=ya, w=97.5, h=80
        )
        xa = xa + 95.5 + 5

        cria_imagem_grafico(fig_origem, pdf2, "fig_origem_2", x=xa, y=ya, w=97.5, h=80)
        xa = xa - 100.5
        ya = ya + 85
        cria_imagem_grafico_1(
            fig_classifica, pdf2, "fig_classifica", x=xa, y=ya, w=200, h=150
        )
        criar_pag(pdf2)
        xa = 5
        ya = 40
        cria_imagem_grafico(
            fig_reclamacoes_mes, pdf2, "fig_reclamacoes_mes", x=xa, y=ya, w=200, h=75
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_reclamacoes_hora, pdf2, "fig_reclamacoes_hora", x=xa, y=ya, w=200, h=75
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_reclamacoes_dia, pdf2, "fig_reclamacoes_dia", x=xa, y=ya, w=200, h=75
        )

        criar_pag(pdf2)
        xa = 5
        ya = 40
        cria_imagem_grafico(
            fig_reclamacoes_mes_origem,
            pdf2,
            "fig_reclamacoes_mes",
            x=xa,
            y=ya,
            w=200,
            h=75,
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_reclamacoes_hora_origem,
            pdf2,
            "fig_reclamacoes_hora",
            x=xa,
            y=ya,
            w=200,
            h=75,
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_reclamacoes_dia_origem,
            pdf2,
            "fig_reclamacoes_dia",
            x=xa,
            y=ya,
            w=200,
            h=75,
        )

        criar_pag(pdf2)
        xa = 5
        ya = 40
        resultado = (
            empresas_mais_reclamadas.groupby("Nome")["Processos"].sum().reset_index()
        )
        resultado = resultado.sort_values(by="Processos", ascending=False)
        fig_empresas_reclamadas_tip_2 = criar_grafico_horizontal(
            empresas_mais_reclamadas.head(10),
            "Processos",
            "Nome",
            "Empresas com mais processos",
            True,
            150,
        )
        cria_imagem_grafico(
            fig_empresas_reclamadas_tip_2,
            pdf2,
            "fig_empresas_reclamadas_tip",
            x=xa,
            y=ya,
            w=200,
            h=75,
        )

        ya = ya + 80
        cria_imagem_grafico(
            fig_mudaras_tipo, pdf2, "fig_mudaras_tipo", x=xa, y=ya, w=200, h=75
        )

        ya = ya + 80
        cria_imagem_grafico(fig_triagem, pdf2, "fig_triagem", x=xa, y=ya, w=200, h=75)

        criar_pag(pdf2)
        xa = 5
        ya = 40
        cria_imagem_grafico(
            fig_triagens_mes, pdf2, "fig_triagens_mes", x=xa, y=ya, w=200, h=75
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_triagens_hora, pdf2, "fig_triagens_hora", x=xa, y=ya, w=200, h=75
        )
        ya = ya + 80
        cria_imagem_grafico(
            fig_triagens_dia, pdf2, "fig_triagens_dia", x=xa, y=ya, w=200, h=75
        )

        col101, col102 = st.columns(2)
        with col101:
            st.text("Relatório Estatístico")
            pdf.output(f"relatorio_geral_{data_filtro[1]}.pdf", "F")
            with open(f"relatorio_geral_{data_filtro[1]}.pdf", "rb") as file:
                file_bytes = file.read()
                btn = st.download_button(
                    label="Baixar PDF",
                    data=file_bytes,
                    file_name=f"relatorio_geral_{data_filtro[1]}.pdf",
                )

        with col102:
            st.text("Relatório Gráfico")
            pdf2.output(f"relatorio_geral_grafico_{data_filtro[1]}.pdf", "F")
            with open(f"relatorio_geral_grafico_{data_filtro[1]}.pdf", "rb") as file:
                file_bytes = file.read()
                btn = st.download_button(
                    label="Baixar PDF",
                    data=file_bytes,
                    file_name=f"relatorio_geral_grafico_{data_filtro[1]}.pdf",
                )
