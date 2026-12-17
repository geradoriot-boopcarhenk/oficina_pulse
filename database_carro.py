# database_carro.py - Sincronizacao SaaS Pro com Segurança de Secrets
import requests
import pandas as pd
import re
import streamlit as st
import bcrypt

# Chaves de infraestrutura lidas direto do cofre seguro da nuvem
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

def autenticar_oficina(usuario, senha):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?usuario=eq.{usuario}"
    res = requests.get(url, headers=HEADERS)
    if res.status_code == 200 and len(res.json()) > 0:
        oficina = res.json()[0] if isinstance(res.json(), list) else res.json()
        senha_criptografada = oficina.get("senha", "").encode('utf-8')
        # Verifica se a senha digitada bate com o hash salvo no banco
        if bcrypt.checkpw(senha.encode('utf-8'), senha_criptografada):
            return res.json()
    return None

def cadastrar_nova_oficina(nome, usuario, senha, whatsapp_dono=""):
    url = f"{SUPABASE_URL}/rest/v1/oficinas"
    # Gera o sal e criptografa a senha antes de mandar para o Supabase
    sal = bcrypt.gensalt()
    senha_hash = bcrypt.hashpw(senha.encode('utf-8'), sal).decode('utf-8')
    
    dados = {"nome_oficina": nome, "usuario": usuario, "whatsapp_dono": whatsapp_dono, "senha": senha_hash, "status_pagamento": "Ativo"}
    st.cache_data.clear()
    res = requests.post(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 201):
        st.error(f"Detalhe Supabase ({res.status_code}): {res.text}")
    return res.status_code in (200, 201)

def obter_status_assinatura(oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}&select=status_pagamento"
    res = requests.get(url, headers=HEADERS)
    if res.status_code == 200 and len(res.json()) > 0:
        return res.json()[0].get('status_pagamento', 'Ativo')
    return 'Ativo'

def listar_todas_oficinas():
    url = f"{SUPABASE_URL}/rest/v1/oficinas?select=*"
    res = requests.get(url, headers=HEADERS)
    return res.json() if res.status_code == 200 else []


def salvar_logomarca_oficina(oficina_id, imagem_base64):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    dados = {"logomarca_base64": imagem_base64}
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json=dados)
    return res.status_code == 200

def obter_logomarca_oficina(oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}&select=logomarca_base64"
    res = requests.get(url, headers=HEADERS)
    if res.status_code == 200 and len(res.json()) > 0:
        return res.json()[0].get('logomarca_base64')
    return None

@st.cache_data(ttl=20, show_spinner=False)
def listar_pecas_estoque(oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/estoque_pecas?oficina_id=eq.{oficina_id}&select=*"
    res = requests.get(url, headers=HEADERS)
    return res.json() if res.status_code == 200 else []

def cadastrar_peca_estoque(oficina_id, nome, qtd, custo, venda):
    url = f"{SUPABASE_URL}/rest/v1/estoque_pecas"
    dados = {
        "oficina_id": oficina_id,
        "nome_peça": nome,
        "quantidade_atual": int(qtd),
        "preco_custo": float(custo),
        "preco_venda": float(venda)
    }
    st.cache_data.clear()
    res = requests.post(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 201):
        st.error(f"Detalhe Supabase ({res.status_code}): {res.text}")
    return res.status_code in (200, 201)

@st.cache_data(ttl=20, show_spinner=False)
def listar_clientes(oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/clientes?oficina_id=eq.{oficina_id}&select=*"
    res = requests.get(url, headers=HEADERS)
    return res.json() if res.status_code == 200 else []

def cadastrar_cliente(nome, telephone, cpf, oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/clientes"
    dados = {"nome": nome, "telefone": telephone, "cpf": cpf, "oficina_id": oficina_id}
    st.cache_data.clear()
    res = requests.post(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 201):
        st.error(f"Detalhe Supabase ({res.status_code}): {res.text}")
    return res.status_code in (200, 201)

def criar_ordem_servico(cliente_id, descricao, valor_mao_de_obra, oficina_id=None):
    url = f"{SUPABASE_URL}/rest/v1/ordens_servico"
    dados = {
        "cliente_id": cliente_id,
        "descricao_problema": f"{descricao} | Mão de Obra: R$ {valor_mao_de_obra:.2f}",
        "status": "Pendente"
    }
    st.cache_data.clear()
    res = requests.post(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 201):
        st.error(f"Detalhe Supabase ({res.status_code}): {res.text}")
    return res.status_code in (200, 201)

@st.cache_data(ttl=20, show_spinner=False)
def listar_ordens_servico(oficina_id=None):
    filtro = f"oficina_id=eq.{oficina_id}&" if oficina_id else ""
    url = f"{SUPABASE_URL}/rest/v1/ordens_servico?{filtro}select=*,clientes(nome,telefone,cpf)"
    res = requests.get(url, headers=HEADERS)
    return res.json() if res.status_code == 200 else []

def atualizar_status_os(os_id, novo_status, oficina_id=None):
    url = f"{SUPABASE_URL}/rest/v1/ordens_servico?id=eq.{os_id}"
    dados = {"status": novo_status}
    st.cache_data.clear(); requests.patch(url, headers=HEADERS, json=dados)
    
    if novo_status == 'Concluído' and oficina_id:
        url_os = f"{SUPABASE_URL}/rest/v1/ordens_servico?id=eq.{os_id}&select=descricao_problema"
        res_os = requests.get(url_os, headers=HEADERS)
        if res_os.status_code == 200 and len(res_os.json()) > 0:
            texto = res_os.json()[0].get("descricao_problema", "")
            match = re.search(r'\+\s*Peça:\s*(.+?)\s*\(x(\d+)\)', texto, re.IGNORECASE)
            if match:
                nome_peca_usada = match.group(1).strip()
                qtd_usada = int(match.group(2))
                
                pecas_totais = listar_pecas_estoque(oficina_id)
                for p in pecas_totais:
                    nome_banco = p.get('nome_peça') or p.get('nome_peca') or ""
                    if nome_banco.strip().lower() == nome_peca_usada.lower():
                        qtd_banco = p.get('quantidade_atual') or p.get('quantidade') or 0
                        nova_qtd = max(0, int(qtd_banco) - qtd_usada)
                        url_update = f"{SUPABASE_URL}/rest/v1/estoque_pecas?id=eq.{p['id']}"
                        campo_qtd = 'quantidade' if 'quantidade' in p else 'quantidade_atual'
                        st.cache_data.clear(); requests.patch(url_update, headers=HEADERS, json={campo_qtd: int(nova_qtd)})
                        break

def contar_os_por_status(status):
    url = f"{SUPABASE_URL}/rest/v1/ordens_servico?status=eq.{status}&select=id"
    res = requests.get(url, headers=HEADERS)
    return len(res.json()) if res.status_code == 200 else 0

def obter_totais_financeiros():
    url = f"{SUPABASE_URL}/rest/v1/ordens_servico?status=eq.Concluído&select=descricao_problema"
    res = requests.get(url, headers=HEADERS)
    total = 0.0
    if res.status_code == 200:
        for os in res.json():
            texto = os.get("descricao_problema", "")
            match = re.search(r'Mão de Obra: R\$ ([\d.]+)', texto, re.IGNORECASE)
            if match:
                total += float(match.group(1))
    return total

def atualizar_peca_estoque(peca_id, nova_qtd, novo_custo, novo_venda):
    url = f"{SUPABASE_URL}/rest/v1/estoque_pecas?id=eq.{peca_id}"
    dados = {
        "quantidade_atual": int(nova_qtd),
        "preco_custo": float(novo_custo),
        "preco_venda": float(novo_venda)
    }
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 204):
        res_alt = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={
            "quantidade": int(nova_qtd),
            "preco_custo": float(novo_custo),
            "preco_venda": float(novo_venda)
        })
        return res_alt.status_code in (200, 204)
    return True

def atualizar_cliente(cliente_id, nome, telefone, cpf):
    url = f"{SUPABASE_URL}/rest/v1/clientes?id=eq.{cliente_id}"
    dados = {"nome": nome, "telefone": telefone, "cpf": cpf}
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json=dados)
    return res.status_code in (200, 204)

