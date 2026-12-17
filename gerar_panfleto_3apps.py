import os
import tempfile
import qrcode
from fpdf import FPDF

https://pulse-motos.streamlit.app/ = "https://streamlit.app"
https://pulse-car.streamlit.app/ = "https://streamlit.app"
https://pulse-revenda.streamlit.app/ = "https://streamlit.app"
WHATSAPP = "(85) 9731-3872"

def criar_qr(url: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=10, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#000000", back_color="#ffffff")
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    img.save(tmp.name)
    return tmp.name

def gerar():
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    # Fundo Escuro Identico ao Modelo (#0D131A)
    pdf.set_fill_color(13, 19, 26)
    pdf.rect(0, 0, 210, 297, "F")

    # Topo
    pdf.set_y(16)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 6, "SISTEMA DE GESTAO PARA OFICINAS E REVENDAS", ln=True, align="C")

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 11, "CHEGA DE CADERNO E", ln=True, align="C")
    pdf.set_text_color(16, 185, 214)  # Ciano destaque
    pdf.cell(0, 11, "TALAO DE PAPEL!", ln=True, align="C")

    pdf.ln(3)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(203, 213, 225)
    pdf.cell(0, 7, "Organize sua oficina ou loja de veiculos direto pelo celular:", ln=True, align="C")

    # Caixa de Beneficios (#151E29)
    pdf.set_fill_color(21, 30, 41)
    pdf.set_draw_color(45, 62, 80)
    pdf.rect(16, 66, 178, 66, "DF")

    beneficios = [
        "Cadastro rapido de clientes, veiculos e placas",
        "Controle de estoque com baixa automatica",
        "Ordem de Servico e Garantia 3 Meses em PDF com SUA logo",
        "Calculo real de lucro liquido (compra, despesas e venda)",
        "Envio no WhatsApp do cliente e acesso restrito para equipe"
    ]

    y_b = 72
    for b in beneficios:
        pdf.set_xy(24, y_b)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(16, 185, 214)
        pdf.cell(7, 7, "v", ln=False)
        pdf.set_text_color(248, 250, 252)
        pdf.cell(160, 7, b, ln=True)
        y_b += 11.5

    # Faixa Azul Ciano - Teste Gratis
    pdf.set_fill_color(14, 154, 184)
    pdf.rect(16, 140, 178, 15, "F")
    pdf.set_xy(16, 143.5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(178, 8, "TESTE GRATIS POR 10 DIAS SEM CARTAO!", align="C")

    # 3 Cartoes Lado a Lado com QR Codes
    cards = [
        {"titulo": "OFICINA DE MOTOS", "dominio": "pulse-motos.streamlit.app", "url": LINK_MOTOS, "x": 16},
        {"titulo": "OFICINA DE CARROS", "dominio": "pulse-car.streamlit.app", "url": LINK_CARROS, "x": 77.5},
        {"titulo": "COMPRA E VENDA", "dominio": "pulse-revenda.streamlit.app", "url": LINK_REVENDA, "x": 139},
    ]

    for c in cards:
        x = c["x"]
        w = 55
        y = 165
        h = 84

        # Borda Ciano no Card
        pdf.set_fill_color(17, 25, 34)
        pdf.set_draw_color(14, 154, 184)
        pdf.set_line_width(0.6)
        pdf.rect(x, y, w, h, "DF")

        # Titulo do Card
        pdf.set_xy(x, y + 5)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(16, 185, 214)
        pdf.cell(w, 6, c["titulo"], align="C")

        # QR Code com fundo branco
        qr_file = criar_qr(c["url"])
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(x + 6.5, y + 14, 42, 42, "F")
        pdf.image(qr_file, x=x + 8, y=y + 15.5, w=39)
        os.remove(qr_file)

        # Link abaixo do QR
        pdf.set_xy(x, y + 61)
        pdf.set_font("Helvetica", "B", 7.2)
        pdf.set_text_color(248, 250, 252)
        pdf.cell(w, 5, c["dominio"], align="C")

        pdf.set_xy(x, y + 68)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(148, 163, 184)
        pdf.cell(w, 5, "Aponte a camera", align="C")

    # Texto instrucao rodape
    pdf.set_xy(16, 256)
    pdf.set_font("Helvetica", "", 10.5)
    pdf.set_text_color(203, 213, 225)
    pdf.cell(178, 6, "Aponte a camera do celular para o QR Code e crie sua conta em 30 segundos!", align="C")

    # Faixa Verde Rodape WhatsApp (#16A34A)
    pdf.set_fill_color(22, 163, 74)
    pdf.rect(24, 267, 162, 16, "F")
    pdf.set_xy(24, 271)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(162, 8, f"Duvidas e Suporte: {WHATSAPP}  -  Pulse", align="C")

    pdf.output("Panfleto_Pulse_3_Sistemas.pdf")
    print("✅ Gerado: Panfleto_Pulse_3_Sistemas.pdf")

if __name__ == "__main__":
    gerar()
