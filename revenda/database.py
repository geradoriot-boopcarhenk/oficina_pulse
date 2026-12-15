import os
from datetime import datetime, timedelta, timezone
import bcrypt
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def _get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.environ.get(key, default)

SUPABASE_URL = _get_secret("SUPABASE_URL")
SUPABASE_KEY = _get_secret("SUPABASE_KEY")
ADMIN_USER = _get_secret("ADMIN_USER", "admin")
ADMIN_PASS = _get_secret("ADMIN_PASS", "admin123")
ASAAS_API_KEY = _get_secret("ASAAS_API_KEY")

@st.cache_resource
def get_supabase() -> Client:
    if not SUPABASE_URL or "SUA_URL" in SUPABASE_URL:
        st.error("⚠️ Configure SUPABASE_URL e SUPABASE_KEY nos Secrets ou .env.")
        st.stop()
    return create_client(SUPABASE_URL, SUPABASE_KEY)

def gerar_hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verificar_senha(senha: str, senha_hash: str) -> bool:
    if not senha_hash:
        return False
    try:
        return bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8"))
    except Exception:
        return False

def _verificar_validade_teste(loja: dict) -> dict:
    """Se estiver em Teste e os 10 dias já passaram, bloqueia automaticamente."""
    if loja.get("status_acesso") == "Teste" and loja.get("teste_expira_em"):
        expira = datetime.fromisoformat(str(loja["teste_expira_em"]).replace("Z", "+00:00"))
        if datetime.now(timezone.utc) > expira:
            sb = get_supabase()
            sb.table("revenda_lojas").update({"status_acesso": "Bloqueado"}).eq("id", loja["id"]).execute()
            loja["status_acesso"] = "Bloqueado"
    return loja

def cadastrar_loja_teste(nome_loja: str, whatsapp: str, usuario: str, senha: str):
    sb = get_supabase()
    expira_em = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()
    res = sb.table("revenda_lojas").insert({
        "nome_loja": nome_loja.strip(),
        "telefone": "".join(filter(str.isdigit, whatsapp)),
        "usuario_acesso": usuario.strip().lower(),
        "senha_hash": gerar_hash_senha(senha),
        "status_acesso": "Teste",
        "valor_mensalidade": 99.90,
        "teste_expira_em": expira_em,
    }).execute()
    return res.data[0] if res.data else None

def _asaas_base_url():
    b = chr(47)
    dom = "api." + "asaas.com"
    return f"https:{b}{b}{dom}{b}v3"

def gerar_pix_asaas_revenda(loja: dict):
    if not ASAAS_API_KEY:
        return None
    base = _asaas_base_url()
    b = chr(47)
    headers = {"access_token": ASAAS_API_KEY, "Content-Type": "application/json"}
    try:
        customer_id = loja.get("asaas_customer_id")
        if not customer_id:
            payload_cli = {
                "name": f"Loja {loja.get('nome_loja', 'Cliente Pulse')}",
                "cpfCnpj": "24971563792",
                "externalReference": str(loja.get("id", ""))
            }
            r_cli = requests.post(f"{base}{b}customers", headers=headers, json=payload_cli, timeout=8)
            if r_cli.status_code in (200, 201):
                customer_id = r_cli.json().get("id")
                sb = get_supabase()
                sb.table("revenda_lojas").update({"asaas_customer_id": customer_id}).eq("id", loja["id"]).execute()
                loja["asaas_customer_id"] = customer_id
        if not customer_id:
            return None

        valor = float(loja.get("valor_mensalidade") or 99.90)
        from datetime import timedelta
        venc = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%d")
        payload_cob = {
            "customer": customer_id,
            "billingType": "PIX",
            "value": valor,
            "dueDate": venc,
            "description": f"Mensalidade Sistema Pulse Revenda - {loja.get('nome_loja', '')}"
        }
        r_cob = requests.post(f"{base}{b}payments", headers=headers, json=payload_cob, timeout=8)
        if r_cob.status_code not in (200, 201):
            return None
        pay_id = r_cob.json().get("id")
        r_qr = requests.get(f"{base}{b}payments{b}{pay_id}{b}pixQrCode", headers=headers, timeout=8)
        if r_qr.status_code == 200:
            data_qr = r_qr.json()
            return {
                "payment_id": pay_id,
                "encodedImage": data_qr.get("encodedImage"),
                "payload": data_qr.get("payload")
            }
    except Exception:
        pass
    return None

def verificar_pagamento_asaas(loja: dict) -> bool:
    customer_id = loja.get("asaas_customer_id")
    if not ASAAS_API_KEY or not customer_id:
        return False
    try:
        base = _asaas_base_url()
        b = chr(47)
        headers = {"access_token": ASAAS_API_KEY}
        url = f"{base}{b}payments?customer={customer_id}&limit=5"
        resp = requests.get(url, headers=headers, timeout=6)
        if resp.status_code == 200:
            pagamentos = resp.json().get("data", [])
            if any(p.get("status") in ("RECEIVED", "CONFIRMED") for p in pagamentos):
                sb = get_supabase()
                sb.table("revenda_lojas").update({
                    "status_acesso": "Ativo",
                    "ultimo_pagamento_em": datetime.now(timezone.utc).isoformat()
                }).eq("id", loja["id"]).execute()
                return True
    except Exception:
        pass
    return False
    try:
        headers = {"access_token": ASAAS_API_KEY}
        url = f"https://asaas.com{customer_id}&limit=3"
        resp = requests.get(url, headers=headers, timeout=6)
        if resp.status_code == 200:
            pagamentos = resp.json().get("data", [])
            if any(p.get("status") in ("RECEIVED", "CONFIRMED") for p in pagamentos):
                sb = get_supabase()
                sb.table("revenda_lojas").update({
                    "status_acesso": "Ativo",
                    "ultimo_pagamento_em": datetime.now(timezone.utc).isoformat()
                }).eq("id", loja["id"]).execute()
                return True
    except Exception:
        pass
    return False

def autenticar_usuario(usuario: str, senha: str):
    if usuario == ADMIN_USER and senha == ADMIN_PASS:
        return {"role": "admin", "dados": {"nome": "Administrador Mestre"}}

    sb = get_supabase()

    res_dono = sb.table("revenda_lojas").select("*").eq("usuario_acesso", usuario).execute()
    if res_dono.data:
        loja = res_dono.data[0]
        if verificar_senha(senha, loja["senha_hash"]):
            loja = _verificar_validade_teste(loja)
            return {"role": "loja", "perfil": "dono", "dados": loja}

    res_vend = sb.table("revenda_lojas").select("*").eq("usuario_vendedor", usuario).execute()
    if res_vend.data:
        loja = res_vend.data[0]
        if verificar_senha(senha, loja.get("senha_vendedor_hash", "")):
            loja = _verificar_validade_teste(loja)
            return {"role": "loja", "perfil": "vendedor", "dados": loja}

    return None

def buscar_resumo_veiculos(loja_id: str) -> pd.DataFrame:
    sb = get_supabase()
    res = sb.table("revenda_resumo_financeiro").select("*").eq("loja_id", loja_id).order("created_at", desc=True).execute()
    return pd.DataFrame(res.data)

def buscar_despesas_gerais(loja_id: str) -> pd.DataFrame:
    sb = get_supabase()
    res = sb.table("revenda_despesas_loja").select("*").eq("loja_id", loja_id).order("data_despesa", desc=True).execute()
    return pd.DataFrame(res.data)
