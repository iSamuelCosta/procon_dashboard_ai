#Importando as bibliotecas necessarias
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
from gerar_pdf import *
from greenlet import getcurrent
#from grafico_visual_funcionario_especifico import *

def convert_df(df):
    # IMPORTANT: Cache the conversion to prevent computation on every rerun
    return df.to_csv(index=False).encode('utf-8')

def tabela_funcionario(data, tituloexel):
    

    col5, col6 = st.columns([5, 1])

    with col5:
        st.dataframe(data, use_container_width=True, hide_index=True)

    with col6:
        data.to_excel(f'{tituloexel}.xlsx', index=False)

        with open(f"{tituloexel}.xlsx", "rb") as file:
            btn = st.download_button(
                label="Baixar dados em excel",
                data=file,
                file_name=f"{tituloexel}.xlsx",
            )
#Função usada para criar a tabela e a imagem de análise do funcionario
def imagem_funcionario(query, ids, tituloexel, titulo, descricao):

    df_opcoes = tipos_interacoes[tipos_interacoes['id'].isin(ids)]

    
    
    with st.container(border=True):
        st.header(titulo)  
        st.caption(descricao)
        
        if df_opcoes.shape[0] == 1:
            ids_query = f"({', '.join(map(str, ids))})"

            data = conn.query(query(data_filtro[0], data_filtro[1], ids_query), ttl=600)
            data = trata_dataframe(data)
            fig = imagens_produtividade_funicionarios(data, titulo)
            st.altair_chart(fig, use_container_width=True)   
            with st.expander("Mostrar dados em tabela"):
                tabela_funcionario(data, tituloexel)

                
        if df_opcoes.shape[0] > 1:
            filtro = st.multiselect("Selecione os tipos de interação", df_opcoes['name'])
            if not filtro:
                filtro = df_opcoes['name'].tolist()
            
            df_query = tipos_interacoes[tipos_interacoes['name'].isin(filtro)]
            lista_query = df_query['id'].tolist()
            ids_query = f"({', '.join(map(str, lista_query))})"

            data = conn.query(query(data_filtro[0], data_filtro[1], ids_query), ttl=600)
            
            if data.shape[0] == 0:
                st.text("Não tem informações")
            else:
                data = trata_dataframe(data)
                fig = imagens_produtividade_funicionarios(data, titulo)
                
                st.altair_chart(fig, use_container_width=True)   
                with st.expander("Mostrar dados em tabela"):
                    tabela_funcionario(data, tituloexel)
    
    return data


    
    
    


#setando a configuração da pagina
st.set_page_config(layout='wide', page_title="Procon Uberlandia")


def local_css(file_name):
    with open(file_name) as f:
        st.markdown('<style>{}</style>'.format(f.read()), unsafe_allow_html=True)

local_css("styles.css")

def trata_dataframe(df):
        all_zeros = (df == 0).all(axis=0)
        non_zeres = all_zeros[all_zeros == False].index
        lista = non_zeres
        df2 = df[lista]

        return df2

    



#####################################
#########Pegando os dados############
#####################################

conn = st.connection('mysql', type='sql')
conn2 = st.connection('mysql_2', type='sql')



left_co, cent_co,last_coco = st.columns([1,1,1])
df_data = conn.query(query_datas(), ttl=600)
caminho_imagens_uberlandia = 'imagens/Logos PROCON-02 4.svg'
with cent_co:
    st.image(caminho_imagens_uberlandia, use_column_width=True)
with last_coco:
    
    data_filtro = st.date_input('Selecione um período', (df_data['menor_data'].min(), df_data['maior_data'].max()), format="DD/MM/YYYY")

if len(data_filtro) < 2: # type: ignore
    
    with st.spinner('Esperando uma segunda data...'):
        time.sleep(5)
