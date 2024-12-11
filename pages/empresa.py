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
import html
from gerar_pdf import PDF
import os
import altair_saver
from selenium import webdriver

import chromedriver_autoinstaller
from altair_saver import save

import vl_convert as vlc

# setando a configuração da pagina
st.set_page_config(layout="wide", page_title="Procon Uberlandia")


@st.cache_data
def converte_csv(df):
    return df.to_csv(index=False).encode("utf-8")


def local_css(file_name):
    with open(file_name) as f:
        st.markdown("<style>{}</style>".format(f.read()), unsafe_allow_html=True)


local_css("styles.css")


#####################################
#########Pegando os dados############
#####################################
conn = st.connection("mysql", type="sql")
conn2 = st.connection("mysql_2", type="sql")


#################################################
####### Construindo os filtros ##################
#################################################
#####################################
########Criando o dash###############
#####################################

cnpj_escolhido = st.query_params["cnpj"]

nome_empresa = conn2.query(query_pega_nome_empresa(cnpj_escolhido), ttl=600)
nome = nome_empresa["trade_name"][0]
left_co, cent_co, last_coco = st.columns([1, 1, 1])
caminho_imagens_uberlandia = "imagens/Logos PROCON-02 4.svg"
with cent_co:
    st.image(caminho_imagens_uberlandia, use_column_width=True)

with left_co:
    st.metric("Empresa", nome)


df_data = conn.query(query_datas(), ttl=600)


with last_coco:

    data_filtro = st.date_input(
        "Selecione um período",
        (df_data["menor_data"].min(), df_data["maior_data"].max()),
        format="DD/MM/YYYY",
    )

if len(data_filtro) < 2:

    with st.spinner("Esperando uma segunda data..."):
        time.sleep(5)
