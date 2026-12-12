import streamlit as st
from revenda.admin import render_admin_panel
from revenda.database import autenticar_usuario, cadastrar_loja_teste
from revenda.loja import render_loja_panel

st.set_page_config(page_title="Pulse SaaS Veículos", page_icon="🏍️", layout="wide")

if "auth" not in st.session_state:
    st.session_state["auth"] = None

if st.session_state["auth"] is None:
    col_l, col_c, col_r = st.columns([1, 1.6, 1])
    with col_c:
        st.title("🔑 Acessar Sistema Privado")
        st.caption("Pulse SaaS Veículos — Gestão de Compra, Venda, Lucro e Garantia")

        aba_login, aba_teste = st.tabs(["🔑 Entrar no Sistema", "🎁 Testar Grátis por 10 Dias"])

        with aba_login:
            with st.form("login_form"):
                usuario = st.text_input("Usuário Administrativo / Loja")
                senha = st.text_input("Senha", type="password")
                if st.form_submit_button("Entrar no Sistema", use_container_width=True, type="primary"):
                    auth_data = autenticar_usuario(usuario.strip().lower() if usuario.strip() != "admin" else usuario.strip(), senha)
                    if auth_data:
                        st.session_state["auth"] = auth_data
                        st.rerun()
                    else:
                        st.error("Usuário ou senha inválidos.")

        with aba_teste:
            st.info("Crie sua conta agora e teste todas as funções gratuitamente por **10 dias**, sem compromisso.")
            with st.form("form_auto_cadastro", clear_on_submit=True):
                nome_loja = st.text_input("Nome da sua Loja / Revenda", placeholder="Ex: Fortaleza Motos & Carros")
                whatsapp = st.text_input("WhatsApp com DDD", placeholder="Ex: 85999999999")
                c1, c2 = st.columns(2)
                novo_user = c1.text_input("Escolha um Usuário", placeholder="Ex: fortalezamotos").strip().lower()
                nova_senha = c2.text_input("Crie uma Senha", type="password")

                if st.form_submit_button("🚀 Começar Teste Grátis de 10 Dias", use_container_width=True, type="primary"):
                    if nome_loja and whatsapp and novo_user and nova_senha:
                        try:
                            loja_criada = cadastrar_loja_teste(nome_loja, whatsapp, novo_user, nova_senha)
                            if loja_criada:
                                st.session_state["auth"] = {"role": "loja", "perfil": "dono", "dados": loja_criada}
                                st.rerun()
                        except Exception as e:
                            st.error("Este usuário já está em uso. Escolha outro nome de usuário.")
                    else:
                        st.warning("Preencha todos os campos para liberar seu acesso grátis.")
else:
    role = st.session_state["auth"]["role"]
    dados = st.session_state["auth"]["dados"]

    if role == "admin":
        render_admin_panel()
    elif role == "loja":
        perfil = st.session_state["auth"].get("perfil", "dono")
        render_loja_panel(dados, perfil)