else:
    data_filtro = list(data_filtro) if data_filtro else [None, None] # type: ignore

    tipos_interacoes=conn.query(pega_tipo_interacoes(), ttl=6000)
             
    
    #Tabela atendimentos realizados
    df_funcionarios_atendimento_mes = imagem_funcionario(query_atendimentos_funcionario_atendimento_mes, [20, 21, 150], 'atendimentos',"Produtividade - Interações no Atendimento","É analisado os processos inicializados no atendimento")
        
    #Tabela Saneamentos realizados
    df_funcionarios_saneamento_mes = imagem_funcionario(query_atendimentos_saneamento_funcionarios_mes,[19], 'atendimentosSaneamento','Produtividade - Responsaveis no Saneamento', 'É analizado quantos processos o colaborador do saneameamento foi alocado como responsável' )

    df_funcionarios_saneamento_mes_interacao = imagem_funcionario(query_atendimentos_saneamento_interacoes, [13,114,129,183], 'atendimentosSaneamentoInteracao', 'Produtividade - Interações no Saneamento', "É analizado as notificações emitidas por colaborador")

    df_funcionarios_saneamento_mes_audiencia = imagem_funcionario(query_atendimentos_saneamento_interacoes, [42],'atendimentosSaneamentoAudiencia', 'Produtividade - Saneamento Audiências', "É analizado as audiências agendadas por colaborador" )
    
    df_funcionarios_saneamento_mes_resolvido = imagem_funcionario(query_atendimentos_saneamento_funcionarios_resolvido, [111], 'atendimentosSaneamentoResolvido', 'Produtividade - Saneamento  Resolvidos', "É analizado os processos resolvidos por colaborador")  
    
    df_funcionarios_saneamento_mes_arquivado=imagem_funcionario(query_atendimentos_saneamento_funcionarios_arquivado, [9, 10, 11, 12, 201, 202, 204, 231, 236],'atendimentosSaneamentoArquivado', 'Produtividade - Saneamento  Arquivado', "É analizado os processos arquivados por colaborador" )
  
    df_fale_procon_tratativa = imagem_funcionario(query_faleprocon, [191,192], 'faleprocontratativa', "Fale Procon - Tratativas por telefone", "É analizado as tratativas por telefode por colaborador")

    df_fale_procon_arquivamentos = imagem_funcionario(query_faleprocon, [9,10,11,12,201,204,208,231,240], 'faleproconarquivamento', "Fale Procon - Arquivamentos", "É analizado os arquivamentos por telefode por colaborador")

    df_fale_procon_solicitacao = imagem_funcionario(query_faleprocon, [194,210,213,225,226], 'faleprocondocumentos', "Fale Procon - Solicitação de Documentos", "É analizado a solicitação de documentos por telefode por colaborador")
    

      # Ordene o DataFrame pelos valores da variável que está no eixo X

    with st.expander("Analisar funcionarios"):
        st.text("Nesse ponto você pode analisar os funcionarios individualmente")
        table_grupo_funcionario = conn.query(pega_grupos_funcionarios(), ttl = 600)
        colanf1, colanf2 = st.columns(2)
        with colanf1:
            grupo_funcionario = st.selectbox("Qual grupo quer analizar?", table_grupo_funcionario['description'], index=9)
        filtro_grupo_funcionario = table_grupo_funcionario[table_grupo_funcionario['description']==grupo_funcionario]
        id_grupo_funcionario = filtro_grupo_funcionario['group_id'].iloc[0]
        
        table_nomes_funcionarios = conn.query(pega_nome_funcionario(id_grupo_funcionario),ttl=600)

        with colanf2:
            nome_funcionario = st.selectbox("Qual funcionario quer analizar?", table_nomes_funcionarios['name'], 0)
        filtro_nome_funcionario = table_nomes_funcionarios[table_nomes_funcionarios['name']==nome_funcionario]
        if filtro_nome_funcionario.shape[0] == 0:
            st.text("Não tem informações")
        else:
            cpf_nome_funcionario = filtro_nome_funcionario['login'].iloc[0]
            
            interacoes_por_dia_funcionarios = conn.query(pega_interacoes_dia_funcionario(data_filtro[0], data_filtro[1], cpf_nome_funcionario), ttl=600)
            media_interacoes_por_dia_funcionarios = interacoes_por_dia_funcionarios['Numero de Interações'].mean()
            
            interacoes_mes_sem_filtro = conn.query(pega_interacoes_mes_funcionario_sem_filtro(cpf_nome_funcionario), ttl=600)
        
            if interacoes_mes_sem_filtro.shape[0] == 0:
                st.text("Não tem informações")
            else:

                media_interacoes_mes_sem_filtro = interacoes_mes_sem_filtro['Numero de Interações'].mean()
                
                qtd_interacoes_ultimo_mes = interacoes_mes_sem_filtro['Numero de Interações'].iloc[-2]

                qtd_interacoes_mes_atual = interacoes_mes_sem_filtro['Numero de Interações'].iloc[-1]

                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    with st.container(border=True):
                        st.metric("Média de interações por dia", f"{media_interacoes_por_dia_funcionarios:.2f}")
                
                with col2:
                    with st.container(border=True):
                        st.metric("Média de interações por mês", f"{media_interacoes_mes_sem_filtro:.2f}")

                with col3:
                    with st.container(border=True):
                        st.metric("Quantidade de interações no último mês", qtd_interacoes_ultimo_mes)

                with col4:
                    with st.container(border=True):
                        st.metric("Quantidade de interações no mês atual", qtd_interacoes_mes_atual)

                metrics = [
                    "Média de interações por dia",
                    "Média de interações por mês",
                    "Interações no último mês",
                    "Interações no mês atual"
                ]

                values = [
                    str(f"{media_interacoes_por_dia_funcionarios:.2f}"),
                    str(f"{media_interacoes_mes_sem_filtro:.2f}"),
                    str(qtd_interacoes_ultimo_mes),
                    str(qtd_interacoes_mes_atual)
                ]


            todas_interacoes_funcionario = conn.query(pega_todas_interacoes_funcionario(data_filtro[0], data_filtro[1], cpf_nome_funcionario), ttl=600)
            fig_todas_interacoes = criar_grafico_horizontal(todas_interacoes_funcionario,'Quantidade de interações','Nome', "Todas interações do funcionario", True, 500)
            st.altair_chart(fig_todas_interacoes, use_container_width=True)

            ultimas_interacoes_funcionario = conn.query(pega_ultimas_interacoes_funcionario(data_filtro[0], data_filtro[1], cpf_nome_funcionario), ttl=600)
            fig_ultimas_interacoes = criar_grafico_horizontal(ultimas_interacoes_funcionario,'Quantidade de interações','Nome', "Ultimas interações do funcionario", True, 300)
            st.altair_chart(fig_ultimas_interacoes, use_container_width=True)

            fig_interacoes_dia_funcionarios = criar_grafico_linhas(interacoes_por_dia_funcionarios, 'dia', 'Numero de Interações', "Interações por dia", 320)
            st.altair_chart(fig_interacoes_dia_funcionarios, use_container_width=True)

            interacoes_por_mes_funcionarios = conn.query(pega_interacoes_mes_funcionario(data_filtro[0], data_filtro[1], cpf_nome_funcionario), ttl=600)
            fig_interacoes_mes_funcionarios = criar_grafico_linhas(interacoes_por_mes_funcionarios, 'mes_ano', 'Numero de Interações', "Interações por mês", 320)
            st.altair_chart(fig_interacoes_mes_funcionarios, use_container_width=True)

        #     fig_todas_interacoes.save('imagens/funcionarios/todas_interacoes_funcionario.png', ppi = 500)
        #     fig_ultimas_interacoes.save('imagens/funcionarios/ultimas_interacoes_funcionario.png', ppi = 500)
        #     fig_interacoes_dia_funcionarios.save('imagens/funcionarios/interacoes_dia_funcionarios.png', ppi = 500)
        #     fig_interacoes_mes_funcionarios.save('imagens/funcionarios/interacoes_mes_funcionarios.png', ppi = 500)

        #     altura = max(50, 8 * todas_interacoes_funcionario.shape[0])



        #     pdf_funcionario = grafico_visual_funcionario_especifico(data_filtro[0], data_filtro[1], nome_funcionario, grupo_funcionario, metrics, values, altura)
        #     with open("grafico_visual_funcionario_especifico.pdf", "rb") as file:
        #         file_bytes = file.read()
        #         btn = st.download_button(
        #             label="Download PDF",
        #             data=file_bytes,
        #             file_name="grafico_visual_funcionario_especifico.pdf"
        #         )

            



        # with st.expander("Gerar relátorios"):
        #     st.text("Nesse ponto você pode gerar o relátorio com as informações obtidas e ainda selecionar alguns filtros")

        #     dt_in = pd.to_datetime(data_filtro[0], format='%d/%m/%Y')
        #     dt_in=dt_in.strftime('%d/%m/%Y')
        #     dt_fin = pd.to_datetime(data_filtro[1], format='%d/%m/%Y')
        #     dt_fin=dt_fin.strftime('%d/%m/%Y')
        #     pdf = PDF(dt_in, dt_fin)  # Passando dt_in e dt_fin ao criar uma instância da classe PDF

        #     def adiciona_tabela(titulo, data):
        #         pdf.add_page()
        #         pdf.set_font('Times', 'B', 12)
        #         pdf.alias_nb_pages()
        #         pdf.cell(0, 10, f'{titulo}', 0, 0, 'C')
        #         pdf.ln(10)
        #         pdf.create_table(data)
            
        #     adiciona_tabela('Produção Atendimento', df_funcionarios_atendimento_mes)
            
        #     adiciona_tabela('Produção Saneamento',df_funcionarios_saneamento_mes )
            
        #     adiciona_tabela('Produção Saneamento Interação', df_funcionarios_saneamento_mes_interacao) 
            
        #     adiciona_tabela('Produção Saneamento Audiência', df_funcionarios_saneamento_mes_audiencia)
            
        #     adiciona_tabela('Produção Saneamento Resolvido', df_funcionarios_saneamento_mes_resolvido )
            
        #     adiciona_tabela('Produção Saneamento Arquivado',df_funcionarios_saneamento_mes_arquivado )
            
        #     adiciona_tabela('Fale Procon Tratativa', df_fale_procon_tratativa)

        #     adiciona_tabela('Fale Procon Arquivamentos', df_fale_procon_arquivamentos)

        #     adiciona_tabela('Fale Procon Solicitação de Documentos', df_fale_procon_solicitacao)
                    
            
        #     pdf.ln(12)

        #     pdf.output('relatorio_funcionarios.pdf', 'F')
                
        #     with open("relatorio_funcionarios.pdf", "rb") as file:
        #         file_bytes = file.read()
        #         btn = st.download_button(
        #             label="Download PDF",
        #             data=file_bytes,
        #             file_name="relatorio_funcionarios.pdf"
        #         )
