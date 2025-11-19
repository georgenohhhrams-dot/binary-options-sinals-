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

# CSS Personalizado para Estilo Dark/Moderno (CÓDIGO INTACTO)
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
    """Calcula RSI e Bollinger Bands (CÓDIGO INTACTO)"""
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

def get_signal(row, prev_close):
    """
    Estratégia de Reversão Imediata (Mais dinâmica) (CÓDIGO INTACTO)
    - Se o preço SUBIU em relação ao anterior -> Indica VENDA (PUT)
    - Se o preço CAIU em relação ao anterior -> Indica COMPRA (CALL)
    """
    try:
        current_price = row['Close']
        
        # Se o preço atual é MAIOR que o anterior (Subiu) -> Apostamos na queda (PUT)
        if current_price > prev_close:
            return "VENDA (PUT) 🔽", "signal-put"
            
        # Se o preço atual é MENOR que o anterior (Caiu) -> Apostamos na alta (CALL)
        elif current_price < prev_close:
            return "COMPRA (CALL) 🔼", "signal-call"
            
        else:
            return "NEUTRO 😐", "signal-wait"
    except:
        return "ERRO", "signal-wait"

def show_interstitial_ad():
    """
    Exibe um anúncio intersticial (tela cheia) quando o botão é clicado.
    Alteração: Uso da tag 'data-ad-format="fluid"' e 'data-full-width-responsive="true"' 
    para melhor adaptação em pop-up, além de garantir o carregamento do script JS do Google.
    """
    # 🌟 CÓDIGO DO ANÚNCIO GOOGLE ADICIONADO AQUI 🌟
    ad_script = """
    <div id="ad-overlay" style="
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.95);
        z-index: 9999;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        color: white;
    ">
        <div style="text-align: center; max-width: 90%;">
            <h2 style="margin-bottom: 20px;">📢 Patrocinado</h2>
            
            <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4137659887074586"
                 crossorigin="anonymous"></script>
                 
            <ins class="adsbygoogle"
                 style="display:block; text-align:center;"
                 data-ad-client="ca-pub-4137659887074586"
                 data-ad-slot="1234567890" data-ad-format="fluid"
                 data-full-width-responsive="true"></ins>
            <script>
                 (adsbygoogle = window.adsbygoogle || []).push({});
            </script>
            
            <p id="countdown" style="font-size: 14px; color: #888; margin-top: 20px;">Fechando em <span id="timer">5</span> segundos...</p>
            <button id="closeBtn" style="
                background-color: #444;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                margin-top: 10px;
                display: none;
            ">Fechar Anúncio</button>
        </div>
    </div>
    
    <script>
        // Contador regressivo
        let timeLeft = 5;
        const timerElement = document.getElementById('timer');
        const overlay = document.getElementById('ad-overlay');
        const closeBtn = document.getElementById('closeBtn');
        
        const countdown = setInterval(() => {
            timeLeft--;
            timerElement.textContent = timeLeft;
            
            if (timeLeft <= 0) {
                clearInterval(countdown);
                closeBtn.style.display = 'inline-block';
            }
        }, 1000);
        
        // Botão de fechar
        closeBtn.addEventListener('click', () => {
            overlay.style.display = 'none';
        });
        
        // Permitir fechar clicando no fundo (após 3 segundos)
        setTimeout(() => {
            overlay.addEventListener('click', (e) => {
                if (e.target === overlay) {
                    overlay.style.display = 'none';
                }
            });
        }, 3000);
    </script>
    """
    
    st.components.v1.html(ad_script, height=600, scrolling=False)

def main():
    # Inicializar session state para controlar quando mostrar anúncio
    if 'show_ad' not in st.session_state:
        st.session_state.show_ad = False
    
    st.title("⚡ Sinais Opções Binárias - AI Dashboard")
    st.markdown("### Monitoramento de Reversão (RSI + Bollinger)")
    
    # Controles
    col_control1, col_control2 = st.columns([1, 4])
    with col_control1:
        interval = st.selectbox("Timeframe", ["1m", "5m", "15m"], index=1)
    with col_control2:
        # AQUI É O GATILHO: Quando o botão é clicado, st.session_state.show_ad é setado para True
        if st.button("🔄 Atualizar Sinais", use_container_width=True):
            st.session_state.show_ad = True
            st.rerun()
    
    # AQUI O ANÚNCIO É EXIBIDO
    if st.session_state.show_ad:
        show_interstitial_ad()
        st.session_state.show_ad = False  # Resetar para próxima vez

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
                # Buscar dados (restante do código intacto)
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
                prev_close = df.iloc[-2]['Close']
                
                # Obter sinal
                signal_text, signal_class = get_signal(latest, prev_close)
                
                # Formatação de cores para variação de preço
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