else:

    n_reclamacao_individual = conn.query(
        querry_empresa_conta_processo(
            "process_individual", 2, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    n_processos_administrativo = conn.query(
        querry_empresa_conta_processo(
            "process_administrative", 1, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    n_simples_consulta = conn.query(
        querry_empresa_conta_processo(
            "process_simple_query", 3, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    n_reclamacao_denuncia = conn.query(
        querry_empresa_conta_processo(
            "process_report", 6, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    n_begociacao = conn.query(
        querry_empresa_conta_processo(
            "process_debt_negotiation",
            4,
            data_filtro[0],
            data_filtro[1],
            cnpj_escolhido,
        ),
        ttl=600,
    )

    col11, col12, col13, col14, col15 = st.columns(5)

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
            "Nº de reclamações individuais",
            n_reclamacao_individual["Numero de Processos"],
        )
    with col12:
        display_metric(
            "Nº de processos administrativos",
            n_processos_administrativo["Numero de Processos"],
        )
    with col13:
        display_metric(
            "Nº de simples consultas", n_simples_consulta["Numero de Processos"]
        )

    with col14:
        display_metric("Nº de denúncias", n_reclamacao_denuncia["Numero de Processos"])
    with col15:
        display_metric("Nº de negociações", n_begociacao["Numero de Processos"])

    ######################################################################################################################################
    ###Segunda Linha
    ########################3

    tipo_processo = pd.concat(
        [
            n_reclamacao_individual,
            n_simples_consulta,
            n_reclamacao_denuncia,
            n_begociacao,
        ]
    )

    origem_processo = conn.query(
        querry_origem_processo_empresa_especifica(
            data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )

    activeProcess = conn.query(
        query_active_process_company(cnpj_escolhido, data_filtro[0], data_filtro[1]),
        ttl=660,
    )

    fig_activeProcess = criar_grafico_horizontal(
        activeProcess,
        "Numero de Processos",
        "Status",
        "Status dos Processos",
        altura_personalizada=True,
        altura=400,
    )

    fig_origem = cria_grafico_pizza(
        origem_processo,
        "Numero de Processos",
        "Origem",
        "Processos por Origem",
        80,
        "middle",
    )

    col21, col22 = st.columns(2)
    with col22:
        st.altair_chart(fig_origem, use_container_width=True)
    with col21:
        st.altair_chart(fig_activeProcess, use_container_width=True)

    ##########################################################################
    ############Terceira linha#######333333
    ##################################3

    classificacao1 = conn.query(
        querry_classificaca_empresa_especifica(
            1, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    classificacao2 = conn.query(
        querry_classificaca_empresa_especifica(
            2, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )
    classificacao3 = conn.query(
        querry_classificaca_empresa_especifica(
            3, data_filtro[0], data_filtro[1], cnpj_escolhido
        ),
        ttl=600,
    )

    classifica_tree = conn.query(
        querry_classifica_empresa(data_filtro[0], data_filtro[1], cnpj_escolhido),
        ttl=600,
    )
    classifica_tree["all"] = "Todos"
    classificacao_unicos = classifica_tree["Classificação 1"].unique()

    # Perform other operations as needed
    # For example, you can print or save the filtered DataFrame

    fig_classifica = cria_tree_map(
        classifica_tree,
        [
            "all",
            "Classificação 1",
            "Classificação 2",
            "Classificação 3",
            "Classificação 4",
        ],
        "Total",
        450,
    )
    with st.container(height=500, border=False):
        st.plotly_chart(fig_classifica, use_container_width=True)

    #####################################################
    ######Quarta Linha#############3
    ###############################################3
    st.title("Informações Totais")
    reclamacao_mes = conn.query(
        query_conta_processo_aberto_empresa(
            "(20)", "process_individual", cnpj_escolhido
        ),
        ttl=600,
    )

    pa_mes = conn.query(
        query_conta_processo_aberto_empresa(
            "(2, 263, 268)", "process_administrative", cnpj_escolhido
        ),
        ttl=600,
    )

    simples_consulta_mes = conn.query(
        query_conta_processo_aberto_empresa(
            "(150)", "process_simple_query", cnpj_escolhido
        ),
        ttl=600,
    )

    denuncia_mes = conn.query(
        query_conta_processo_aberto_empresa("(6)", "process_report", cnpj_escolhido),
        ttl=600,
    )

    negociacao_mes = conn.query(
        query_conta_processo_aberto_empresa(
            "(151)", "process_debt_negotiation", cnpj_escolhido
        ),
        ttl=600,
    )

    data_row = pd.concat(
        [reclamacao_mes, pa_mes, simples_consulta_mes, denuncia_mes, negociacao_mes]
    )
    print(data_row)

    fig_reclamacao_mes = criar_grafico_varias_linhas(
        data_row,
        "Data",
        "Número de Interações",
        "Processos abertos por mês",
        350,
        "Interação",
    )
    with st.container(height=400, border=False):
        st.altair_chart(fig_reclamacao_mes, use_container_width=True)

    ##########################################################

    interactionsResponse = conn.query(query_interaction_response(cnpj_escolhido))

    fig_interactionsResponse = cria_grafico_pizza(
        interactionsResponse,
        "Número de Interações",
        "Status",
        "Respostas do Fornecedor",
        0,
        "middle",
    )

    allProcessResolution = conn.query(query_process_resolution_company(cnpj_escolhido))

    fig_allProcessResolution = criar_grafico_horizontal(
        allProcessResolution,
        "Número de Processos",
        "Status",
        "Todos Processos",
        True,
        600,
    )

    col31, col32 = st.columns(2)
    with col32:
        st.altair_chart(fig_allProcessResolution, use_container_width=True)
    with col31:
        st.altair_chart(fig_interactionsResponse, use_container_width=True)

    ##########################################################

    resolution = conn.query(
        query_resolution_company(cnpj_escolhido)
    )

    fig_resolution = criar_grafico_vertical(
        resolution, "Interação", "Número de Interações", "Resoluções", True, 600
    )

    st.altair_chart(fig_resolution, use_container_width=True)

    ################################################
    ################ Quinta Linha###################
    ################################################
    nome_tipo_process = conn.query(query_nome_tipo_processo(), ttl=600)

    interacao_status = conn.query(
        query_empresa_status_interacao(cnpj_escolhido),
        ttl=600,
    )
    interacao_unicos = interacao_status["Status"].unique()
    fig_interacoes = criar_grafico_horizontal_segmento(
        interacao_status,
        "Total",
        "Status",
        "Status das interações",
        "Tipo",
        "Tipos de seguimento",
        180,
    )
    st.altair_chart(fig_interacoes, use_container_width=True)

    st.title("Relatório")

    tipo_escolhido = st.selectbox(
        "Selecione o tipo de processo que quer analisar", nome_tipo_process["name"]
    )
    id_correspondente = nome_tipo_process.loc[
        nome_tipo_process["name"] == tipo_escolhido, "id"
    ].iloc[0]

    ids_envolvidos = conn.query(
        query_pega_ids_processos(cnpj_escolhido, id_correspondente), ttl=600
    )
    ids_lista = ids_envolvidos["id"].tolist()

    ids_ri = conn.query(query_pega_ids_processos(cnpj_escolhido, "2"), ttl=600)
    ids_lista_ids_ri = ids_ri["id"].tolist()
    ids_sc = conn.query(query_pega_ids_processos(cnpj_escolhido, "3"), ttl=600)
    ids_lista_ids_sc = ids_sc["id"].tolist()
    ids_nd = conn.query(query_pega_ids_processos(cnpj_escolhido, "4"), ttl=600)
    ids_lista_ids_nd = ids_nd["id"].tolist()

    dados = {
        "id": [2, 3, 4, 1],
        "tabela": [
            "process_individual",
            "process_simple_query",
            "process_debt_negotiation",
            "process_administrative",
        ],
    }
    tabelas = pd.DataFrame(dados)
    tabela_correspondente = tabelas.loc[
        tabelas["id"] == id_correspondente, "tabela"
    ].iloc[0]
    st.text(tipo_escolhido)
    if ids_lista:
        if tipo_escolhido == "Processo Administrativo":
            processos_aux = conn.query(
                query_informacoes_processos_2(
                    tabela_correspondente, ids_lista, data_filtro[0], data_filtro[1]
                ),
                ttl=600,
            )
            processos_aux = processos_aux.drop(columns=["rn", "Tipo de interação"])
            processos_aux["Numero do Processo"] = processos_aux[
                "Numero do Processo"
            ].astype("str")

        else:
            processos_aux = conn.query(
                query_informacoes_processos(
                    tabela_correspondente, ids_lista, data_filtro[0], data_filtro[1]
                ),
                ttl=600,
            )
            processos_aux = processos_aux.drop(columns=["rn", "Tipo de interação"])
            processos_aux["Numero do Processo"] = processos_aux[
                "Numero do Processo"
            ].astype("str")
            processos_aux["Valor"] = processos_aux["Valor"].astype("str")
            processos_aux["Valor"] = "R$ " + processos_aux["Valor"]

    if ids_lista_ids_ri:
        informacoes_p_individual = conn.query(
            query_informacoes_processos(
                "process_individual", ids_lista_ids_ri, data_filtro[0], data_filtro[1]
            ),
            ttl=600,
        )
        informacoes_p_individual = informacoes_p_individual.drop(
            columns=["rn", "Tipo de interação"]
        )
        informacoes_p_individual["Numero do Processo"] = informacoes_p_individual[
            "Numero do Processo"
        ].astype("str")
        informacoes_p_individual["Valor"] = informacoes_p_individual["Valor"].astype(
            "str"
        )
        informacoes_p_individual["Valor"] = "R$ " + informacoes_p_individual["Valor"]
    if ids_lista_ids_sc:
        informacoes_sc = conn.query(
            query_informacoes_processos(
                "process_simple_query", ids_lista_ids_sc, data_filtro[0], data_filtro[1]
            ),
            ttl=600,
        )
        informacoes_sc = informacoes_sc.drop(columns=["rn", "Tipo de interação"])
        informacoes_sc["Numero do Processo"] = informacoes_sc[
            "Numero do Processo"
        ].astype("str")
        informacoes_sc["Valor"] = informacoes_sc["Valor"].astype("str")
        informacoes_sc["Valor"] = "R$ " + informacoes_sc["Valor"]
    if ids_lista_ids_nd:
        informacoes_nd = conn.query(
            query_informacoes_processos(
                "process_debt_negotiation",
                ids_lista_ids_nd,
                data_filtro[0],
                data_filtro[1],
            ),
            ttl=600,
        )
        informacoes_nd = informacoes_nd.drop(columns=["rn", "Tipo de interação"])
        informacoes_nd["Valor"] = informacoes_nd["Valor"].astype("str")
        informacoes_nd["Valor"] = "R$ " + informacoes_nd["Valor"]

    # Aplicando a função em todas as células das colunas solution e description

    if ids_lista:

        if processos_aux.empty or not ids_lista:
            st.text("Não existe processos desse tipo")
        else:
            col61, col62 = st.columns([4, 1])
            with col61:
                st.dataframe(processos_aux, use_container_width=True)
            with col62:
                processos_aux.to_excel("empresas.xlsx", index=False)

                with open("empresas.xlsx", "rb") as file:
                    btn = st.download_button(
                        label="Baixar dados em excel",
                        data=file,
                        file_name="empresas.xlsx",
                    )

    else:
        st.text("Não existe processos desse tipo")

    with st.expander("Gerar relátorios"):
        st.text(
            "Nesse ponto você pode gerar o relátorio com as informações obtidas e ainda selecionar alguns filtros"
        )

        col51, col52 = st.columns([6, 4])

        with col51:
            tem_classifica = st.toggle(
                "Relátorio com as tabelas de classificação", value=False
            )

        dt_in = pd.to_datetime(data_filtro[0], format="%d/%m/%Y")
        dt_in = dt_in.strftime("%d/%m/%Y")
        dt_fin = pd.to_datetime(data_filtro[1], format="%d/%m/%Y")
        dt_fin = dt_fin.strftime("%d/%m/%Y")
        pdf = PDF(
            dt_in, dt_fin
        )  # Passando dt_in e dt_fin ao criar uma instância da classe PDF

        def adiciona_tabela(titulo, data):

            pdf.set_font("Times", "B", 12)
            pdf.alias_nb_pages()
            pdf.cell(0, 10, f"{titulo}", 0, 0, "C")
            pdf.ln(10)
            pdf.create_table(data)

        pdf.add_page()
        adiciona_tabela("Processos por tipo", tipo_processo)
        adiciona_tabela("Processos por origem", origem_processo)

        if tem_classifica:
            for clas in classificacao_unicos:
                # Filter the DataFrame for the current unique value
                classifica_teste = classifica_tree.loc[
                    classifica_tree["Classificação 1"] == clas
                ]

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

        # adiciona_tabela('Reclamações individuais', informacoes_p_individual)
        # adiciona_tabela('Negociações de divida', informacoes_nd)
        # adiciona_tabela('Simples Consulta',informacoes_sc )
        pdf.add_page()
        for inte in interacao_unicos:
            # Filter the DataFrame for the current unique value
            inte_teste = interacao_status.loc[interacao_status["Status"] == inte]

            # Drop the specified columns if they exist in the DataFrame
            columns_to_drop_2 = ["Status"]
            existing_columns_to_drop_2 = [
                col for col in columns_to_drop_2 if col in inte_teste.columns
            ]
            inte_teste = inte_teste.drop(columns=existing_columns_to_drop_2)

            adiciona_tabela(f"Status da interação: {inte}", inte_teste)

        pdf.output(f"relatorio_empresas_{data_filtro[1]}.pdf", "F")

        # Criando o pdf visual
        fig_origem.save("imagens/imagens_empresas/grafico_origem.png", ppi=350)
        fig_activeProcess.save(
            "imagens/imagens_empresas/grafico_processos_status.png", ppi=350
        )
        fig_reclamacao_mes.save(
            "imagens/imagens_empresas/fig_reclamacao_mes.png", ppi=350
        )
        fig_interacoes.save("imagens/imagens_empresas/fig_interacoes.png", ppi=350)
        fig_classifica.write_image(
            "imagens/imagens_empresas/fig_classifica.png", scale=4
        )

        def add_image_with_border(self, image_path, x, y, w, h, border_width=2):
            # Adiciona a imagem
            # self.rect(x-1.5, y-1.5, w+3, h+3, style='D', round_corners=True)

            self.image(image_path, x=x, y=y, w=w, h=h)

        def add_image_with_border2(self, image_path, x, y, w, h, border_width=2):
            # Adiciona a imagem
            # self.rect(x-1.5, y-1.5, w+3, h+6, style='D', round_corners=True)

            self.image(image_path, x=x, y=y + 3, w=w, h=h)
            # Adiciona uma borda ao redor da imagem

        pdf2 = PDF(dt_in, data_filtro[1])
        pdf2.add_page()
        pdf2.text(160, 15, f"Relátorio sobre {nome}")
        pdf2.set_draw_color(200)
        pdf2.set_fill_color(207, 241, 255)
        pdf2.rect(3, 3, 204, 291, style="D", round_corners=False)
        add_image_with_border(
            pdf2,
            "imagens/imagens_empresas/grafico_origem.png",
            x=5,
            y=40,
            w=97.5,
            h=97.5,
            border_width=2,
        )
        add_image_with_border(
            pdf2,
            "imagens/imagens_empresas/grafico_tipo_processo.png",
            x=107.5,
            y=40,
            w=97.5,
            h=97.5,
            border_width=2,
        )
        add_image_with_border2(
            pdf2,
            "imagens/imagens_empresas/fig_classifica.png",
            x=5,
            y=146,
            w=200,
            h=130,
            border_width=2,
        )
        pdf2.add_page()
        pdf2.text(160, 15, f"Relátorio sobre {nome}")
        pdf2.set_draw_color(200)
        pdf2.rect(3, 3, 204, 291, style="D", round_corners=False)
        add_image_with_border(
            pdf2,
            "imagens/imagens_empresas/fig_reclamacao_mes.png",
            x=5,
            y=40,
            w=200,
            h=70,
            border_width=2,
        )
        add_image_with_border(
            pdf2,
            "imagens/imagens_empresas/fig_interacoes.png",
            x=5,
            y=120,
            w=200,
            h=70,
            border_width=2,
        )
        pdf2.output(f"relatorio_empresas_grafico_{data_filtro[1]}.pdf", "F")

        with col52:
            col521, col522 = st.columns(2)
            with col521:
                st.text("Relatório Estatístico")
                with open(f"relatorio_empresas_{data_filtro[1]}.pdf", "rb") as file:
                    file_bytes = file.read()
                    btn = st.download_button(
                        label="Baixar PDF",
                        data=file_bytes,
                        file_name=f"relatorio_empresas_{data_filtro[1]}.pdf",
                    )
            with col522:
                st.text("Relatório Gráfico")
                with open(
                    f"relatorio_empresas_grafico_{data_filtro[1]}.pdf", "rb"
                ) as file:
                    file_bytes = file.read()
                    btn = st.download_button(
                        label="Baixar PDF",
                        data=file_bytes,
                        file_name=f"relatorio_empresas_grafico_{data_filtro[1]}.pdf",
                    )
