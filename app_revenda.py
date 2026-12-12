import streamlit as st
from revenda.admin import render_admin_panel
from revenda.database import autenticar_usuario, cadastrar_loja_teste
from revenda.loja import render_loja_panel
from revenda.ui_theme import aplicar_tema_pro, get_svg_auto_moto

st.set_page_config(page_title="Pulse SaaS Veículos", page_icon="🏎️", layout="wide")
aplicar_tema_pro()

if "auth" not in st.session_state:
    st.session_state["auth"] = None

if st.session_state["auth"] is None:
    col_l, col_c, col_r = st.columns([1, 1.4, 1])
    with col_c:
        st.markdown(f"""
        <div class="login-header">
            {get_svg_auto_moto(96)}<br>
            <div class="login-badge">PLATAFORMA DE GESTÃO AUTOMOTIVA</div>
            <h1 class="login-title">Pulse Veículos Pro</h1>
            <p class="login-sub">Controle inteligente de compra, venda, lucro líquido e garantia em PDF</p>
        </div>
        """, unsafe_allow_html=True)

        aba_login, aba_teste = st.tabs(["🔐 Entrar na Conta", "🎁 Testar Grátis por 10 Dias"])

        with aba_login:
            with st.form("login_form"):
                usuario = st.text_input("Usuário", placeholder="Digite seu usuário de acesso")
                senha = st.text_input("Senha", type="password", placeholder="••••••••")
                if st.form_submit_button("Acessar Painel", use_container_width=True, type="primary"):
                    user_clean = usuario.strip().lower() if usuario.strip() != "admin" else usuario.strip()
                    auth_data = autenticar_usuario(user_clean, senha)
                    if auth_data:
                        st.session_state["auth"] = auth_data
                        st.rerun()
                    else:
                        st.error("Usuário ou senha incorretos.")

        with aba_teste:
            st.caption("Liberação imediata por **10 dias grátis**. Sem cartão de crédito.")
            with st.form("form_auto_cadastro", clear_on_submit=True):
                nome_loja = st.text_input("Nome da sua Loja / Revenda", placeholder="Ex: Elite Car & Moto")
                whatsapp = st.text_input("WhatsApp com DDD", placeholder="Ex: 85999999999")
                c1, c2 = st.columns(2)
                novo_user = c1.text_input("Usuário desejado", placeholder="Ex: elitecar").strip().lower()
                nova_senha = c2.text_input("Crie uma Senha", type="password", placeholder="Mínimo 6 caracteres")

                if st.form_submit_button("🚀 Liberar Meu Acesso Grátis", use_container_width=True, type="primary"):
                    if nome_loja and whatsapp and novo_user and nova_senha:
                        try:
                            loja_criada = cadastrar_loja_teste(nome_loja, whatsapp, novo_user, nova_senha)
                            if loja_criada:
                                st.session_state["auth"] = {"role": "loja", "perfil": "dono", "dados": loja_criada}
                                st.rerun()
                        except Exception:
                            st.error("Este usuário já está em uso. Tente outro.")
                    else:
                        st.warning("Preencha todos os campos para começar.")
else:
    role = st.session_state["auth"]["role"]
    dados = st.session_state["auth"]["dados"]

    if role == "admin":
        render_admin_panel()
    elif role == "loja":
        perfil = st.session_state["auth"].get("perfil", "dono")
        render_loja_panel(dados, perfil)
