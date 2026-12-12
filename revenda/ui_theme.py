import streamlit as st

def aplicar_tema_pro():
    st.markdown("""
    <style>
        /* Esconde menu padrão e rodapé do Streamlit */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background: transparent !important;}

        /* Fundo geral mais sofisticado */
        .stApp {
            background: radial-gradient(circle at top right, #161b26 0%, #0b0e14 100%);
        }

        /* Cartão da Tela de Login */
        .login-header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 24px 20px;
            text-align: center;
            margin-bottom: 18px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
        }
        .login-badge {
            display: inline-block;
            background: rgba(239, 68, 68, 0.15);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.35);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
        }
        .login-title {
            font-size: 26px;
            font-weight: 800;
            color: #f8fafc;
            margin: 0;
        }
        .login-sub {
            font-size: 13.5px;
            color: #94a3b8;
            margin-top: 6px;
        }

        /* Estilização dos Cartões de Métricas (KPIs) */
        div[data-testid="stMetric"] {
            background: linear-gradient(180deg, #161e2e 0%, #111827 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-left: 4px solid #ef4444;
            padding: 14px 16px;
            border-radius: 12px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
        }
        div[data-testid="stMetric"] label {
            color: #94a3b8 !important;
            font-size: 13px !important;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            color: #f8fafc !important;
            font-weight: 700 !important;
        }

        /* Botões primários com visual moderno */
        button[kind="primary"] {
            background: linear-gradient(90deg, #dc2626 0%, #b91c1c 100%) !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            letter-spacing: 0.3px;
            transition: all 0.2s ease-in-out;
        }
        button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 20px rgba(220, 38, 38, 0.4);
        }

        /* Banner Superior do Painel */
        .top-banner {
            background: linear-gradient(90deg, #1e293b 0%, #111827 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            padding: 16px 22px;
            margin-bottom: 16px;
        }
    </style>
    """, unsafe_allow_html=True)
