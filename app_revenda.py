import urllib.parse
import streamlit as st
from revenda.admin import render_admin_panel
from revenda.database import autenticar_usuario, cadastrar_loja_teste
from revenda.loja import render_loja_panel
from revenda.ui_theme import aplicar_tema_pro, get_svg_auto_moto

st.set_page_config(page_title="Pulse SaaS Veículos", page_icon="🏎️", layout="wide")
aplicar_tema_pro()

# Seu WhatsApp comercial para receber pedidos de planos/setup
WHATSAPP_COMERCIAL = "5585999999999"

if "auth" not in st.session_state:
    st.session_state["auth"] = None

if st.session_state["auth"] is None:
    col_l, col_c, col_r = st.columns([0.8, 2.2, 0.8])
    with col_c:
        st.markdown(f"""
        <div class="login-header">
            {get_svg_auto_moto(96)}<br>
            <div class="login-badge">PLATAFORMA DE GESTÃO AUTOMOTIVA</div>
            <h1 class="login-title">Pulse Veículos Pro</h1>
            <p class="login-sub">Controle inteligente de compra, venda, lucro líquido e garantia em PDF</p>
        </div>
        """, unsafe_allow_html=True)

        aba_login, aba_teste, aba_planos = st.tabs([
            "🔐 Entrar na Conta",
            "🎁 Testar Grátis por 10 Dias",
            "💎 Planos & Preços"
        ])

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

        with aba_planos:
            p1, p2, p3 = st.columns(3)

            with p1:
                st.markdown("""
                <div style="background:#161e2e; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:18px; min-height:290px;">
                    <span style="color:#94a3b8; font-size:12px; font-weight:700;">PLANO ENTRADA</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 89,90<span style="font-size:13px; color:#94a3b8;">/mês</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Ideal para revendedores autônomos e lojas pequenas.</p>
                    <ul style="font-size:12.5px; color:#94a3b8; padding-left:16px;">
                        <li>1 Acesso Proprietário</li>
                        <li>Estoque Carros e Motos</li>
                        <li>Cálculo de Lucro Líquido</li>
                        <li>Recibo + Garantia 3 Meses PDF</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                msg_b = urllib.parse.quote("Olá! Tenho interesse no Plano Entrada (R$ 89,90/mês) do Pulse Veículos Pro.")
                st.link_button("Assinar Plano Entrada", f"https://wa.me{WHATSAPP_COMERCIAL}?text={msg_b}", use_container_width=True)

            with p2:
                st.markdown("""
                <div style="background:linear-gradient(180deg, #1f2937 0%, #111827 100%); border:2px solid #ef4444; border-radius:14px; padding:18px; min-height:290px;">
                    <span style="background:#ef4444; color:#fff; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700;">MAIS ESCOLHIDO</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 149,90<span style="font-size:13px; color:#94a3b8;">/mês</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Completo para revendas com equipe de vendas.</p>
                    <ul style="font-size:12.5px; color:#e2e8f0; padding-left:16px;">
                        <li>Acesso Proprietário + Vendedores</li>
                        <li>Vendedor não vê custo/lucro</li>
                        <li>Logomarca da Loja no PDF</li>
                        <li>Despesas Fixas + Backup CSV</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                msg_p = urllib.parse.quote("Olá! Quero contratar o Plano Profissional (R$ 149,90/mês) do Pulse Veículos Pro.")
                st.link_button("🚀 Assinar Profissional", f"https://wa.me{WHATSAPP_COMERCIAL}?text={msg_p}", use_container_width=True, type="primary")

            with p3:
                st.markdown("""
                <div style="background:#161e2e; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:18px; min-height:290px;">
                    <span style="color:#94a3b8; font-size:12px; font-weight:700;">IMPLANTAÇÃO VIP</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 199,00<span style="font-size:13px; color:#94a3b8;"> única</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Deixamos sua loja pronta para rodar no mesmo dia.</p>
                    <ul style="font-size:12.5px; color:#94a3b8; padding-left:16px;">
                        <li>Cadastro inicial do seu estoque</li>
                        <li>Configuração da logo e CNPJ</li>
                        <li>Criação dos logins da equipe</li>
                        <li>Treinamento rápido via WhatsApp</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                msg_s = urllib.parse.quote("Olá! Gostaria de contratar a Implantação VIP do Pulse Veículos Pro.")
                st.link_button("Contratar Implantação", f"https://wa.me{WHATSAPP_COMERCIAL}?text={msg_s}", use_container_width=True)
else:
    role = st.session_state["auth"]["role"]
    dados = st.session_state["auth"]["dados"]

    if role == "admin":
        render_admin_panel()
    elif role == "loja":
        perfil = st.session_state["auth"].get("perfil", "dono")
        render_loja_panel(dados, perfil)
