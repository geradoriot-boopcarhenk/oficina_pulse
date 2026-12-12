import streamlit as st
from revenda.admin import render_admin_panel
from revenda.database import autenticar_usuario
from revenda.loja import render_loja_panel

st.set_page_config(page_title="Pulse SaaS Veículos", page_icon="🏍️", layout="wide")

if "auth" not in st.session_state:
    st.session_state["auth"] = None

if st.session_state["auth"] is None:
    col_l, col_c, col_r = st.columns([1, 1.5, 1])
    with col_c:
        st.title("🏍️🚗 Pulse SaaS Veículos")
        st.caption("Sistema de Gestão de Compra, Venda, Lucro e Garantia")
        with st.form("login_form"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            if st.form_submit_button("Entrar no Sistema", use_container_width=True, type="primary"):
                auth_data = autenticar_usuario(usuario.strip(), senha)
                if auth_data:
                    st.session_state["auth"] = auth_data
                    st.rerun()
                else:
                    st.error("Usuário ou senha inválidos.")
else:
    role = st.session_state["auth"]["role"]
    dados = st.session_state["auth"]["dados"]
    if role == "admin":
        render_admin_panel()
    elif role == "loja":
        perfil = st.session_state["auth"].get("perfil", "dono")
        render_loja_panel(dados, perfil)