def excluir_cliente(cliente_id):
    url = f"{SUPABASE_URL}/rest/v1/clientes?id=eq.{cliente_id}"
    res = st.cache_data.clear(); requests.delete(url, headers=HEADERS)
    return res.status_code in (200, 204)

def alterar_status_oficina(oficina_id, novo_ativo):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"ativo": bool(novo_ativo)})
    if res.status_code in (200, 204):
        return True, ""
    status_str = "Ativo" if novo_ativo else "Bloqueado"
    res2 = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"status_assinatura": status_str})
    if res2.status_code in (200, 204):
        return True, ""
    return False, f"({res.status_code}) {res.text} | ({res2.status_code}) {res2.text}"

def salvar_payment_id_oficina(oficina_id, payment_id):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"asaas_payment_id": payment_id})
    return res.status_code in (200, 204)

def atualizar_valor_mensalidade(oficina_id, novo_valor):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"valor_mensalidade": float(novo_valor)})
    return res.status_code in (200, 204)

def atualizar_logo_oficina(oficina_id, logo_base64):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    res = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"logo_base64": logo_base64})
    if res.status_code in (200, 204):
        return True
    res2 = st.cache_data.clear(); requests.patch(url, headers=HEADERS, json={"logo": logo_base64})
    return res2.status_code in (200, 204)

def listar_leads():
    url = f"{SUPABASE_URL}/rest/v1/leads_prospeccao?select=*&order=created_at.desc"
    res = requests.get(url, headers=HEADERS)
    return res.json() if res.status_code == 200 else []

def cadastrar_lead(nome_oficina, bairro_cidade, whatsapp, observacao=""):
    st.cache_data.clear()
    url = f"{SUPABASE_URL}/rest/v1/leads_prospeccao"
    dados = {
        "nome_oficina": nome_oficina,
        "bairro_cidade": bairro_cidade,
        "whatsapp": whatsapp,
        "status": "Novo Lead",
        "observacao": observacao
    }
    st.cache_data.clear()
    res = requests.post(url, headers=HEADERS, json=dados)
    if res.status_code not in (200, 201):
        st.error(f"Detalhe Supabase ({res.status_code}): {res.text}")
    return res.status_code in (200, 201)

def atualizar_status_lead(lead_id, novo_status):
    st.cache_data.clear()
    url = f"{SUPABASE_URL}/rest/v1/leads_prospeccao?id=eq.{lead_id}"
    res = requests.patch(url, headers=HEADERS, json={"status": novo_status})
    return res.status_code in (200, 204)

def excluir_lead(lead_id):
    st.cache_data.clear()
    url = f"{SUPABASE_URL}/rest/v1/leads_prospeccao?id=eq.{lead_id}"
    res = requests.delete(url, headers=HEADERS)
    return res.status_code in (200, 204)


def excluir_oficina(oficina_id):
    url = f"{SUPABASE_URL}/rest/v1/oficinas?id=eq.{oficina_id}"
    st.cache_data.clear()
    res = requests.delete(url, headers=HEADERS)
    if res.status_code in (200, 204):
        return True, ""
    return False, f"{res.status_code} {res.text}"
