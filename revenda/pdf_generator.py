import os
import tempfile
from datetime import date, datetime
import requests
from fpdf import FPDF

def _baixar_logo_temporaria(logo_url: str):
    if not logo_url or not logo_url.startswith("http"):
        return None
    try:
        resp = requests.get(logo_url, timeout=5)
        if resp.status_code == 200:
            ext = ".png" if "png" in resp.headers.get("Content-Type", "").lower() else ".jpg"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
            tmp.write(resp.content)
            tmp.close()
            return tmp.name
    except Exception:
        return None
    return None

def gerar_pdf_garantia_loja(veiculo: dict, loja: dict) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    logo_path = _baixar_logo_temporaria(loja.get("logo_url", ""))
    if logo_path:
        try:
            pdf.image(logo_path, x=10, y=10, w=28)
            pdf.set_xy(42, 12)
        except Exception:
            pass
        finally:
            if os.path.exists(logo_path):
                os.remove(logo_path)

    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 7, loja.get("nome_loja", "REVENDA DE VEICULOS").upper(), ln=True)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, f"CNPJ: {loja.get('cnpj') or 'Nao informado'} | Tel: {loja.get('telefone') or 'Nao informado'}", ln=True)
    if loja.get("endereco"):
        pdf.cell(0, 5, f"Endereco: {loja['endereco']}", ln=True)

    pdf.ln(8)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "RECIBO DE COMPRA E VENDA E TERMO DE GARANTIA", ln=True, align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, f"Emitido em: {date.today().strftime('%d/%m/%Y')}", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(235, 235, 235)
    pdf.cell(0, 7, " 1. DADOS DO COMPRADOR", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(1)
    pdf.cell(0, 6, f"Nome: {veiculo.get('comprador_nome') or 'Nao informado'}", ln=True)
    pdf.cell(0, 6, f"CPF/CNPJ: {veiculo.get('comprador_cpf') or 'N/I'}   |   WhatsApp/Tel: {veiculo.get('comprador_telefone') or 'N/I'}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, " 2. IDENTIFICACAO DO VEICULO", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(1)
    pdf.cell(0, 6, f"Tipo: {veiculo['tipo']}   |   Marca/Modelo: {veiculo['marca_modelo']}   |   Ano: {veiculo.get('ano') or '-'}", ln=True)
    pdf.cell(0, 6, f"Placa: {veiculo['placa']}   |   Renavam: {veiculo.get('renavam') or 'N/I'}   |   Chassi: {veiculo.get('chassi') or 'N/I'}", ln=True)
    pdf.cell(0, 6, f"Quilometragem na Entrega: {veiculo.get('km_atual', 0):,} km", ln=True)

    data_v = veiculo.get("data_venda")
    data_fmt = datetime.strptime(str(data_v)[:10], "%Y-%m-%d").strftime("%d/%m/%Y") if data_v else date.today().strftime("%d/%m/%Y")
    valor_v = float(veiculo.get("valor_venda", 0))
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, f"Data da Venda: {data_fmt}   |   Valor Total Pago: R$ {valor_v:,.2f}", ln=True)

    if veiculo.get("checklist_entrega"):
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 6, f"Checklist de Entrega: {veiculo['checklist_entrega']}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, " 3. TERMO DE GARANTIA LEGAL (3 MESES / 90 DIAS)", ln=True, fill=True)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.ln(2)

    texto_garantia = (
        "Nos termos do Art. 26, inciso II, do Codigo de Defesa do Consumidor (Lei n. 8.078/90), "
        "a loja VENDEDORA assegura ao COMPRADOR garantia legal pelo prazo de 90 (noventa) dias corridos, "
        "contados a partir da data da venda acima especificada.\n\n"
        "COBERTURA:\n"
        "- A garantia abrange exclusivamente defeitos mecanicos internos de MOTOR e CAMBIO (caixa de marchas), "
        "observada a quilometragem registrada no ato da entrega.\n\n"
        "EXCLUSOES E PERDA DE GARANTIA:\n"
        "- Itens de desgaste natural e manutencao periodica (pneus, freios, embreagem, kit relacao, "
        "bateria, lampadas, velas, filtros, correias, oleos e fluidos).\n"
        "- Danos por mau uso, falta de lubrificacao/arrefecimento, colisoes, adulteracoes ou "
        "intervencoes mecanicas realizadas por terceiros sem autorizacao previa da VENDEDORA.\n\n"
        "O COMPRADOR declara ter vistoriado e testado o veiculo, recebendo-o em pleno funcionamento."
    )
    pdf.multi_cell(0, 5, texto_garantia)
    pdf.ln(14)

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(90, 5, "________________________________________", ln=False, align="C")
    pdf.cell(10, 5, "", ln=False)
    pdf.cell(90, 5, "________________________________________", ln=True, align="C")

    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(90, 5, loja.get("nome_loja", "Vendedor"), ln=False, align="C")
    pdf.cell(10, 5, "", ln=False)
    pdf.cell(90, 5, veiculo.get("comprador_nome") or "Comprador", ln=True, align="C")

    return bytes(pdf.output())
