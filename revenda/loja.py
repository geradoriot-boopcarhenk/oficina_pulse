import base64
import io

def _comprimir_logo_loja(arq):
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

from datetime import date
import pandas as pd
import streamlit as st
from revenda.database import (
    buscar_despesas_gerais,
    buscar_resumo_veiculos,
    gerar_hash_senha,
    get_supabase,
    verificar_pagamento_asaas,
    gerar_pix_asaas_revenda,
)
from revenda.pdf_generator import gerar_pdf_garantia_loja
from revenda.ui_theme import get_svg_auto_moto

def render_loja_panel(loja: dict, perfil: str = "dono"):
    sb = get_supabase()
    loja_id = loja["id"]
    eh_dono = perfil == "dono"

    if loja.get("status_acesso") == "Bloqueado":
        st.error(f"🚫 O acesso da loja **{loja['nome_loja']}** está bloqueado por pendência financeira.")
        st.info(f"Valor da mensalidade: **R$ {loja.get('valor_mensalidade', 99.90):.2f}** — Pague via Pix abaixo para liberação imediata.")

        if "pix_revenda_atual" not in st.session_state:
            with st.spinner("Gerando QR Code Pix no Asaas..."):
                st.session_state["pix_revenda_atual"] = gerar_pix_asaas_revenda(loja)

        pix_dados = st.session_state.get("pix_revenda_atual")
        if pix_dados and pix_dados.get("encodedImage"):
            c_qr, c_copia = st.columns([1, 1.5])
            c_qr.image(base64.b64decode(pix_dados["encodedImage"]), caption="Escaneie o QR Code Pix", width=230)
            c_copia.markdown("**Pix Copia e Cola:**")
            c_copia.code(pix_dados.get("payload", ""), language="text")
            c_copia.caption("Após efetuar o pagamento no app do seu banco, clique no botão abaixo para liberar na hora.")
        else:
            st.warning("⚠️ Não foi possível gerar o QR Code Pix automaticamente agora. Verifique a chave ASAAS_API_KEY nos Secrets.")

        col_chk, col_out = st.columns(2)
        if col_chk.button("✅ Já paguei o Pix — Verificar e Liberar Agora", type="primary", use_container_width=True):
            if verificar_pagamento_asaas(loja):
                loja["status_acesso"] = "Ativo"
                st.session_state.pop("pix_revenda_atual", None)
                st.success("✅ Pagamento confirmado! Liberando acesso...")
                st.rerun()
            else:
                st.warning("Pagamento ainda não compensado no Asaas. Aguarde alguns segundos e clique novamente.")
        if col_out.button("Sair", use_container_width=True):
            st.session_state.clear()
            st.rerun()
        st.stop()

    col_top, col_exit = st.columns([5, 1])
    badge_perfil = "VISÃO PROPRIETÁRIO" if eh_dono else "VISÃO VENDEDOR"
    col_top.markdown(f"""
    <div class="top-banner" style="display:flex; align-items:center; gap:16px;">
        <div>{get_svg_auto_moto(84)}</div>
        <div>
            <span style="background:rgba(239,68,68,0.18); color:#f87171; border:1px solid rgba(239,68,68,0.4); padding:2px 10px; border-radius:999px; font-size:11px; font-weight:700;">{badge_perfil}</span>
            <h2 style="margin:4px 0 0 0; color:#f8fafc; font-size:24px;">{loja['nome_loja']}</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if eh_dono:
        with st.expander("🖼️ Personalizar Logomarca da Loja (Sai nos Recibos e Contratos PDF)"):
            arq_logo_loja = st.file_uploader("Escolha a imagem da sua logomarca (PNG ou JPG)", type=["png", "jpg", "jpeg"], key="up_logo_dono_loja")
            if arq_logo_loja is not None:
                if st.button("💾 Salvar Minha Logomarca", key="btn_save_logo_dono", use_container_width=True):
                    data_uri = _comprimir_logo_loja(arq_logo_loja)
                    sb.table("revenda_lojas").update({"logo_url": data_uri}).eq("id", loja["id"]).execute()
                    st.session_state["auth"]["dados"]["logo_url"] = data_uri
                    st.success("✅ Logomarca da loja atualizada com sucesso!")
                    st.rerun()
    if col_exit.button("🚪 Sair", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    df = buscar_resumo_veiculos(loja_id)

    if eh_dono:
        df_fixas = buscar_despesas_gerais(loja_id)
        capital_estoque = df[df["status"] == "Em Estoque"]["custo_total"].sum() if not df.empty else 0.0
        faturamento = df[df["status"] == "Vendido"]["valor_venda"].sum() if not df.empty else 0.0
        desp_veiculos = df["total_despesas"].sum() if not df.empty else 0.0
        desp_loja = df_fixas["valor"].sum() if not df_fixas.empty else 0.0
        lucro_bruto_veiculos = df[df["status"] == "Vendido"]["lucro_liquido"].sum() if not df.empty else 0.0
        lucro_real_operacao = lucro_bruto_veiculos - desp_loja

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Capital em Estoque", f"R$ {capital_estoque:,.2f}")
        c2.metric("Despesas Veículos", f"R$ {desp_veiculos:,.2f}")
        c3.metric("Despesas Fixas Loja", f"R$ {desp_loja:,.2f}")
        c4.metric("Faturamento Vendas", f"R$ {faturamento:,.2f}")
        c5.metric("Lucro Líquido Real", f"R$ {lucro_real_operacao:,.2f}")

    st.divider()

    if eh_dono:
        abas = st.tabs(["📊 Estoque & Lucro", "➕ Comprar Veículo", "🛠️ Despesas", "💰 Registrar Venda", "📄 PDF Garantia 3 Meses", "👥 Acesso Vendedor"])
        aba_estoque, aba_compra, aba_despesa, aba_venda, aba_pdf, aba_vendedor = abas
    else:
        abas = st.tabs(["📊 Veículos Disponíveis", "💰 Registrar Venda", "📄 PDF Garantia 3 Meses"])
        aba_estoque, aba_venda, aba_pdf = abas
        aba_compra = aba_despesa = aba_vendedor = None

    with aba_estoque:
        if df.empty:
            st.info("Nenhum veículo cadastrado ainda.")
        else:
            col_f, col_csv = st.columns([3, 1])
            filtro = col_f.radio("Filtrar:", ["Todos", "Em Estoque", "Vendido"], horizontal=True)
            df_view = df if filtro == "Todos" else df[df["status"] == filtro]

            if eh_dono:
                csv_data = df_view.to_csv(index=False).encode("utf-8")
                col_csv.download_button("📥 Exportar CSV", data=csv_data, file_name=f"backup_veiculos_{date.today()}.csv", mime="text/csv", use_container_width=True)
                colunas_exibir = ["tipo", "marca_modelo", "placa", "ano", "status", "valor_compra", "total_despesas", "custo_total", "valor_venda", "lucro_liquido"]
            else:
                colunas_exibir = ["tipo", "marca_modelo", "placa", "ano", "km_atual", "status", "valor_venda"]

            st.dataframe(df_view[colunas_exibir], use_container_width=True, hide_index=True)

    if eh_dono and aba_compra:
        with aba_compra:
            with st.form("form_compra", clear_on_submit=True):
                c1, c2 = st.columns(2)
                tipo = c1.selectbox("Tipo", ["Carro", "Moto"])
                marca_modelo = c2.text_input("Marca / Modelo (ex: Honda CG 160 Fan)")
                c3, c4, c5 = st.columns(3)
                placa = c3.text_input("Placa").upper().strip()
                ano = c4.number_input("Ano", min_value=1970, max_value=2027, value=2023)
                km_atual = c5.number_input("KM Atual", min_value=0, step=100)
                c6, c7, c8 = st.columns(3)
                renavam = c6.text_input("Renavam (Opcional)").strip()
                chassi = c7.text_input("Chassi (Opcional)").upper().strip()
                valor_compra = c8.number_input("Valor de Compra (R$)", min_value=0.0, step=500.0)
                data_compra = st.date_input("Data da Compra", value=date.today())

                if st.form_submit_button("Salvar Compra no Estoque", type="primary"):
                    if marca_modelo and placa:
                        sb.table("revenda_veiculos").insert({
                            "loja_id": loja_id, "tipo": tipo, "marca_modelo": marca_modelo.strip(),
                            "placa": placa, "ano": int(ano), "km_atual": int(km_atual),
                            "renavam": renavam, "chassi": chassi, "valor_compra": float(valor_compra),
                            "data_compra": str(data_compra), "status": "Em Estoque",
                        }).execute()
                        st.success("Veículo cadastrado!")
                        st.rerun()
                    else:
                        st.warning("Informe pelo menos o Modelo e a Placa.")

    if eh_dono and aba_despesa:
        with aba_despesa:
            col_dv, col_dl = st.columns(2)
            with col_dv:
                st.subheader("🛠️ Despesa do Veículo")
                if df.empty:
                    st.info("Cadastre um veículo primeiro.")
                else:
                    opcoes_v = {f"{r['marca_modelo']} ({r['placa']})": r["id"] for _, r in df.iterrows()}
                    with st.form("form_desp_v", clear_on_submit=True):
                        v_sel = st.selectbox("Veículo", list(opcoes_v.keys()))
                        cat_v = st.selectbox("Categoria", ["Oficina / Mecânica", "Peças", "Documentação / IPVA", "Estética / Lavagem", "Outros"])
                        desc_v = st.text_input("Descrição")
                        val_v = st.number_input("Valor (R$)", min_value=0.0, step=50.0)
                        dt_v = st.date_input("Data", value=date.today(), key="dt_dv")
                        if st.form_submit_button("Lançar Gasto no Veículo", type="primary"):
                            if desc_v and val_v > 0:
                                sb.table("revenda_despesas_veiculo").insert({
                                    "loja_id": loja_id, "veiculo_id": opcoes_v[v_sel], "categoria": cat_v,
                                    "descricao": desc_v.strip(), "valor": float(val_v), "data_despesa": str(dt_v),
                                }).execute()
                                st.success("Despesa lançada!")
                                st.rerun()

            with col_dl:
                st.subheader("🏢 Despesa Fixa da Loja")
                with st.form("form_desp_loja", clear_on_submit=True):
                    cat_l = st.selectbox("Tipo de Conta", ["Aluguel", "Energia / Água", "Internet / Sistema", "Comissão / Funcionário", "Outros"])
                    desc_l = st.text_input("Descrição")
                    val_l = st.number_input("Valor (R$)", min_value=0.0, step=50.0, key="val_dl")
                    dt_l = st.date_input("Data", value=date.today(), key="dt_dl")
                    if st.form_submit_button("Lançar Despesa da Loja"):
                        if desc_l and val_l > 0:
                            sb.table("revenda_despesas_loja").insert({
                                "loja_id": loja_id, "categoria": cat_l, "descricao": desc_l.strip(),
                                "valor": float(val_l), "data_despesa": str(dt_l),
                            }).execute()
                            st.success("Despesa fixa registrada!")
                            st.rerun()

    with aba_venda:
        estoque_df = df[df["status"] == "Em Estoque"] if not df.empty else pd.DataFrame()
        if estoque_df.empty:
            st.info("Nenhum veículo disponível em estoque.")
        else:
            if eh_dono:
                opcoes_est = {f"{r['marca_modelo']} ({r['placa']}) | Custo: R$ {r['custo_total']:,.2f}": r for _, r in estoque_df.iterrows()}
            else:
                opcoes_est = {f"{r['marca_modelo']} ({r['placa']}) - Ano {r.get('ano') or '-'}": r for _, r in estoque_df.iterrows()}

            escolha = st.selectbox("Selecione o Veículo", list(opcoes_est.keys()))
            v_dados = opcoes_est[escolha]

            c1, c2 = st.columns(2)
            c_nome = c1.text_input("Nome Completo do Comprador")
            c_cpf = c2.text_input("CPF ou CNPJ do Comprador")
            c3, c4 = st.columns(2)
            c_tel = c3.text_input("WhatsApp / Telefone")
            km_venda = c4.number_input("KM no Ato da Entrega", min_value=0, value=int(v_dados.get("km_atual") or 0))

            checklist = st.multiselect(
                "Checklist de Entrega (sai no PDF):",
                ["Manual do Proprietário", "Chave Reserva", "CRV/ATPV-e Assinado", "Pneus Conferidos", "Revisão Básica Feita"],
                default=["CRV/ATPV-e Assinado"],
            )

            c5, c6 = st.columns(2)
            valor_padrao = float(v_dados["custo_total"]) if eh_dono else 0.0
            val_venda = c5.number_input("Valor Final da Venda (R$)", min_value=0.0, step=500.0, value=valor_padrao)
            dt_venda = c6.date_input("Data da Venda", value=date.today())

            if eh_dono:
                lucro_est = val_venda - float(v_dados["custo_total"])
                st.metric("Lucro Líquido Previsto neste Veículo", f"R$ {lucro_est:,.2f}")

            if st.button("Confirmar Venda e Gerar Garantia 3 Meses", type="primary"):
                if not c_nome.strip() or val_venda <= 0:
                    st.warning("Informe o nome do comprador e um valor de venda válido.")
                else:
                    upd = {
                        "status": "Vendido", "valor_venda": float(val_venda), "data_venda": str(dt_venda),
                        "km_atual": int(km_venda), "comprador_nome": c_nome.strip(), "comprador_cpf": c_cpf.strip(),
                        "comprador_telefone": c_tel.strip(), "checklist_entrega": ", ".join(checklist),
                        "vendido_por": "Proprietário" if eh_dono else f"Vendedor ({loja.get('usuario_vendedor')})",
                    }
                    sb.table("revenda_veiculos").update(upd).eq("id", v_dados["id"]).execute()

                    v_pdf = dict(v_dados)
                    v_pdf.update(upd)
                    st.session_state["pdf_pronto"] = gerar_pdf_garantia_loja(v_pdf, loja)
                    st.session_state["pdf_nome"] = f"Garantia_3Meses_{v_dados['placa']}.pdf"
                    st.success("Venda concluída! Baixe o PDF abaixo.")

            if "pdf_pronto" in st.session_state:
                st.download_button("⬇️ Baixar Recibo e Garantia (3 Meses) em PDF", data=st.session_state["pdf_pronto"], file_name=st.session_state["pdf_nome"], mime="application/pdf", type="primary")

    with aba_pdf:
        vendidos_df = df[df["status"] == "Vendido"] if not df.empty else pd.DataFrame()
        if vendidos_df.empty:
            st.info("Nenhuma venda registrada ainda.")
        else:
            opcoes_v = {f"{r['marca_modelo']} ({r['placa']}) - {r.get('comprador_nome') or 'N/I'}": r for _, r in vendidos_df.iterrows()}
            sel_v = st.selectbox("Escolha o veículo vendido:", list(opcoes_v.keys()))
            v_sel = dict(opcoes_v[sel_v])
            pdf_bytes = gerar_pdf_garantia_loja(v_sel, loja)
            st.download_button("📄 Baixar Segunda Via do Termo de Garantia (PDF)", data=pdf_bytes, file_name=f"Garantia_3Meses_{v_sel['placa']}.pdf", mime="application/pdf", type="primary")

    if eh_dono and aba_vendedor:
        with aba_vendedor:
            st.subheader("👥 Credenciais de Acesso Restrito para Vendedor")
            st.caption("O vendedor poderá consultar estoque, registrar vendas e emitir o PDF de garantia, mas não verá preços de compra, despesas nem lucros.")
            with st.form("form_vendedor"):
                u_vend = st.text_input("Usuário do Vendedor", value=loja.get("usuario_vendedor") or "").strip().lower()
                s_vend = st.text_input("Nova Senha do Vendedor", type="password")
                if st.form_submit_button("Salvar Acesso do Vendedor", type="primary"):
                    if u_vend and s_vend:
                        try:
                            sb.table("revenda_lojas").update({
                                "usuario_vendedor": u_vend,
                                "senha_vendedor_hash": gerar_hash_senha(s_vend),
                            }).eq("id", loja_id).execute()
                            st.success(f"Acesso do vendedor '{u_vend}' configurado com sucesso!")
                        except Exception as e:
                            st.error(f"Erro ao salvar (usuário pode já estar em uso): {e}")
                    else:
                        st.warning("Preencha o usuário e a senha do vendedor.")
