import streamlit as st

def info_tooltip(textp):
    """
    Função para criar um tooltip de informação.
    """
    # Adiciona o CSS para o tooltip
    st.markdown(
        f"""
        <style>
        .tooltip {{
        position: relative;
        display: inline-block;
        cursor: pointer;
        margin-top: 25px; /* Adiciona uma margem superior */
        }}

        .tooltip .tooltiptext {{
        visibility: hidden;
        width: 300px; /* Aumenta a largura */
        background-color: #f9f9f9;
        color: #000;
        text-align: center;
        border-radius: 5px;
        padding: 10px; /* Aumenta o padding */
        font-size: 16px; /* Aumenta o tamanho da fonte */
        position: absolute;
        z-index: 1;
        bottom: 125%; /* Position above the text */
        left: 50%;
        margin-left: -200px; /* Ajusta para centralizar */
        opacity: 0;
        transition: opacity 0.3s;
        box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.1);
        }}

        .tooltip:hover .tooltiptext {{
        visibility: visible;
        opacity: 1;
        }}
        </style>
        <div class="tooltip">
        <img src="https://cdn-icons-png.flaticon.com/512/157/157933.png" alt="info" width="30" height="30"> <!-- Aumenta o tamanho da imagem -->
        <span class="tooltiptext">{textp}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )