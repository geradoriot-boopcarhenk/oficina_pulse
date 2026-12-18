import urllib.parse
# app.py - Versao Enterprise SaaS Motos com Painel Mestre e Cobrancas
import streamlit as st
import io
import os as os_mod
import re as regex_mod
from datetime import datetime, timezone, timedelta
from PIL import Image
from fpdf import FPDF

def formatar_data_br(data_iso):
    fuso_br = timezone(timedelta(hours=-3))
    if not data_iso:
        return datetime.now(fuso_br).strftime("%d/%m/%Y às %H:%M")
    try:
        dt = datetime.fromisoformat(str(data_iso).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(fuso_br).strftime("%d/%m/%Y às %H:%M")
    except Exception:
        return str(data_iso)[:16]

def configurar_fonte_utf8(pdf):
    caminhos_reg = [
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf"
    ]
    caminhos_bold = [
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
    ]
    reg = next((c for c in caminhos_reg if os_mod.path.exists(c)), None)
    bold = next((c for c in caminhos_bold if os_mod.path.exists(c)), None)
    if reg and bold:
        pdf.add_font("CustomUTF8", "", reg)
        pdf.add_font("CustomUTF8", "B", bold)
        return "CustomUTF8", True
    return "Helvetica", False

def fmt_txt(texto, utf8_ok):
    s = str(texto)
    return s if utf8_ok else s.encode("latin-1", "replace").decode("latin-1")

def gerar_pdf_os(nome_oficina, nome_cliente, descricao, status, os_id, data_os="", logo_b64=None, tel_cliente="", cpf_cliente="", pecas_estoque=None, dados_oficina=None):
    pdf = FPDF()
    pdf.add_page()
    fonte, utf8_ok = configurar_fonte_utf8(pdf)
    
    # 1. Logomarca como marca d'agua em pagina inteira (A4: 210x297mm)
    if logo_b64:
        try:
            img_bytes = base64.b64decode(logo_b64)
            img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
            
            # Ajusta a imagem para cobrir toda a proporcao A4 (crop centralizado sem distorcer)
            target_ratio = 210.0 / 297.0
            w, h = img.size
            if (w / h) > target_ratio:
                new_w = int(h * target_ratio)
                left = (w - new_w) // 2
                img = img.crop((left, 0, left + new_w, h))
            else:
                new_h = int(w / target_ratio)
                top = (h - new_h) // 2
                img = img.crop((0, top, w, top + new_h))
                
            img = img.resize((840, 1188), Image.Resampling.LANCZOS)
            fundo_branco = Image.new("RGBA", img.size, (255, 255, 255, 255))
            alpha = img.split()[3].point(lambda p: int(p * 0.08))
            img.putalpha(alpha)
            marca_agua = Image.alpha_composite(fundo_branco, img).convert("RGB")
            
            buf = io.BytesIO()
            marca_agua.save(buf, format="PNG")
            buf.seek(0)
            pdf.image(buf, x=0, y=0, w=210, h=297)
        except Exception:
            pass
    pdf.ln(6)

    info_ofi = dados_oficina or {}
    cnpj_ofi = info_ofi.get("cnpj") or "CNPJ: Não informado"
    tel_ofi = info_ofi.get("telefone") or "WhatsApp: (85) 99999-9999"
    end_ofi = info_ofi.get("endereco") or "Fortaleza - CE"

    pdf.set_font(fonte, "B", 15)
    pdf.cell(0, 7, fmt_txt(str(nome_oficina).upper(), utf8_ok), ln=True, align="C")
    pdf.set_font(fonte, "", 9)
    pdf.set_text_color(90, 90, 90)
    pdf.cell(0, 5, fmt_txt(f"{cnpj_ofi}  |  {tel_ofi}  |  {end_ofi}", utf8_ok), ln=True, align="C")
    pdf.ln(2)
    
    num_fmt = f"#{int(os_id):04d}" if str(os_id).isdigit() else f"#{str(os_id)[:8].upper()}"
    pdf.set_font(fonte, "B", 11)
    pdf.set_text_color(20, 20, 20)
    pdf.cell(0, 6, fmt_txt(f"ORDEM DE SERVIÇO {num_fmt}", utf8_ok), ln=True, align="C")
    pdf.set_font(fonte, "", 9)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 5, fmt_txt(f"Emitida em: {data_os}   |   Status: {status}", utf8_ok), ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    pdf.set_draw_color(180, 180, 180)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_fill_color(240, 243, 248)
    pdf.set_font(fonte, "B", 10)
    pdf.cell(0, 7, fmt_txt("  DADOS DO CLIENTE E VEÍCULO", utf8_ok), ln=True, fill=True)
    pdf.ln(2)
    
    pdf.set_font(fonte, "B", 9.5)
    pdf.cell(38, 6, fmt_txt("  Cliente / Veículo:", utf8_ok), ln=False)
    pdf.set_font(fonte, "", 9.5)
    pdf.cell(0, 6, fmt_txt(nome_cliente, utf8_ok), ln=True)
    
    pdf.set_font(fonte, "B", 9.5)
    pdf.cell(38, 6, fmt_txt("  CPF:", utf8_ok), ln=False)
    pdf.set_font(fonte, "", 9.5)
    pdf.cell(65, 6, fmt_txt(cpf_cliente or "Não informado", utf8_ok), ln=False)
    pdf.set_font(fonte, "B", 9.5)
    pdf.cell(25, 6, fmt_txt("WhatsApp:", utf8_ok), ln=False)
    pdf.set_font(fonte, "", 9.5)
    pdf.cell(0, 6, fmt_txt(tel_cliente or "Não informado", utf8_ok), ln=True)
    pdf.ln(4)
    
    desc_raw = str(descricao)
    servico_txt = desc_raw
    peca_txt = "Nenhuma peça utilizada"
    valor_total_num = 0.0
    valor_txt = "A combinar"
    
    m_val = regex_mod.search(r"\|\s*(?:Mão de Obra|Valor Total|Total).*?:\s*R\$\s*([\d.,]+)", desc_raw, regex_mod.IGNORECASE)
    if m_val:
        val_str = m_val.group(1).replace(",", ".")
        try:
            valor_total_num = float(val_str)
            valor_txt = f"R$ {valor_total_num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except Exception:
            valor_txt = f"R$ {m_val.group(1)}"
        desc_sem_val = desc_raw[:m_val.start()].strip()
    else:
        desc_sem_val = desc_raw.strip()
        
    subtotal_pecas = 0.0
    if "+ Peça:" in desc_sem_val:
        partes = desc_sem_val.split("+ Peça:", 1)
        servico_txt = partes[0].strip()
        peca_txt = partes[1].strip()
        if pecas_estoque:
            m_peca = regex_mod.match(r"(.+?)\s*\(x(\d+)\)", peca_txt)
            if m_peca:
                nome_p_busca = m_peca.group(1).strip().lower()
                qtd_p_usada = int(m_peca.group(2))
                for item_est in pecas_estoque:
                    n_est = str(item_est.get("nome_peca") or item_est.get("nome_peça") or "").strip().lower()
                    if n_est == nome_p_busca:
                        subtotal_pecas = float(item_est.get("preco_venda") or 0.0) * qtd_p_usada
                        break
    else:
        servico_txt = desc_sem_val

    subtotal_mao_obra = max(0.0, valor_total_num - subtotal_pecas)

    pdf.set_font(fonte, "B", 10)
    pdf.cell(0, 7, fmt_txt("  DETALHAMENTO DOS SERVIÇOS E PEÇAS", utf8_ok), ln=True, fill=True)
    pdf.ln(2)
    
    pdf.set_fill_color(248, 249, 250)
    pdf.set_font(fonte, "B", 9)
    pdf.cell(140, 7, fmt_txt("  Descrição do Item", utf8_ok), border="B", fill=True)
    pdf.cell(0, 7, fmt_txt("Subtotal  ", utf8_ok), border="B", ln=True, align="R", fill=True)
    
    pdf.set_font(fonte, "", 9.5)
    mao_obra_fmt = f"R$ {subtotal_mao_obra:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if valor_total_num > 0 else "-"
    pdf.cell(140, 7, fmt_txt(f"  Serviço: {servico_txt.capitalize()}", utf8_ok), border="B")
    pdf.cell(0, 7, fmt_txt(f"{mao_obra_fmt}  ", utf8_ok), border="B", ln=True, align="R")
    
    pecas_fmt = f"R$ {subtotal_pecas:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if subtotal_pecas > 0 else "R$ 0,00"
    pdf.cell(140, 7, fmt_txt(f"  Peças: {peca_txt}", utf8_ok), border="B")
    pdf.cell(0, 7, fmt_txt(f"{pecas_fmt}  ", utf8_ok), border="B", ln=True, align="R")
    pdf.ln(3)
    
    pdf.set_fill_color(228, 235, 245)
    pdf.set_font(fonte, "B", 11)
    pdf.cell(0, 9, fmt_txt(f"VALOR TOTAL DA OS: {valor_txt}  ", utf8_ok), ln=True, align="R", fill=True)
    pdf.ln(6)
    
    pdf.set_fill_color(248, 249, 250)
    pdf.set_font(fonte, "B", 8.5)
    pdf.cell(0, 6, fmt_txt("  TERMO DE GARANTIA", utf8_ok), ln=True, fill=True)
    pdf.set_font(fonte, "", 8)
    pdf.set_text_color(70, 70, 70)
    termo = "Garantia legal de 90 (noventa) dias sobre os serviços executados e peças novas fornecidas pela oficina, contados a partir da data de entrega do veículo, conforme Art. 26 do Código de Defesa do Consumidor. A garantia não cobre mau uso, desgaste natural ou intervenção de terceiros."
    pdf.multi_cell(0, 4.5, fmt_txt(termo, utf8_ok))
    pdf.set_text_color(0, 0, 0)
    pdf.ln(14)
    
    y_ass = pdf.get_y()
    pdf.line(25, y_ass, 95, y_ass)
    pdf.line(115, y_ass, 185, y_ass)
    pdf.set_font(fonte, "", 8.5)
    pdf.cell(95, 5, fmt_txt(f"Responsável - {nome_oficina}", utf8_ok), ln=False, align="C")
    pdf.cell(95, 5, fmt_txt("Assinatura do Cliente", utf8_ok), ln=True, align="C")
    
    return bytes(pdf.output())

st.markdown("""
<style>
.stApp {
    background-image: linear-gradient(rgba(14, 17, 23, 0.86), rgba(14, 17, 23, 0.92)), url("https://unsplash.com");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}
</style>
""", unsafe_allow_html=True)
import database as db
import pandas as pd
import base64

def _comprimir_logo_bytes(file_bytes):
    try:
        from PIL import Image
        import io
        im = Image.open(io.BytesIO(file_bytes))
        if im.mode not in ("RGBA", "RGB"):
            im = im.convert("RGBA")
        im.thumbnail((300, 300), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return buf.getvalue()
    except Exception:
        return file_bytes

import re

st.set_page_config(page_title="Oficina Mecânica de Motos", page_icon="🏍️", layout="wide")
from revenda.ui_theme import aplicar_estilo_admin, aplicar_tema_pro, get_svg_moto
aplicar_tema_pro()

def formatar_cpf(cpf):
    nums = re.sub(r'\D', '', cpf)
    if len(nums) == 11:
        return f"{nums[:3]}.{nums[3:6]}.{nums[6:9]}-{nums[9:]}"
    return cpf

def formatar_telefone(tel):
    nums = re.sub(r'\D', '', tel)
    if len(nums) == 11:
        return f"({nums[:2]}) {nums[2:7]}-{nums[7:]}"
    elif len(nums) == 10:
        return f"({nums[:2]}) {nums[2:6]}-{nums[6:]}"
    return tel

def formatar_placa(placa):
    return placa.strip().upper()

# Inicializacao de sessoes
if "oficina_autenticada" not in st.session_state:
    st.session_state["oficina_autenticada"] = None
if "modo_admin" not in st.session_state:
    st.session_state["modo_admin"] = False

# TELA DE AUTENTICACAO GERAL
if not st.session_state["oficina_autenticada"] and not st.session_state["modo_admin"]:
    col_l, col_c, col_r = st.columns([0.8, 2.2, 0.8])
    with col_c:

    
        st.markdown(f"""
            <div class="login-header">
                {get_svg_moto(96)}<br>
                <div class="login-badge">PLATAFORMA DE GESTÃO AUTOMOTIVA</div>
                <h1 class="login-title">Pulse Motos Pro</h1>
                <p class="login-sub">Controle inteligente de ordens de serviço, peças e financeiro</p>
            </div>
            """, unsafe_allow_html=True)
        aba_entrar, aba_teste, aba_planos = st.tabs(["🔐 Entrar na Conta", "🎁 Testar Grátis por 10 Dias", "💎 Planos & Preços"])

        with aba_entrar:
            usuario_input = st.text_input("Usuário Administrativo", key="login_user_input")
            senha_input = st.text_input("Senha Comercial", type="password", key="login_pass_input")
        
            if st.button("Entrar no Painel", use_container_width=True):
                # ROTA SECRETA DE ADMIN MESTRE INTEGRADA
                if usuario_input == "admin" and senha_input == "master123":
                    st.session_state["modo_admin"] = True
                    st.success("👑 Painel de Administrador Geral Ativado!")
                    st.rerun()
                else:
                    oficina = db.autenticar_oficina(usuario_input, senha_input)
                    if oficina:
                        st.session_state["oficina_autenticada"] = oficina if isinstance(oficina, list) else oficina
                        st.success("🎉 Bem-vindo ao sistema!")
                        st.rerun()
                    else:
                        st.error("❌ Credenciais incorretas!")

        with aba_teste:
            st.info("🚀 Crie sua conta agora e teste todas as ferramentas gratuitamente por **10 dias** sem compromisso!")
            with st.form("form_auto_cadastro_trial", clear_on_submit=True):
                novo_nome_ofi = st.text_input("Nome da Sua Oficina", placeholder="Ex: Oficina Silva Motos")
                novo_wa_ofi = st.text_input("WhatsApp do Responsável (com DDD)", placeholder="Ex: 85999999999")
                novo_user_ofi = st.text_input("Escolha um Usuário de Acesso (sem espaços)", placeholder="Ex: silvamoto")
                nova_senha_ofi = st.text_input("Crie uma Senha", type="password")
                conf_senha_ofi = st.text_input("Confirme a Senha", type="password")
            
                if st.form_submit_button("🎁 Criar Conta e Começar Teste Grátis", use_container_width=True):
                    u_limpo = novo_user_ofi.strip().lower().replace(" ", "")
                    n_limpo = novo_nome_ofi.strip()
                    if not n_limpo or not u_limpo or not nova_senha_ofi:
                        st.warning("⚠️ Preencha todos os campos para criar sua conta.")
                    elif u_limpo == "admin":
                        st.error("❌ Este nome de usuário é reservado.")
                    elif nova_senha_ofi != conf_senha_ofi:
                        st.error("❌ As senhas digitadas não coincidem.")
                    else:
                        existentes = db.listar_todas_oficinas() or []
                        if any(str(o.get("usuario", "")).lower() == u_limpo for o in existentes):
                            st.error("❌ Esse usuário já está em uso. Escolha outro nome de usuário.")
                        else:
                            if db.cadastrar_oficina(n_limpo, u_limpo, nova_senha_ofi, novo_wa_ofi.strip()):
                                st.success(f"🎉 Conta **{n_limpo}** criada com sucesso! Acesse a aba **🔑 Entrar no Sistema** ao lado com o usuário `{u_limpo}` para começar seus 10 dias grátis.")
                            else:
                                st.error("❌ Erro ao criar conta. Tente novamente em instantes.")

        with aba_planos:
            p1, p2, p3 = st.columns(3)
            with p1:
                st.markdown("""
                <div style="background:#161e2e; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:18px; min-height:270px;">
                    <span style="color:#94a3b8; font-size:12px; font-weight:700;">PLANO ENTRADA</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 89,90<span style="font-size:13px; color:#94a3b8;">/mês</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Ideal para oficinas iniciantes e autônomos.</p>
                    <ul style="font-size:12.5px; color:#94a3b8; padding-left:16px;">
                        <li>Ordens de Serviço ilimitadas</li>
                        <li>Controle de Peças e Estoque</li>
                        <li>Fluxo de Caixa Mensal</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                st.link_button("Assinar Básico", "https://wa.me5585992824395?text=Quero%20assinar%20o%20Plano%20Basico%20do%20Pulse%20Motos%20Pro", use_container_width=True)

            with p2:
                st.markdown("""
                <div style="background:linear-gradient(180deg, #1f2937 0%, #111827 100%); border:2px solid #ef4444; border-radius:14px; padding:18px; min-height:270px;">
                    <span style="background:#ef4444; color:#fff; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700;">MAIS ESCOLHIDO</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 149,90<span style="font-size:13px; color:#94a3b8;">/mês</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Gestão completa com logomarca e relatórios.</p>
                    <ul style="font-size:12.5px; color:#e2e8f0; padding-left:16px;">
                        <li>Tudo do Plano Entrada</li>
                        <li>Logomarca nas Ordens de Serviço</li>
                        <li>Suporte Prioritário WhatsApp</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                st.link_button("🚀 Assinar Pro", "https://wa.me5585992824395?text=Quero%20assinar%20o%20Plano%20Pro%20do%20Pulse%20Motos%20Pro", use_container_width=True, type="primary")

            with p3:
                st.markdown("""
                <div style="background:#161e2e; border:1px solid rgba(255,255,255,0.1); border-radius:14px; padding:18px; min-height:270px;">
                    <span style="color:#94a3b8; font-size:12px; font-weight:700;">IMPLANTAÇÃO VIP</span>
                    <h3 style="margin:6px 0; color:#f8fafc;">R$ 199,00<span style="font-size:13px; color:#94a3b8;"> única</span></h3>
                    <p style="font-size:13px; color:#cbd5e1;">Configuramos toda a sua oficina no mesmo dia.</p>
                    <ul style="font-size:12.5px; color:#94a3b8; padding-left:16px;">
                        <li>Cadastro inicial de peças/clientes</li>
                        <li>Configuração de logo e dados</li>
                        <li>Treinamento rápido da equipe</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
                st.link_button("Contratar VIP", "https://wa.me5585992824395?text=Quero%20a%20Implantacao%20VIP%20do%20Pulse%20Motos%20Pro", use_container_width=True)

    st.stop()

# ----------------- TELA MESTRE DO ADMINISTRADOR -----------------
if st.session_state["modo_admin"]:
    aplicar_estilo_admin()
    st.markdown(f"""
    <div class="top-banner" style="display:flex; align-items:center; gap:18px; margin-bottom:20px;">
        <div>{get_svg_moto(84)}</div>
        <div>
            <span style="background:rgba(239,68,68,0.18); color:#f87171; border:1px solid rgba(239,68,68,0.4); padding:3px 12px; border-radius:999px; font-size:11px; font-weight:700; letter-spacing:0.5px;">PAINEL ADMINISTRADOR MESTRE</span>
            <h2 style="margin:6px 0 2px 0; color:#f8fafc; font-size:24px;">Pulse SaaS Motos</h2>
            <p style="margin:0; color:#94a3b8; font-size:13px;">Gerencie acessos, mensalidades Pix Asaas, logomarcas e prospecção de clientes.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.sidebar.button("🚪 Sair do Modo Admin"):
        st.session_state["modo_admin"] = False
        st.rerun()
        
    st.write("---")
    st.markdown("### ➕ Cadastrar Nova Oficina Cliente")
    with st.form("form_nova_oficina_admin", clear_on_submit=True):
        col_f1, col_f2, col_f3 = st.columns(3)
        novo_nome_ofi = col_f1.text_input("Nome da Oficina")
        novo_user_ofi = col_f2.text_input("Usuário de Acesso")
        nova_senha_ofi = col_f3.text_input("Senha Inicial", type="password")
        
        if st.form_submit_button("Cadastrar Oficina", width="stretch"):
            if novo_nome_ofi and novo_user_ofi and nova_senha_ofi:
                if db.cadastrar_nova_oficina(novo_nome_ofi.strip(), novo_user_ofi.strip().lower(), nova_senha_ofi.strip()):
                    st.success(f"✅ Oficina '{novo_nome_ofi}' cadastrada com senha criptografada!")
                    st.rerun()
                else:
                    st.error("❌ Erro ao cadastrar oficina no Supabase. Verifique se o usuário já existe.")
            else:
                st.warning("⚠️ Preencha todos os campos para criar a oficina.")
    st.write("---")

    st.markdown("### 🏢 Clientes / Oficinas de Motos Ativas no Banco")
    
    with st.expander("🖼️ Atualizar Logomarca de uma Oficina"):
        lista_ofi_logo = db.listar_todas_oficinas() or []
        if lista_ofi_logo:
            mapa_logo = {f"{o['nome_oficina']} ({o['usuario']})": o["id"] for o in lista_ofi_logo}
            ofi_logo_sel = st.selectbox("Selecione a Oficina", list(mapa_logo.keys()), key="sel_logo_app.py")
            arq_logo = st.file_uploader("Escolha a imagem da logomarca (PNG ou JPG)", type=["png", "jpg", "jpeg"], key="up_logo_app.py")
            if arq_logo is not None:
                st.image(arq_logo, width=180, caption="Pré-visualização")
                if st.button("💾 Salvar Logomarca da Oficina", key="btn_save_logo_app.py", use_container_width=True):
                    b64_str = base64.b64encode(_comprimir_logo_bytes(arq_logo.getvalue())).decode("utf-8")
                    if db.atualizar_logo_oficina(mapa_logo[ofi_logo_sel], b64_str):
                        st.success("✅ Logomarca atualizada com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao salvar logomarca no Supabase.")
        else:
            st.info("Nenhuma oficina cadastrada ainda.")

    oficinas_cadastradas = db.listar_todas_oficinas()
    with st.expander("💰 Alterar Valor da Mensalidade (Cobrança Pix Asaas)"):
        if oficinas_cadastradas:
            mapa_ofi_val = {f"{o['nome_oficina']} (Atual: R$ {float(o.get('valor_mensalidade') or 99.90):.2f})": o for o in oficinas_cadastradas}
            ofi_sel_v = st.selectbox("Selecione a Oficina", list(mapa_ofi_val.keys()), key="sel_val_app.py")
            o_val_obj = mapa_ofi_val[ofi_sel_v]
            with st.form("form_val_mensal_app.py"):
                novo_v = st.number_input("Novo Valor Mensal (R$)", min_value=5.0, value=float(o_val_obj.get("valor_mensalidade") or 99.90), step=5.0, format="%.2f")
                if st.form_submit_button("💾 Salvar Novo Valor"):
                    if db.atualizar_valor_mensalidade(o_val_obj["id"], novo_v):
                        st.success(f"✅ Mensalidade de '{o_val_obj['nome_oficina']}' atualizada para R$ {novo_v:.2f}!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao salvar valor no Supabase.")

    if oficinas_cadastradas:
        for ofi in oficinas_cadastradas:
            col_nome, col_user, col_status, col_acao = st.columns([2, 1.5, 1.3, 1.5])
            col_nome.write(f"🏢 **{ofi['nome_oficina']}**")
            col_user.write(f"👤 `{ofi['usuario']}`")
            wa_dono = "".join(filter(str.isdigit, str(ofi.get("whatsapp_dono", ""))))
            if wa_dono:
                wa_link_dono = f"https://wa.me{wa_dono}" if not wa_dono.startswith("55") else f"https://wa.me{wa_dono}"
                col_user.markdown(f"[📲 WhatsApp]({wa_link_dono})")
            val_ativo = ofi.get('ativo')
            if ofi.get("usuario") != "demo":
                if col_acao.button("🗑️ Excluir", key=f"del_{ofi['id']}"):
                    ok_del, erro_del = db.excluir_oficina(ofi['id'])
                    if ok_del:
                        st.rerun()
                    else:
                        st.error(f"Erro ao excluir: {erro_del}")
            if val_ativo is True:
                col_status.markdown("🟢 **Ativo**")
                if col_acao.button("🔴 Bloquear Acesso", key=f"bloq_{ofi['id']}"):
                    ok, erro = db.alterar_status_oficina(ofi['id'], False)
                    if ok:
                        st.rerun()
                    else:
                        st.error(f'Erro: {erro}')
            elif val_ativo is False:
                col_status.markdown("🔴 **Bloqueado**")
                if col_acao.button("🟢 Liberar Acesso", key=f"lib_{ofi['id']}"):
                    ok, erro = db.alterar_status_oficina(ofi['id'], True)
                    if ok:
                        st.rerun()
                    else:
                        st.error(f'Erro: {erro}')
            else:
                from datetime import datetime, timezone, timedelta
                fuso_br = timezone(timedelta(hours=-3))
                dias_rest = 10
                if ofi.get("created_at"):
                    try:
                        dt_c = datetime.fromisoformat(str(ofi["created_at"]).replace("Z", "+00:00"))
                        if dt_c.tzinfo is None:
                            dt_c = dt_c.replace(tzinfo=timezone.utc)
                        dias_rest = 10 - (datetime.now(fuso_br) - dt_c.astimezone(fuso_br)).days
                    except Exception:
                        pass
                if dias_rest > 0:
                    col_status.markdown(f"🎁 **Em Teste ({dias_rest}d)**")
                else:
                    col_status.markdown("⏰ **Teste Expirado**")
                if col_acao.button("🟢 Ativar Definitivo", key=f"lib_{ofi['id']}"):
                    ok, erro = db.alterar_status_oficina(ofi['id'], True)
                    if ok:
                        st.rerun()
                    else:
                        st.error(f'Erro: {erro}')
    else:
        st.info("Nenhuma oficina registrada no banco de dados ainda.")
    st.write("---")
    with st.expander("🎯 CRM de Prospecção (Leads do Google Maps / WhatsApp)", expanded=False):
        with st.form("form_novo_lead_app.py", clear_on_submit=True):
            c_l1, c_l2, c_l3 = st.columns([2, 1.5, 1.5])
            l_nome = c_l1.text_input("Nome da Oficina", placeholder="Ex: Oficina Central")
            l_local = c_l2.text_input("Bairro / Cidade", placeholder="Ex: Barra do Ceará")
            l_wa = c_l3.text_input("WhatsApp com DDD", placeholder="Ex: 85999999999")
            l_obs = st.text_input("Observação (Opcional)", placeholder="Ex: Peguei no Google Maps, usa caderno")
            if st.form_submit_button("➕ Adicionar Lead na Lista", use_container_width=True):
                if l_nome.strip():
                    if db.cadastrar_lead(l_nome.strip(), l_local.strip(), "".join(filter(str.isdigit, l_wa)), l_obs.strip()):
                        st.success(f"✅ Lead '{l_nome}' adicionado!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao salvar lead (verifique se a tabela leads_prospeccao foi criada no Supabase).")
                else:
                    st.warning("⚠️ Informe o nome da oficina.")

        leads_lista = db.listar_leads() or []
        if leads_lista:
            st.caption(f"Total de leads mapeados: **{len(leads_lista)}**")
            for ld in leads_lista:
                lc1, lc2, lc3, lc4 = st.columns([2, 1.5, 1.5, 1.2])
                lc1.markdown(f"**{ld.get('nome_oficina', '')}**  \n📍 {ld.get('bairro_cidade') or 'N/I'}")
                
                tel_ld = "".join(filter(str.isdigit, str(ld.get("whatsapp", ""))))
                if tel_ld:
                    tel_full = f"55{tel_ld}" if not tel_ld.startswith("55") else tel_ld
                    msg_1 = f"Olá, tudo bem? Aqui é o Henrique! Vi a {ld.get('nome_oficina')} no Google Maps. Vocês ainda controlam as ordens de serviço das motos no papel ou já usam algum sistema no celular?"
                    msg_2 = f"Muito obrigado pela atenção! Segue o resumo para encaminhar ao responsável pela {ld.get('nome_oficina', 'oficina')}:\n\n📌 *Pulse Motos — Gestão Simples para Oficinas*\nDesenvolvido aqui em Fortaleza para acabar com caderno e talão de papel, rodando direto no celular ou computador sem precisar instalar nada:\n\n✅ Cadastro rápido de clientes, motos e placas com histórico completo\n✅ Controle de estoque de peças com baixa automática\n✅ Ordem de Serviço numerada e recibo em PDF já com a logomarca da {ld.get('nome_oficina', 'sua oficina')}\n✅ Envio do resumo da OS direto no WhatsApp do cliente com 1 toque\n\n🎁 *Teste Grátis por 10 Dias (sem compromisso):* https://pulse-motos.streamlit.app\n\n📲 *Contato direto (WhatsApp):* (85) 9731-3872 — Henrique\n\nVou deixar também um vídeo rápido logo abaixo mostrando como funciona na prática!"
                    b = chr(47)
                    dominio_wa = "api." + "whatsapp.com"
                    lk1 = f"https:{b}{b}{dominio_wa}{b}send?phone={tel_full}&text={urllib.parse.quote(msg_1)}"
                    lk2 = f"https:{b}{b}{dominio_wa}{b}send?phone={tel_full}&text={urllib.parse.quote(msg_2)}"
                    lc2.markdown(f"[1️⃣ Quebra-Gelo]({lk1}) | [2️⃣ Link Teste]({lk2})")
                else:
                    lc2.write("Sem WhatsApp")

                opcoes_st = ["Novo Lead", "1️⃣ Abordado", "💬 Respondeu", "🎁 Em Teste 10d", "✅ Assinante", "❌ Sem Interesse"]
                st_atual = ld.get("status") if ld.get("status") in opcoes_st else "Novo Lead"
                novo_st_ld = lc3.selectbox("Status", opcoes_st, index=opcoes_st.index(st_atual), key=f"st_ld_{ld['id']}", label_visibility="collapsed")
                if novo_st_ld != st_atual:
                    db.atualizar_status_lead(ld["id"], novo_st_ld)
                    st.rerun()

                if lc4.button("🗑️", key=f"del_ld_{ld['id']}", help="Remover lead"):
                    db.excluir_lead(ld["id"])
                    st.rerun()
        else:
            st.info("Nenhum lead cadastrado ainda. Adicione acima as oficinas que encontrar no Google Maps!")

    st.stop()

# ----------------- FLUXO DO CLIENTE (OFICINA DE MOTOS) -----------------
oficina_crua = st.session_state["oficina_autenticada"]
oficina_dados = oficina_crua[0] if isinstance(oficina_crua, list) and len(oficina_crua) > 0 else oficina_crua
if isinstance(oficina_dados, dict):
    from datetime import datetime, timezone, timedelta
    fuso_br = timezone(timedelta(hours=-3))
    criado_em = oficina_dados.get("created_at")
    dias_restantes = None
    
    # Verifica se e uma conta em periodo de teste (ativo == None ou vazio no banco)
    if criado_em and oficina_dados.get("ativo") is None:
        try:
            dt_criacao = datetime.fromisoformat(str(criado_em).replace("Z", "+00:00"))
            if dt_criacao.tzinfo is None:
                dt_criacao = dt_criacao.replace(tzinfo=timezone.utc)
            agora = datetime.now(fuso_br)
            dias_passados = (agora - dt_criacao.astimezone(fuso_br)).days
            dias_restantes = 10 - dias_passados
            
            if dias_restantes <= 0:
                oficina_dados["ativo"] = False
            else:
                st.sidebar.info(f"🎁 **Período de Teste Grátis:**\nRestam **{dias_restantes} dia(s)** de avaliação.")
        except Exception:
            pass

if isinstance(oficina_dados, dict) and oficina_dados.get("ativo") is False:
    import asaas_service
    st.error("🚫 Assinatura Pendente ou Bloqueada! Renove via Pix abaixo para liberar seu acesso automaticamente em segundos.")
    
    pay_id_salvo = oficina_dados.get("asaas_payment_id") or st.session_state.get("pix_gerado", {}).get("payment_id")
    
    col_px1, col_px2 = st.columns(2)
    if col_px1.button("💳 Gerar Novo Pix de Renovação", use_container_width=True):
        with st.spinner("Gerando cobrança Pix no Asaas..."):
            dados_pix, err_pix = asaas_service.criar_cobranca_pix(
                oficina_dados.get("nome_oficina", "Cliente"),
                oficina_dados.get("cnpj", ""),
                valor_custom=oficina_dados.get("valor_mensalidade")
            )
            if dados_pix:
                st.session_state["pix_gerado"] = dados_pix
                db.salvar_payment_id_oficina(oficina_dados["id"], dados_pix["payment_id"])
                st.rerun()
            else:
                st.error(err_pix)

    if pay_id_salvo:
        if col_px2.button("✅ Já Paguei! Verificar e Liberar", use_container_width=True):
            pago, msg_status = asaas_service.verificar_pagamento_e_liberar(pay_id_salvo)
            if pago:
                db.alterar_status_oficina(oficina_dados["id"], True)
                db.salvar_payment_id_oficina(oficina_dados["id"], "")
                if isinstance(st.session_state["oficina_autenticada"], list):
                    st.session_state["oficina_autenticada"][0]["ativo"] = True
                else:
                    st.session_state["oficina_autenticada"]["ativo"] = True
                st.session_state.pop("pix_gerado", None)
                st.success("🎉 Pagamento confirmado! Liberando seu painel...")
                st.rerun()
            else:
                st.warning(f"⏳ Pagamento ainda não compensado. {msg_status}")

    pix_info = st.session_state.get("pix_gerado")
    if pix_info and pix_info.get("encodedImage"):
        st.info(f"💰 Valor da Mensalidade: **R$ {pix_info['valor']:.2f}** — Escaneie o QR Code ou copie o código abaixo:")
        st.image(f"data:image/png;base64,{pix_info['encodedImage']}", width=240)
        st.code(pix_info["payload"], language="text")

    st.write("---")
    if st.button("Voltar ao Login"):
        st.session_state["oficina_autenticada"] = None
        st.rerun()
    st.stop()

oficina_id = oficina_dados["id"]
nome_oficina_ativa = oficina_dados["nome_oficina"]
status_assinatura = db.obter_status_assinatura(oficina_id)

if status_assinatura == 'Bloqueado':
    st.markdown("<h1 style='text-align: center; color: #DC2626;'>🚨 Sistema Suspenso por Inadimplência</h1>", unsafe_allow_html=True)
    st.write("---")
    st.error(f"Prezado gestor da {nome_oficina_ativa}, identificamos que a assinatura mensal do seu Ecossistema ERP Pulse está atrasada.")
    
    st.markdown("### 💳 Regularize agora via PIX para liberação imediata:")
    col_pix1, col_pix2 = st.columns()
    col_pix1.image("https://r2.dev", width=200, caption="Escaneie para Pagar")
    col_pix2.markdown("""
    **Valor da Mensalidade:** R$ 149,00  
    **Chave PIX Copia e Cola:** `cobranca-pulse-saas-motos-master-key-payment-gateway`  
    """)
    if st.sidebar.button("🚪 Sair da Conta"):
        st.session_state["oficina_autenticada"] = None
        st.rerun()
    st.stop()

try:
    logo_data = db.obter_logomarca_oficina(oficina_id)
except:
    logo_data = None

if logo_data:
    st.sidebar.image(f"data:image/png;base64,{logo_data}", use_container_width=True)
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: linear-gradient(rgba(14, 17, 23, 0.85), rgba(14, 17, 23, 0.85)), url("data:image/png;base64,{logo_data}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
else:
    st.sidebar.markdown(f"### 🏢 {nome_oficina_ativa}")


if st.sidebar.button("🚪 Sair / Trocar de Conta"):
    st.session_state["oficina_autenticada"] = None
    st.rerun()

st.markdown(f"""
    <div class="top-banner" style="display:flex; align-items:center; gap:16px;">
        <div>{get_svg_moto(80)}</div>
        <div>
            <span style="background:rgba(239,68,68,0.18); color:#f87171; border:1px solid rgba(239,68,68,0.4); padding:2px 10px; border-radius:999px; font-size:11px; font-weight:700;">OFICINA DE MOTOS</span>
            <h2 style="margin:4px 0 0 0; color:#f8fafc; font-size:24px;">Gestão Integrada - {nome_oficina_ativa}</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)
menu = ["Painel Geral", "Clientes & Motos", "Estoque de Peças", "📋 Ordens de Serviço (OS)", "📜 Histórico de Clientes"]
escolha = st.sidebar.selectbox("Mapeamento do Sistema", menu)

if escolha == "Painel Geral":
    os_oficina = db.listar_ordens_servico(oficina_id)
    os_andamento = sum(1 for o in os_oficina if o.get("status") != "Concluído")
    faturamento_mes = 0.0
    for o in os_oficina:
        if o.get("status") == "Concluído":
            m_val = re.search(r"R\$\s*([\d.,]+)", str(o.get("descricao_problema", "")))
            if m_val:
                try:
                    faturamento_mes += float(m_val.group(1).replace(",", "."))
                except Exception:
                    pass
    col1, col2 = st.columns(2)
    col1.metric("OS em Andamento", os_andamento)
    faturamento_atual = db.obter_totais_financeiros()
    col2.metric("Faturamento Mensal", f"R$ {faturamento_mes:.2f}")


    st.write("---")
    with st.expander("📥 Exportar Backup de Segurança (Planilha CSV)"):
        st.caption("Baixe uma cópia completa dos seus clientes, estoque e ordens de serviço para abrir no Excel.")
        b_col1, b_col2, b_col3 = st.columns(3)
        
        c_bkp = db.listar_clientes(oficina_id) or []
        if c_bkp:
            csv_cli = pd.DataFrame(c_bkp).to_csv(index=False).encode("utf-8-sig")
            b_col1.download_button("📄 Backup Clientes", csv_cli, f"backup_clientes_{nome_oficina_ativa}.csv", "text/csv", use_container_width=True)
            
        p_bkp = db.listar_pecas_estoque(oficina_id) or []
        if p_bkp:
            csv_pec = pd.DataFrame(p_bkp).to_csv(index=False).encode("utf-8-sig")
            b_col2.download_button("📦 Backup Estoque", csv_pec, f"backup_estoque_{nome_oficina_ativa}.csv", "text/csv", use_container_width=True)
            
        o_bkp = db.listar_ordens_servico(oficina_id) or []
        if o_bkp:
            csv_os = pd.DataFrame(o_bkp).to_csv(index=False).encode("utf-8-sig")
            b_col3.download_button("🔧 Backup Ordens (OS)", csv_os, f"backup_os_{nome_oficina_ativa}.csv", "text/csv", use_container_width=True)

elif escolha == "Clientes & Motos":
    st.markdown("### 📝 Cadastro de Cliente Proprietário e Moto")
    with st.form("form_cliente", clear_on_submit=True):
        nome = st.text_input("Nome do Proprietário")
        cpf_visual = st.text_input("CPF")
        tel_visual = st.text_input("WhatsApp")
        marca_moto = st.text_input("Marca da Moto")
        modelo_moto = st.text_input("Modelo da Moto")
        placa_moto = st.text_input("Placa da Moto")
        if st.form_submit_button("Salvar Registro Completo"):
            if nome and cpf_visual and tel_visual and marca_moto and modelo_moto and placa_moto:
                cpf_formatado = formatar_cpf(cpf_visual)
                tel_formatado = formatar_telefone(tel_visual)
                placa_formatada = formatar_placa(placa_moto)
                nome_vinculado = f"{nome.strip().title()} ({marca_moto.strip().title()} {modelo_moto.strip().title()} | {placa_formatada})"
                db.cadastrar_cliente(nome_vinculado, tel_formatado, cpf_formatado, oficina_id)
                st.success("🎉 Proprietário e Moto cadastrados!")
                st.rerun()
                
    st.write("---")
    st.markdown("### 📋 Clientes & Motos Cadastrados")
    clientes_salvos = db.listar_clientes(oficina_id)
    if clientes_salvos:
        termo_busca_cli = st.text_input("🔍 Buscar cliente por nome, modelo ou placa", placeholder="Digite o nome ou a placa...", key="busca_cli_tab").strip().lower()
        if termo_busca_cli:
            clientes_salvos = [
                c for c in clientes_salvos
                if termo_busca_cli in str(c.get("nome", "")).lower()
                or termo_busca_cli in str(c.get("cpf", "")).lower()
                or termo_busca_cli in str(c.get("telefone", "")).lower()
            ]
    if clientes_salvos:
        df_clientes = pd.DataFrame(clientes_salvos)[["nome", "cpf", "telefone"]]
        df_clientes.columns = ["Cliente / Moto / Placa", "CPF", "WhatsApp"]
        st.dataframe(df_clientes, use_container_width=True, hide_index=True)
        with st.expander("✏️ Editar Dados ou Excluir Cliente"):
            mapa_ed_cli = {f"{c['nome']} (CPF: {c.get('cpf', '')})": c for c in clientes_salvos}
            cli_sel_ed = st.selectbox("Selecione o Cliente", list(mapa_ed_cli.keys()), key="sel_ed_cli")
            c_obj = mapa_ed_cli[cli_sel_ed]
            
            with st.form("form_editar_cliente"):
                novo_nome_c = st.text_input("Nome / Veículo / Placa", value=c_obj.get("nome", ""))
                c_ed1, c_ed2 = st.columns(2)
                novo_cpf_c = c_ed1.text_input("CPF", value=c_obj.get("cpf", ""))
                novo_tel_c = c_ed2.text_input("WhatsApp", value=c_obj.get("telefone", ""))
                
                col_b1, col_b2 = st.columns(2)
                salvar_c = col_b1.form_submit_button("💾 Salvar Alterações", use_container_width=True)
                excluir_c = col_b2.form_submit_button("🗑️ Excluir Cliente", use_container_width=True)
                
                if salvar_c:
                    if db.atualizar_cliente(c_obj["id"], novo_nome_c.strip(), novo_tel_c.strip(), novo_cpf_c.strip()):
                        st.success("✅ Cadastro atualizado com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao atualizar cliente.")
                if excluir_c:
                    if db.excluir_cliente(c_obj["id"]):
                        st.success("🗑️ Cliente excluído!")
                        st.rerun()
                    else:
                        st.error("❌ Não foi possível excluir (verifique se há Ordens de Serviço vinculadas).")
    else:
        st.info("Nenhum cliente cadastrado ainda.")

elif escolha == "Estoque de Peças":
    st.markdown("### 🗂️ Estoque de Peças")
    with st.form("form_estoque", clear_on_submit=True):
        n_p = st.text_input("Nome da Peça")
        qtd = st.number_input("Quantidade", min_value=0, value=5)
        c_u = st.number_input("Preço de Custo (R$)", min_value=0.0)
        v_u = st.number_input("Preço de Venda (R$)", min_value=0.0)
        if st.form_submit_button("Cadastrar") and n_p:
            if db.cadastrar_peca_estoque(oficina_id, n_p, qtd, c_u, v_u):
                st.success(f"📦 {n_p} adicionada!")
                st.rerun()
                
    st.write("---")
    st.markdown("### 📦 Peças em Estoque")
    pecas_salvas = db.listar_pecas_estoque(oficina_id)
    if pecas_salvas:
        # Exibe a tabela limpa sem IDs tecnicos
        df_est = pd.DataFrame(pecas_salvas)
        col_nome = "nome_peca" if "nome_peca" in df_est.columns else "nome_peça"
        col_qtd = "quantidade_atual" if "quantidade_atual" in df_est.columns else "quantidade"
        df_vis = df_est[[col_nome, col_qtd, "preco_custo", "preco_venda"]].copy()
        df_vis.columns = ["Peça", "Qtd Atual", "Custo (R$)", "Venda (R$)"]
        st.dataframe(df_vis, use_container_width=True, hide_index=True)

        with st.expander("✏️ Atualizar Preços do Fornecedor / Repor Estoque"):
            mapa_pecas = {
                f"{p.get(col_nome)} (Atual: {p.get(col_qtd)} un | Venda: R$ {float(p.get('preco_venda', 0)):.2f})": p
                for p in pecas_salvas
            }
            peca_sel_label = st.selectbox("Selecione a Peça para Editar", list(mapa_pecas.keys()))
            p_obj = mapa_pecas[peca_sel_label]
            
            with st.form("form_editar_peca"):
                c_ed1, c_ed2, c_ed3 = st.columns(3)
                ed_qtd = c_ed1.number_input("Nova Qtd em Estoque", min_value=0, value=int(p_obj.get(col_qtd) or 0), step=1)
                ed_custo = c_ed2.number_input("Novo Preço de Custo (R$)", min_value=0.0, value=float(p_obj.get("preco_custo") or 0.0), format="%.2f")
                ed_venda = c_ed3.number_input("Novo Preço de Venda (R$)", min_value=0.0, value=float(p_obj.get("preco_venda") or 0.0), format="%.2f")
                
                if st.form_submit_button("💾 Salvar Novos Valores"):
                    if db.atualizar_peca_estoque(p_obj["id"], ed_qtd, ed_custo, ed_venda):
                        st.success(f"✅ Valores de '{p_obj.get(col_nome)}' atualizados com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao atualizar a peça no banco de dados.")
    else:
        st.info("Nenhuma peça cadastrada no estoque ainda.")

elif escolha == "📋 Ordens de Serviço (OS)":
    st.markdown("### 📋 Ordens de Serviço")
    lista_c = db.listar_clientes(oficina_id)
    if not lista_c:
        st.warning("⚠️ Cadastre um cliente primeiro.")
    else:
        termo_busca_os = st.text_input("🔍 Filtrar cliente/veículo por nome ou placa para abrir OS", placeholder="Ex: Carlos ou ABC1234", key="busca_cli_os").strip().lower()
        lista_c_filtrada = [c for c in lista_c if termo_busca_os in str(c.get("nome", "")).lower()] if termo_busca_os else lista_c
        if not lista_c_filtrada:
            st.warning("Nenhum cliente ou placa encontrado com esse termo.")
            lista_c_filtrada = lista_c
        with st.form("form_os", clear_on_submit=True):
            dict_clientes = {c['nome']: c['id'] for c in lista_c_filtrada}
            cliente_selecionado = st.selectbox("Selecione o Cliente / Moto", list(dict_clientes.keys()))
            descricao_problema = st.text_area("Descrição")
            
            pecas_disp = db.listar_pecas_estoque(oficina_id)
            opcoes_pecas = {"Nenhuma peça utilizada": None}
            for p_item in pecas_disp:
                nome_p = p_item.get("nome_peca") or p_item.get("nome_peça") or "Peça"
                qtd_p = p_item.get("quantidade") if "quantidade" in p_item else p_item.get("quantidade_atual", 0)
                preco_v = float(p_item.get("preco_venda") or 0.0)
                if int(qtd_p) > 0:
                    opcoes_pecas[f"{nome_p} (Estoque: {qtd_p} | R$ {preco_v:.2f})"] = (nome_p, preco_v, int(qtd_p))
            
            col_p1, col_p2 = st.columns((3, 1))
            peca_esc = col_p1.selectbox("Adicionar Peça do Estoque (Opcional)", list(opcoes_pecas.keys()))
            qtd_esc = col_p2.number_input("Qtd", min_value=1, value=1, step=1)
            
            valor_mao_de_obra = st.number_input("Valor Mão de Obra (R$)", min_value=0.0, value=100.0)
            if st.form_submit_button("Gerar Nova OS"):
                if descricao_problema:
                    desc_final = descricao_problema.strip()
                    valor_total = float(valor_mao_de_obra)
                    if opcoes_pecas[peca_esc] is not None:
                        nome_p, preco_v, qtd_max = opcoes_pecas[peca_esc]
                        qtd_usar = min(int(qtd_esc), qtd_max)
                        desc_final += f" + Peça: {nome_p} (x{qtd_usar})"
                        valor_total += (preco_v * qtd_usar)
                    if db.criar_ordem_servico(dict_clientes[cliente_selecionado], desc_final, valor_total, oficina_id):
                        st.success(f"✅ OS Registrada! Valor Total: R$ {valor_total:.2f}")
                        st.rerun()
                        
    st.write("---")
    st.markdown("### 🔧 Ordens de Serviço Registradas")
    lista_os = db.listar_ordens_servico(oficina_id)
    if lista_os:
        lista_os_ord = sorted(lista_os, key=lambda x: str(x.get('created_at') or ''))
        for idx, item in enumerate(lista_os_ord, start=1):
            item['num_seq'] = idx
        lista_os_exibir = list(reversed(lista_os_ord))
        for os_item in lista_os_exibir:
            num_os_fmt = f"{os_item['num_seq']:04d}"
            c1, c2, c3 = st.columns([3, 1, 1])
            mapa_nomes = {str(c.get("id")).strip(): c.get("nome", "Cliente") for c in db.listar_clientes(oficina_id)}
            id_vinc = os_item.get("moto_id") if os_item.get("moto_id") is not None else os_item.get("cliente_id")
            mapa_clientes = {str(c.get("id")).strip(): c for c in db.listar_clientes(oficina_id)}
            estoque_atual = db.listar_pecas_estoque(oficina_id)
            cli_obj = mapa_clientes.get(str(id_vinc).strip(), {})
            nome_cli = cli_obj.get("nome", "Cliente")
            data_os_fmt = formatar_data_br(os_item.get("created_at"))
            c1.write(f"**OS #{num_os_fmt} | {nome_cli}** — {os_item.get('descricao_problema', '')}\n📅 *Emitida em: {data_os_fmt}*")
            c2.write(f"Status: **{os_item.get('status', 'Pendente')}**")
            if os_item.get("status") != "Concluído":
                if c3.button("✅ Concluir", key=f"conc_{os_item['id']}"):
                    db.atualizar_status_os(os_item["id"], "Concluído", oficina_id)
                    st.rerun()
            pdf_bytes = gerar_pdf_os(
                nome_oficina_ativa,
                nome_cli,
                os_item.get("descricao_problema", ""),
                os_item.get("status", "Pendente"),
                os_item.get("num_seq", os_item.get("id", "")),
                data_os=data_os_fmt,
                logo_b64=logo_data,
                tel_cliente=cli_obj.get("telefone", ""),
                cpf_cliente=cli_obj.get("cpf", ""),
                pecas_estoque=estoque_atual,
                dados_oficina=oficina_dados if "oficina_dados" in locals() else {}
            )
            c3.download_button(
                label="📄 Baixar PDF",
                data=pdf_bytes,
                file_name=f"OS_{num_os_fmt}.pdf",
                mime="application/pdf",
                key=f"pdf_{os_item['id']}"
            )
    else:
        st.info("Nenhuma Ordem de Serviço registrada ainda.")

elif escolha == "📜 Histórico de Clientes":
    st.markdown("### 📜 Histórico de Serviços por Cliente / Moto")
    clientes_hist = db.listar_clientes(oficina_id)
    todas_os = db.listar_ordens_servico(oficina_id)

    if not clientes_hist:
        st.info("Nenhum cliente cadastrado ainda.")
    else:
        termo_busca_hist = st.text_input("🔍 Buscar no histórico por nome ou placa", placeholder="Digite o nome ou placa...", key="busca_cli_hist").strip().lower()
        clientes_hist_filt = [c for c in clientes_hist if termo_busca_hist in str(c.get("nome", "")).lower()] if termo_busca_hist else clientes_hist
        if not clientes_hist_filt:
            st.warning("Nenhum registro encontrado para essa busca.")
            clientes_hist_filt = clientes_hist
        mapa_cli = {c["nome"]: c for c in clientes_hist_filt}
        selecionado = st.selectbox("Selecione o Cliente / Moto para consultar", list(mapa_cli.keys()))
        dados_cli = mapa_cli[selecionado]

        col_d1, col_d2 = st.columns(2)
        col_d1.write(f"**📱 WhatsApp:** {dados_cli.get('telefone', 'Não informado')}")
        col_d2.write(f"**🪪 CPF:** {dados_cli.get('cpf', 'Não informado')}")
        st.write("---")

        os_do_cliente = [
            o for o in todas_os
            if (o.get("moto_id") == dados_cli["id"] or o.get("cliente_id") == dados_cli["id"])
        ]

        if os_do_cliente:
            st.markdown(f"**Total de atendimentos registrados:** {len(os_do_cliente)}")
            df_hist = pd.DataFrame([
                {
                    "Serviço / Descrição": o.get("descricao_problema", ""),
                    "Status": o.get("status", "Pendente")
                }
                for o in os_do_cliente
            ])
            st.dataframe(df_hist, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhuma Ordem de Serviço registrada para este cliente até o momento.")
