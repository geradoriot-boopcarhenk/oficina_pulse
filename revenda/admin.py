import base64
import io

def _arquivo_para_data_uri(arq):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(arq.getvalue()))
        if im.mode not in ("RGBA", "RGB"):
            im = im.convert("RGBA")
        im.thumbnail((300, 300), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        return f"data:image/png;base64,{b64}"
    except Exception:
        b64 = base64.b64encode(arq.getvalue()).decode("utf-8")
        return f"data:image/png;base64,{b64}"

from revenda.ui_theme import aplicar_estilo_admin, get_svg_auto_moto
import urllib.parse
import streamlit as st
from revenda.database import gerar_hash_senha, get_supabase

def render_admin_panel():
    sb = get_supabase()

    col_top, col_exit = st.columns([5, 1])
    aplicar_estilo_admin()
    st.markdown(f"""
    <div class="top-banner" style="display:flex; align-items:center; gap:18px; margin-bottom:20px;">
        <div>{get_svg_auto_moto(84)}</div>
        <div>
            <span style="background:rgba(239,68,68,0.18); color:#f87171; border:1px solid rgba(239,68,68,0.4); padding:3px 12px; border-radius:999px; font-size:11px; font-weight:700; letter-spacing:0.5px;">PAINEL ADMINISTRADOR MESTRE</span>
            <h2 style="margin:6px 0 2px 0; color:#f8fafc; font-size:24px;">Pulse SaaS Veículos</h2>
            <p style="margin:0; color:#94a3b8; font-size:13px;">Gerencie acessos, mensalidades Pix Asaas, logomarcas e prospecção de clientes.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    if col_exit.button("🚪 Sair", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    st.divider()

    st.subheader("➕ Cadastrar Nova Loja / Revenda Cliente")
    with st.form("form_nova_loja", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        nome_loja = c1.text_input("Nome da Loja / Revenda")
        usuario_acesso = c2.text_input("Usuário de Acesso").strip().lower()
        senha_inicial = c3.text_input("Senha Inicial", type="password")

        c4, c5, c6 = st.columns(3)
        cnpj = c4.text_input("CNPJ (Opcional)")
        telefone = c5.text_input("WhatsApp da Loja")
        mensalidade = c6.number_input("Mensalidade (R$)", value=99.90, step=10.0)

        if st.form_submit_button("Cadastrar Loja Cliente", use_container_width=True, type="primary"):
            if nome_loja and usuario_acesso and senha_inicial:
                try:
                    sb.table("revenda_lojas").insert({
                        "nome_loja": nome_loja.strip(),
                        "usuario_acesso": usuario_acesso,
                        "senha_hash": gerar_hash_senha(senha_inicial),
                        "cnpj": cnpj.strip(),
                        "telefone": telefone.strip(),
                        "valor_mensalidade": float(mensalidade),
                        "status_acesso": "Ativo"
                    }).execute()
                    st.success(f"Loja '{nome_loja}' cadastrada com sucesso!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao cadastrar: {e}")
            else:
                st.warning("Preencha Nome da Loja, Usuário e Senha Inicial.")

    st.divider()

    st.subheader("🏢 Lojas / Revendas Ativas no Banco")
    lojas_res = sb.table("revenda_lojas").select("*").order("nome_loja").execute()
    lojas = lojas_res.data

    if lojas:
        with st.expander("🖼️ Atualizar Logomarca e Dados de uma Loja"):
            opcoes_lojas = {f"{l['nome_loja']} ({l['usuario_acesso']})": l for l in lojas}
            loja_sel_key = st.selectbox("Selecione a Loja", list(opcoes_lojas.keys()), key="sel_logo")
            loja_sel = opcoes_lojas[loja_sel_key]

            arq_logo_revenda = st.file_uploader("Enviar Logomarca do Computador/Celular (PNG ou JPG)", type=["png", "jpg", "jpeg"], key="up_logo_rev")
            nova_logo = st.text_input("URL da Logomarca (PNG/JPG)", value=loja_sel.get("logo_url") or "")
            novo_end = st.text_input("Endereço Completo (sai no PDF)", value=loja_sel.get("endereco") or "")
            novo_cnpj = st.text_input("CNPJ", value=loja_sel.get("cnpj") or "")

            if st.button("Salvar Personalização da Loja"):
                sb.table("revenda_lojas").update({
                    "logo_url": (_arquivo_para_data_uri(arq_logo_revenda) if arq_logo_revenda is not None else nova_logo.strip()),
                    "endereco": novo_end.strip(),
                    "cnpj": novo_cnpj.strip()
                }).eq("id", loja_sel["id"]).execute()
                st.success("Dados e logomarca atualizados!")
                st.rerun()

        with st.expander("💰 Alterar Valor da Mensalidade e ID Asaas"):
            opcoes_fin = {f"{l['nome_loja']} - Atual: R$ {l['valor_mensalidade']:.2f}": l for l in lojas}
            fin_key = st.selectbox("Selecione a Loja para ajuste", list(opcoes_fin.keys()), key="sel_asaas")
            loja_fin = opcoes_fin[fin_key]
            c_val, c_id = st.columns(2)
            novo_valor = c_val.number_input("Novo Valor Mensal (R$)", value=float(loja_fin["valor_mensalidade"]), step=10.0)
            asaas_id = c_id.text_input("ID Cliente Asaas (cus_...)", value=loja_fin.get("asaas_customer_id") or "")
            if st.button("Atualizar Configuração Financeira"):
                sb.table("revenda_lojas").update({
                    "valor_mensalidade": float(novo_valor),
                    "asaas_customer_id": asaas_id.strip()
                }).eq("id", loja_fin["id"]).execute()
                st.success("Configuração atualizada!")
                st.rerun()

        st.write("")
        for l in lojas:
            col_n, col_u, col_s, col_b = st.columns([3, 2, 2, 2])
            col_n.markdown(f"🏢 **{l['nome_loja']}**")
            col_u.markdown(f"👤 `{l['usuario_acesso']}`")
            ativo = l["status_acesso"] == "Ativo"
            col_s.markdown("🟢 **Ativo**" if ativo else "🔴 **Bloqueado**")
            if l.get("usuario_acesso") != "demo":
                if col_b.button("🗑️ Excluir", key=f"del_loja_{l['id']}"):
                    try:
                        sb.table("revenda_lojas").delete().eq("id", l["id"]).execute()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro ao excluir: {e}")

            if ativo:
                if col_b.button("🔴 Bloquear Acesso", key=f"blk_{l['id']}", use_container_width=True):
                    sb.table("revenda_lojas").update({"status_acesso": "Bloqueado"}).eq("id", l["id"]).execute()
                    st.rerun()
            else:
                if col_b.button("🟢 Liberar Acesso", key=f"lib_{l['id']}", use_container_width=True):
                    sb.table("revenda_lojas").update({"status_acesso": "Ativo"}).eq("id", l["id"]).execute()
                    st.rerun()
    else:
        st.info("Nenhuma loja cadastrada ainda.")

    st.divider()

    with st.expander("🎯 CRM de Prospecção (Leads do Google Maps / WhatsApp)", expanded=True):
        with st.form("form_crm", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            lead_nome = c1.text_input("Nome da Loja / Revenda", placeholder="Ex: Auto Center Ceará")
            lead_local = c2.text_input("Bairro / Cidade", placeholder="Ex: Barra do Ceará")
            lead_whats = c3.text_input("WhatsApp com DDD", placeholder="Ex: 85999999999")
            lead_obs = st.text_input("Observação (Opcional)", placeholder="Ex: Peguei no Google Maps")

            if st.form_submit_button("➕ Adicionar Lead na Lista", use_container_width=True):
                if lead_nome and lead_whats:
                    sb.table("revenda_crm_leads").insert({
                        "nome_loja": lead_nome.strip(),
                        "cidade_bairro": lead_local.strip(),
                        "whatsapp": "".join(filter(str.isdigit, lead_whats)),
                        "observacao": lead_obs.strip(),
                        "status_funil": "Novo"
                    }).execute()
                    st.success("Lead adicionado!")
                    st.rerun()
                else:
                    st.warning("Informe o nome e o WhatsApp.")

        leads_res = sb.table("revenda_crm_leads").select("*").order("created_at", desc=True).execute()
        leads = leads_res.data
        st.caption(f"Total de leads mapeados: {len(leads)}")

        opcoes_funil = ["Novo Lead", "1️⃣ Abordado", "💬 Respondeu", "🎁 Em Teste 10d", "✅ Assinante", "❌ Sem Interesse"]
        mapa_legado = {"Novo": "Novo Lead", "Em Contato": "1️⃣ Abordado", "Teste Grátis": "🎁 Em Teste 10d", "Fechado": "✅ Assinante", "Perdido": "❌ Sem Interesse"}

        for ld in leads:
            c1, c2, c3, c4 = st.columns([2, 1.5, 1.5, 1.2])
            c1.markdown(f"**{ld['nome_loja']}**  \\n📍 {ld.get('cidade_bairro') or 'N/I'}")
            tel_clean = "".join(filter(str.isdigit, str(ld.get("whatsapp", ""))))
            if tel_clean:
                tel_55 = f"55{tel_clean}" if not tel_clean.startswith("55") else tel_clean
                b = chr(47)
                dom = "api." + "whatsapp.com"
                msg_1 = urllib.parse.quote(f"Olá! Sou criador de um sistema de gestão para lojas e oficinas de motos aqui de Fortaleza/região e liberei um teste gratuito para a {ld['nome_loja']}. Pode encaminhar para o responsável, por favor?")
                msg_2 = urllib.parse.quote(f"Muito obrigado pela atenção! Segue o resumo para encaminhar ao responsável pela {ld['nome_loja']}:\n\n📌 *Sistema Pulse — Gestão para Revenda de Veículos*\nDesenvolvido aqui em Fortaleza para substituir planilhas e controles manuais de lojas de motos e carros:\n\n✅ Controle de compra, despesas de preparação por veículo e lucro líquido real de cada venda\n✅ Acesso separado para o Proprietário (vê o lucro) e Vendedores (veem só estoque e preço)\n✅ Termo de Garantia de 3 Meses e recibos em PDF já com a logomarca da {ld['nome_loja']}\n\n🎁 *Teste Grátis por 10 Dias (sem compromisso):* https://pulse-revenda.streamlit.app\n\n📲 *Contato direto (WhatsApp):* (85) 9731-3872 — Henrique\n\nVou deixar também um vídeo rápido logo abaixo mostrando como funciona na prática!")
                lk1 = f"https:{b}{b}{dom}{b}send?phone={tel_55}&text={msg_1}"
                lk2 = f"https:{b}{b}{dom}{b}send?phone={tel_55}&text={msg_2}"
                c2.markdown(f"[1️⃣ Quebra-Gelo]({lk1}) | [2️⃣ Link Teste]({lk2})")
            else:
                c2.write("Sem WhatsApp")

            st_bruto = ld.get("status_funil") or "Novo Lead"
            st_atual = mapa_legado.get(st_bruto, st_bruto)
            if st_atual not in opcoes_funil:
                st_atual = "Novo Lead"

            novo_status = c3.selectbox(
                "Status",
                opcoes_funil,
                index=opcoes_funil.index(st_atual),
                key=f"st_{ld['id']}",
                label_visibility="collapsed"
            )
            if novo_status != st_atual:
                mapa_inv = {v: k for k, v in mapa_legado.items()}
                val_db = mapa_inv.get(novo_status, "Em Contato")
                try:
                    sb.table("revenda_crm_leads").update({"status_funil": val_db}).eq("id", ld["id"]).execute()
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro ao atualizar status: {e}")

            if c4.button("🗑️", key=f"del_ld_{ld['id']}", help="Remover lead"):
                sb.table("revenda_crm_leads").delete().eq("id", ld["id"]).execute()
                st.rerun()
