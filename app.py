import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# Configuração da Página
st.set_page_config(
    page_title="Binary Signals Pro",
    layout="wide",
    page_icon="📈",
    initial_sidebar_state="collapsed"
)

# CSS Personalizado para Estilo Dark/Moderno
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    .metric-card {
        background-color: #1e2127;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #2b303b;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        margin-bottom: 20px;
    }
    .metric-card h3 {
        color: #a0a0a0;
        font-size: 1.2rem;
        margin-bottom: 10px;
    }
    .price-text {
        font-size: 2rem;
        font-weight: bold;
        margin: 10px 0;
    }
    .signal-box {
        margin-top: 15px;
        padding: 10px;
        border-radius: 8px;
        font-weight: bold;
        font-size: 1.5rem;
    }
    .signal-call {
        background-color: rgba(0, 255, 0, 0.1);
        color: #00ff00;
        border: 1px solid #00ff00;
    }
    .signal-put {
        background-color: rgba(255, 75, 75, 0.1);
        color: #ff4b4b;
        border: 1px solid #ff4b4b;
    }
    .signal-wait {
        background-color: rgba(136, 136, 136, 0.1);
        color: #888;
        border: 1px solid #888;
    }
    .indicator-text {
        font-size: 0.9rem;
        color: #666;
        margin: 2px 0;
    }
</style>
""", unsafe_allow_html=True)

def calculate_indicators(df):
    """Calcula RSI e Bollinger Bands"""
    if df.empty:
        return df
        
    # RSI (14)
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # Bollinger Bands (20, 2)
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['STD_20'] = df['Close'].rolling(window=20).std()
    df['Upper_BB'] = df['SMA_20'] + (2 * df['STD_20'])
    df['Lower_BB'] = df['SMA_20'] - (2 * df['STD_20'])
    
    return df

def get_signal(row):
    """Determina o sinal baseado na estratégia (Ajustado para mais frequência)"""
    try:
        price = row['Close']
        rsi = row['RSI']
        upper = row['Upper_BB']
        lower = row['Lower_BB']
        
        # Lógica Ajustada:
        # Se RSI estiver baixo (< 45), indica oportunidade de COMPRA (Preço "barato")
        # Se RSI estiver alto (> 55), indica oportunidade de VENDA (Preço "caro")
        
        if rsi < 45:
            # Se tocar na banda ou RSI < 30, é um sinal mais forte, mas mostraremos COMPRA igual
            return "COMPRA (CALL) 🔼", "signal-call"
            
        elif rsi > 55:
            return "VENDA (PUT) 🔽", "signal-put"
            
        else:
            # Apenas entre 45 e 55 fica neutro
            return "NEUTRO 😐", "signal-wait"
    except:
        return "ERRO", "signal-wait"

def main():
    st.title("⚡ Sinais Opções Binárias - AI Dashboard")
    st.markdown("### Monitoramento de Reversão (RSI + Bollinger)")
    
    # Controles
    col_control1, col_control2 = st.columns([1, 4])
    with col_control1:
        interval = st.selectbox("Timeframe", ["1m", "5m", "15m"], index=1)
    with col_control2:
        if st.button("🔄 Atualizar Sinais", use_container_width=True):
            st.rerun()

    tickers = {
        "EUR/USD": "EURUSD=X",
        "EUR/JPY": "EURJPY=X",
        "EUR/GBP": "EURGBP=X"
    }
    
    # Container para os cards
    cols = st.columns(len(tickers))
    
    for i, (name, symbol) in enumerate(tickers.items()):
        with cols[i]:
            try:
                # Buscar dados (pegamos um pouco mais para garantir o cálculo dos indicadores)
                data = yf.download(symbol, period="1d", interval=interval, progress=False)
                
                # Correção para novas versões do yfinance que retornam MultiIndex
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)
                
                if len(data) < 20:
                    st.warning(f"Carregando {name}...")
                    continue
                
                # Calcular indicadores
                df = calculate_indicators(data)
                
                # Pegar último candle fechado (ou atual em formação)
                latest = df.iloc[-1]
                
                # Obter sinal
                signal_text, signal_class = get_signal(latest)
                
                # Formatação de cores para variação de preço
                prev_close = df.iloc[-2]['Close']
                price_color = "#00ff00" if latest['Close'] > prev_close else "#ff4b4b"
                
                # Renderizar Card HTML
                st.markdown(f"""
                <div class="metric-card">
                    <h3>{name}</h3>
                    <div class="price-text" style="color: {price_color}">
                        {latest['Close']:.5f}
                    </div>
                    <div class="indicator-text">RSI: <b>{latest['RSI']:.1f}</b></div>
                    <div class="indicator-text">BB Up: {latest['Upper_BB']:.5f}</div>
                    <div class="indicator-text">BB Low: {latest['Lower_BB']:.5f}</div>
                    <div class="signal-box {signal_class}">
                        {signal_text}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"Erro em {name}")
                st.caption(str(e))

    st.markdown("---")
    st.caption("⚠️ **Aviso de Risco:** Este aplicativo é para fins educacionais. O mercado de Opções Binárias e Forex envolve alto risco. Dados fornecidos via Yahoo Finance podem ter atraso.")

if __name__ == "__main__":
    main()
