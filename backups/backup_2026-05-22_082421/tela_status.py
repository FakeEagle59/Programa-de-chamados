import streamlit as st
import pandas as pd
from datetime import date
from database import get_db_chamados
from config import CORES

def get_badge_html(status):
    """Gera o selo de status sendo flexível com o texto"""
    c = CORES
    status_str = str(status)
    
    if "Aguardando Recebimento" in status_str:
        icone, cor, texto = "📥", c['status_aguardando'], "FILA"
    elif "Devolvido" in status_str:
        icone, cor, texto = "🏁", c['status_devolvido'], "FINALIZADO"
    elif "Pronto" in status_str:
        icone, cor, texto = "✅", c['status_pronto'], "PRONTO"
    elif "Estoque" in status_str:
        icone, cor, texto = "📦", c['status_estoque'], "PEÇA"
    else:
        icone, cor, texto = "🛠️", c['status_bancada'], "BANCADA"
    
    return f"<span style='background:{cor};color:white;padding:4px 12px;border-radius:20px;font-size:11px;font-weight:bold;white-space:nowrap;'>{icone} {texto}</span>"

def tela_status():
    st.title("📊 Monitor de Status Geral")
    
    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas ORDER BY id DESC", conn)

    if df.empty:
        st.info("Nenhum registro encontrado.")
        return

    # --- ÁREA DE FILTROS ---
    with st.expander("🔍 Filtros de Busca", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            busca_os = st.text_input("Nº O.S. Retirada:", placeholder="Pesquisar...")
            e_list = ["Todos"] + sorted(df['equipamento'].unique().tolist())
            f_equip = st.selectbox("Equipamento:", e_list)
        with c2:
            u_list = ["Todas"] + sorted(df['unidade'].unique().tolist())
            f_und = st.selectbox("Unidade:", u_list)
            df['dt'] = pd.to_datetime(df['data_chamado']).dt.date
            # Validação para evitar erro se não houver datas válidas
            data_min = df['dt'].min() if not df['dt'].isna().all() else date.today()
            data_max = df['dt'].max() if not df['dt'].isna().all() else date.today()
            f_data = st.date_input("Período de Retirada:", value=(data_min, data_max))
        with c3:
            t_list = ["Todos"] + sorted(df['tecnico_suporte'].unique().tolist())
            f_tec = st.selectbox("Técnico Retirada:", t_list)
            s_list = ["Todos"] + sorted(df['status_global'].unique().tolist())
            f_status = st.selectbox("Situação Atual:", s_list)

    # Lógica de Filtragem
    df_f = df.copy()
    if busca_os: df_f = df_f[df_f['os_retirada'].astype(str).str.contains(busca_os)]
    if f_equip != "Todos": df_f = df_f[df_f['equipamento'] == f_equip]
    if f_und != "Todas": df_f = df_f[df_f['unidade'] == f_und]
    if f_tec != "Todos": df_f = df_f[df_f['tecnico_suporte'] == f_tec]
    if f_status != "Todos": df_f = df_f[df_f['status_global'] == f_status]
    if isinstance(f_data, tuple) and len(f_data) == 2:
        df_f = df_f[(df_f['dt'] >= f_data[0]) & (df_f['dt'] <= f_data[1])]

    st.write(f"Exibindo **{len(df_f)}** equipamentos.")

    # --- LISTA ESTILIZADA ---
    for item in df_f.itertuples():
        badge = get_badge_html(item.status_global)
        
        # Lógica para mostrar INFO DE ENTREGA (Só aparece se estiver Devolvido)
        entrega_html = ""
        if "Devolvido" in str(item.status_global):
            # Verificamos se os campos existem (para evitar erro em registros antigos)
            os_ent = getattr(item, 'os_entrega', '-')
            dt_ent = getattr(item, 'data_entrega', '-')
            tec_ent = getattr(item, 'tecnico_entrega', '-')
            
            entrega_html = f"""
<div style="margin-top:10px; padding:10px; background-color:#21262d; border-radius:8px; border:1px dashed {CORES['borda_card']};">
<span style="color:{CORES['placeholder']}; font-size:11px; font-weight:bold;">🚚 INFORMAÇÕES DE ENTREGA FINAL</span><br>
<div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:10px; margin-top:5px; font-size:12px;">
<div><span style="color:{CORES['placeholder']};">O.S. Entrega:</span><br><b>{os_ent}</b></div>
<div><span style="color:{CORES['placeholder']};">Data Entrega:</span><br><b>{dt_ent}</b></div>
<div><span style="color:{CORES['placeholder']};">Entregue por:</span><br><b>{tec_ent}</b></div>
</div>
</div>"""
        
        list_item_html = f"""
<div style="border:1px solid {CORES['borda_card']}; border-radius:12px; padding:15px; background-color:{CORES['fundo_container']}; margin-bottom:12px; display:flex; flex-direction:column; gap:8px;">
<div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid {CORES['borda_container']}; padding-bottom:8px;">
<div>
<span style="color:{CORES['cor_primaria']}; font-weight:bold; font-size:16px;">O.S. {item.os_retirada}</span>
<span style="color:{CORES['placeholder']}; font-size:13px; margin-left:10px;">| {item.equipamento}</span>
</div>
{badge}
</div>
<div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:15px; font-size:13px; color:{CORES['texto_input']};">
<div><span style="color:{CORES['placeholder']};">📍 Unidade:</span><br><b>{item.unidade}</b></div>
<div><span style="color:{CORES['placeholder']};">🏢 Setor:</span><br><b>{item.setor}</b></div>
<div><span style="color:{CORES['placeholder']};">👤 Retirado por:</span><br><b>{item.tecnico_suporte}</b></div>
<div><span style="color:{CORES['placeholder']};">📅 Data Retirada:</span><br><b>{item.data_chamado}</b></div>
</div>
{entrega_html}
</div>"""
        st.markdown(list_item_html, unsafe_allow_html=True)