from querys import *
from cria_imagens import *
import pandas as pd
import streamlit as st


def processByCompany(conn, conn2, data_filtro):
    cnpj_mais_reclamado_tipo = conn.query(
        query_processo_empresas_tipo(data_filtro[0], data_filtro[1]), ttl=600
    )
    lista_cnpj = cnpj_mais_reclamado_tipo["cnpj"].to_list()
    nomes_empresas = conn2.query(query_pega_nome_empresa_lista(lista_cnpj), ttl=600)
    print(nomes_empresas)
    print(cnpj_mais_reclamado_tipo)
    empresas_mais_reclamadas = pd.merge(
        cnpj_mais_reclamado_tipo, nomes_empresas, on="cnpj", how="inner"
    )

    selecao_12_temp = st.multiselect(
        "Selecione o tipo dos processos 123",
        empresas_mais_reclamadas["Tipo"].unique(),
    )
    if selecao_12_temp:
        empresas_mais_reclamadas = empresas_mais_reclamadas[
            empresas_mais_reclamadas["Tipo"].isin(selecao_12_temp)
        ]

        fig_empresas_reclamadas_tip = criar_grafico_horizontal_segmento(
            empresas_mais_reclamadas,
            "Processos",
            "Nome",
            "Empresas com mais processos",
            "Tipo",
            "Tipo de Processo",
            180,
            True,
            (empresas_mais_reclamadas.shape[0]) * 22,
        )

        with st.container(height=400, border=False):
            st.altair_chart(fig_empresas_reclamadas_tip, use_container_width=True)
