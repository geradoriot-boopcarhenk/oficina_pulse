import os
import requests
import streamlit as st
from datetime import datetime, timedelta

def _get_config():
    api_key = st.secrets.get("ASAAS_API_KEY") or os.getenv("ASAAS_API_KEY", "")
    base_url = st.secrets.get("ASAAS_URL") or os.getenv("ASAAS_URL", "https://asaas.com")
    valor = float(st.secrets.get("VALOR_MENSALIDADE") or os.getenv("VALOR_MENSALIDADE", "99.90"))
    return api_key.strip(), base_url.rstrip("/"), valor

def _headers():
    api_key, _, _ = _get_config()
    return {
        "access_token": api_key,
        "Content-Type": "application/json"
    }

def criar_cobranca_pix(nome_oficina, cpf_cnpj="00000000000", valor_custom=None):
    api_key, base_url, valor_padrao = _get_config()
    valor = float(valor_custom) if valor_custom else valor_padrao
    if not api_key:
        return None, "Chave ASAAS_API_KEY não configurada nos Secrets do Streamlit."

    # 1. Cria ou busca cliente no Asaas
    cpf_limpo = "".join(filter(str.isdigit, str(cpf_cnpj))) or "24971563792"
    res_cli = requests.post(
        f"{base_url}/customers",
        headers=_headers(),
        json={"name": f"Oficina {nome_oficina}", "cpfCnpj": cpf_limpo}
    )
    if res_cli.status_code not in (200, 201):
        return None, f"Erro ao registrar cliente no Asaas: {res_cli.text}"
    customer_id = res_cli.json().get("id")

    # 2. Cria cobranca Pix com vencimento para hoje
    vencimento = datetime.now().strftime("%Y-%m-%d")
    res_cob = requests.post(
        f"{base_url}/payments",
        headers=_headers(),
        json={
            "customer": customer_id,
            "billingType": "PIX",
            "value": valor,
            "dueDate": vencimento,
            "description": f"Assinatura Mensal Sistema Pulse - {nome_oficina}"
        }
    )
    if res_cob.status_code not in (200, 201):
        return None, f"Erro ao gerar cobrança Pix: {res_cob.text}"
    payment_id = res_cob.json().get("id")

    # 3. Busca o QR Code e o Copia e Cola
    res_qr = requests.get(f"{base_url}/payments/{payment_id}/pixQrCode", headers=_headers())
    if res_qr.status_code != 200:
        return None, f"Erro ao obter QR Code Pix: {res_qr.text}"

    qr_data = res_qr.json()
    return {
        "payment_id": payment_id,
        "encodedImage": qr_data.get("encodedImage"),
        "payload": qr_data.get("payload"),
        "valor": valor
    }, ""

def verificar_pagamento_e_liberar(payment_id):
    api_key, base_url, _ = _get_config()
    if not api_key or not payment_id:
        return False, "Dados de cobrança ausentes."

    res = requests.get(f"{base_url}/payments/{payment_id}", headers=_headers())
    if res.status_code != 200:
        return False, f"Erro ao consultar Asaas ({res.status_code})."

    status = res.json().get("status", "")
    if status in ("RECEIVED", "CONFIRMED", "RECEIVED_IN_CASH"):
        return True, status
    return False, f"Status atual no Asaas: {status} (Aguardando confirmação do banco)"
