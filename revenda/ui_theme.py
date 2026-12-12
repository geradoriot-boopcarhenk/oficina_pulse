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

def get_svg_auto_moto(width: int = 64) -> str:
    return f"""
    <svg width="{width}" height="{int(width*0.55)}" viewBox="0 0 160 88" fill="none" xmlns="http://w3.org">
      <defs>
        <linearGradient id="redGrad" x1="0" y1="0" x2="160" y2="88" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#f87171"/>
          <stop offset="100%" stop-color="#dc2626"/>
        </linearGradient>
        <linearGradient id="metalGrad" x1="0" y1="0" x2="0" y2="88" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#f8fafc"/>
          <stop offset="100%" stop-color="#94a3b8"/>
        </linearGradient>
      </defs>
      <!-- Silhueta Esportiva Carro -->
      <path d="M18 54 L32 34 C36 28 43 25 51 25 L88 25 C96 25 103 29 108 35 L122 48 L142 51 C147 52 150 56 150 61 L150 66 L12 66 L12 60 C12 56 14 54 18 54 Z" fill="url(#metalGrad)" fill-opacity="0.14" stroke="url(#metalGrad)" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M38 35 L52 28 L86 28 L99 36 L38 35 Z" fill="#0f172a" stroke="#cbd5e1" stroke-width="1.5"/>
      <!-- Linha Dinâmica Vermelha -->
      <path d="M10 66 L152 66" stroke="url(#redGrad)" stroke-width="3" stroke-linecap="round"/>
      <!-- Rodas Carro -->
      <circle cx="40" cy="66" r="11" fill="#0b0e14" stroke="url(#redGrad)" stroke-width="3"/>
      <circle cx="40" cy="66" r="4" fill="#e2e8f0"/>
      <circle cx="118" cy="66" r="11" fill="#0b0e14" stroke="url(#redGrad)" stroke-width="3"/>
      <circle cx="118" cy="66" r="4" fill="#e2e8f0"/>
      <!-- Destaque Esportivo Moto à Frente -->
      <path d="M62 56 L76 42 L94 42 L104 53" stroke="url(#redGrad)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="62" cy="66" r="9" fill="#0b0e14" stroke="#f8fafc" stroke-width="2.5"/>
      <circle cx="105" cy="66" r="9" fill="#0b0e14" stroke="#f8fafc" stroke-width="2.5"/>
    </svg>
    """

def get_svg_moto(width: int = 64) -> str:
    return f"""
    <svg width="{width}" height="{int(width*0.6)}" viewBox="0 0 140 84" fill="none" xmlns="http://w3.org">
      <defs>
        <linearGradient id="redMoto" x1="0" y1="0" x2="140" y2="84" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#f87171"/>
          <stop offset="100%" stop-color="#dc2626"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="60" r="14" fill="#0b0e14" stroke="#f8fafc" stroke-width="3"/>
      <circle cx="32" cy="60" r="5" fill="#ef4444"/>
      <circle cx="108" cy="60" r="14" fill="#0b0e14" stroke="#f8fafc" stroke-width="3"/>
      <circle cx="108" cy="60" r="5" fill="#ef4444"/>
      <path d="M32 60 L54 38 L82 38 L108 60" stroke="url(#redMoto)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M46 30 L74 30 L88 20 L100 22" stroke="#cbd5e1" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M58 48 L82 48" stroke="#f8fafc" stroke-width="2.5" stroke-linecap="round"/>
    </svg>
    """

def get_svg_carro(width: int = 68) -> str:
    return f"""
    <svg width="{width}" height="{int(width*0.52)}" viewBox="0 0 150 78" fill="none" xmlns="http://w3.org">
      <defs>
        <linearGradient id="redCar" x1="0" y1="0" x2="150" y2="78" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#f87171"/>
          <stop offset="100%" stop-color="#dc2626"/>
        </linearGradient>
      </defs>
      <path d="M16 48 L30 26 C35 20 42 18 50 18 L92 18 C100 18 107 21 112 28 L125 41 L140 44 C144 45 146 49 146 54 L146 58 L10 58 L10 53 C10 49 12 48 16 48 Z" fill="#f8fafc" fill-opacity="0.12" stroke="#f8fafc" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M36 29 L50 22 L90 22 L103 30 Z" fill="#0f172a" stroke="#cbd5e1" stroke-width="1.5"/>
      <path d="M8 58 L148 58" stroke="url(#redCar)" stroke-width="3" stroke-linecap="round"/>
      <circle cx="38" cy="58" r="11" fill="#0b0e14" stroke="url(#redCar)" stroke-width="3"/>
      <circle cx="38" cy="58" r="4" fill="#e2e8f0"/>
      <circle cx="116" cy="58" r="11" fill="#0b0e14" stroke="url(#redCar)" stroke-width="3"/>
      <circle cx="116" cy="58" r="4" fill="#e2e8f0"/>
    </svg>
    """

def aplicar_estilo_admin():
    st.markdown("""
    <style>
        /* Cartões de Formulários e Expanders */
        div[data-testid="stForm"] {
            background: linear-gradient(180deg, #161e2e 0%, #111827 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            padding: 20px;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        }
        div[data-testid="stExpander"] {
            background-color: #131a26;
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
        }
    </style>
    """, unsafe_allow_html=True)
