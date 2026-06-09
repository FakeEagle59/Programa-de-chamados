import streamlit as st
import pandas as pd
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

def exibir_tile_unidade(col, unidade, count):
    """Renderiza um tile/quadrado para unidade com botão clicável"""
    with col:
        tile_style = f"""
        <div style="
            background: linear-gradient(135deg, {CORES['cor_primaria']} 0%, {CORES['borda_card']} 100%);
            border: 3px solid {CORES['cor_primaria']};
            border-radius: 16px;
            padding: 30px 20px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            min-height: 160px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        ">
            <div style="font-size: 28px; margin-bottom: 15px;">🏢</div>
            <div style="color: white; font-weight: bold; font-size: 20px; margin-bottom: 8px;">{unidade}</div>
            <div style="color: rgba(255,255,255,0.9); font-size: 13px; background: rgba(0,0,0,0.2); padding: 5px 10px; border-radius: 8px; display: inline-block;">{count} O.S.</div>
        </div>
        """
        st.markdown(tile_style, unsafe_allow_html=True)
        
        if st.button(
            f"Abrir {unidade}",
            key=f"tile_unidade_{unidade}",
            use_container_width=True,
            help=f"Clique para explorar {unidade}"
        ):
            return True
    return False

def exibir_tile_setor(col, setor, count):
    """Renderiza um tile/quadrado para setor com botão clicável"""
    with col:
        tile_style = f"""
        <div style="
            background: linear-gradient(135deg, {CORES['status_pronto']} 0%, {CORES['borda_card']} 100%);
            border: 3px solid {CORES['status_pronto']};
            border-radius: 16px;
            padding: 30px 20px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            min-height: 160px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        ">
            <div style="font-size: 28px; margin-bottom: 15px;">📍</div>
            <div style="color: white; font-weight: bold; font-size: 20px; margin-bottom: 8px;">{setor}</div>
            <div style="color: rgba(255,255,255,0.9); font-size: 13px; background: rgba(0,0,0,0.2); padding: 5px 10px; border-radius: 8px; display: inline-block;">{count} O.S.</div>
        </div>
        """
        st.markdown(tile_style, unsafe_allow_html=True)
        
        if st.button(
            f"Abrir {setor}",
            key=f"tile_setor_{setor}",
            use_container_width=True,
            help=f"Clique para explorar {setor}"
        ):
            return True
    return False

def exibir_tile_os(col, os_num, equipamento, status, tecnico):
    """Renderiza um tile/quadrado para O.S. com expander"""
    badge = get_badge_html(status)
    with col:
        tile_style = f"""
        <div style="
            background: linear-gradient(135deg, {CORES['fundo_container']} 0%, {CORES['borda_card']} 100%);
            border: 2px solid {CORES['borda_card']};
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            min-height: 180px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            transition: all 0.3s ease;
        ">
            <div>
                <div style="font-size: 22px; margin-bottom: 10px;">📦</div>
                <div style="color: {CORES['cor_primaria']}; font-weight: bold; font-size: 18px; margin-bottom: 5px;">O.S. {os_num}</div>
                <div style="color: {CORES['texto_input']}; font-size: 12px; margin-bottom: 8px; word-break: break-word; min-height: 30px;">{equipamento}</div>
            </div>
            <div>
                <div style="font-size: 11px; color: {CORES['placeholder']}; margin-bottom: 8px;">👤 {tecnico}</div>
            </div>
        </div>
        """
        st.markdown(tile_style, unsafe_allow_html=True)
        
        # Botão para expandir detalhes
        if st.button("📖 Ver Detalhes", key=f"btn_detalhe_{os_num}", use_container_width=True):
            st.session_state[f"detalhe_os_{os_num}"] = not st.session_state.get(f"detalhe_os_{os_num}", False)
            st.rerun()
        
        # Mostrar detalhes se expandido
        if st.session_state.get(f"detalhe_os_{os_num}", False):
            st.divider()
            st.markdown(badge, unsafe_allow_html=True)
            return True
    return False

def tela_unidades():
    st.title("🏢 Explorador de Unidades")
    
    # Inicializar session_state para navegação
    if 'explorer_unidade' not in st.session_state:
        st.session_state.explorer_unidade = None
    if 'explorer_setor' not in st.session_state:
        st.session_state.explorer_setor = None
    
    with get_db_chamados() as conn:
        df = pd.read_sql_query("SELECT * FROM retiradas ORDER BY unidade, setor, id DESC", conn)

    if df.empty:
        st.info("Nenhum registro encontrado.")
        return

    # --- BREADCRUMB (Navegação) ---
    col_bread1, col_bread2, col_bread3 = st.columns([3, 1, 1])
    
    with col_bread1:
        breadcrumb = "🏠 Unidades"
        if st.session_state.explorer_unidade:
            breadcrumb += f" > 🏢 {st.session_state.explorer_unidade}"
        if st.session_state.explorer_setor:
            breadcrumb += f" > 📍 {st.session_state.explorer_setor}"
        st.markdown(f"**{breadcrumb}**", help="Navegação atual")
    
    with col_bread2:
        if st.session_state.explorer_setor:
            # Estamos no nível 3 (setores), voltar para nível 2 (unidades)
            if st.button("⬅️ Voltar para Setor", key="btn_voltar_os", use_container_width=True):
                st.session_state.explorer_setor = None
                st.rerun()
        elif st.session_state.explorer_unidade:
            # Estamos no nível 2 (unidades), voltar para nível 1 (unidades)
            if st.button("⬅️ Voltar para Unidades", key="btn_voltar_setor", use_container_width=True):
                st.session_state.explorer_unidade = None
                st.rerun()
    
    with col_bread3:
        if st.session_state.explorer_unidade or st.session_state.explorer_setor:
            # Sempre disponível quando não estamos no nível raiz
            if st.button("🏠 Início", key="btn_voltar_inicio", use_container_width=True):
                st.session_state.explorer_unidade = None
                st.session_state.explorer_setor = None
                st.rerun()

    st.divider()

    # --- NÍVEL 1: VISUALIZAÇÃO DE UNIDADES ---
    if not st.session_state.explorer_unidade:
        st.subheader("📂 Selecione uma Unidade")
        
        # Filtros
        col_filt1, col_filt2, col_filt3 = st.columns(3)
        with col_filt1:
            e_list = ["Todos"] + sorted(df['equipamento'].unique().tolist())
            f_equip = st.selectbox("💻 Equipamento:", e_list, key="filter_equip_unidades")
        with col_filt2:
            t_list = ["Todos"] + sorted(df['tecnico_suporte'].unique().tolist())
            f_tec = st.selectbox("👤 Técnico:", t_list, key="filter_tec_unidades")
        with col_filt3:
            s_list = ["Todos"] + sorted(df['status_global'].unique().tolist())
            f_status = st.selectbox("Status:", s_list, key="filter_status_unidades")

        # Aplicar filtros
        df_f = df.copy()
        if f_equip != "Todos": 
            df_f = df_f[df_f['equipamento'] == f_equip]
        if f_tec != "Todos": 
            df_f = df_f[df_f['tecnico_suporte'] == f_tec]
        if f_status != "Todos": 
            df_f = df_f[df_f['status_global'] == f_status]

        if df_f.empty:
            st.warning("Nenhum registro encontrado com os filtros.")
            return

        # Grid de Unidades
        unidades = sorted(df_f['unidade'].unique().tolist())
        cols = st.columns(4)
        
        for idx, unidade in enumerate(unidades):
            count = len(df_f[df_f['unidade'] == unidade])
            col = cols[idx % 4]
            
            if exibir_tile_unidade(col, unidade, count):
                st.session_state.explorer_unidade = unidade
                st.rerun()

    # --- NÍVEL 2: VISUALIZAÇÃO DE SETORES ---
    elif not st.session_state.explorer_setor:
        st.subheader(f"📂 Setores de {st.session_state.explorer_unidade}")
        
        df_unidade = df[df['unidade'] == st.session_state.explorer_unidade]
        
        # Filtros
        col_filt1, col_filt2, col_filt3 = st.columns(3)
        with col_filt1:
            e_list = ["Todos"] + sorted(df_unidade['equipamento'].unique().tolist())
            f_equip = st.selectbox("💻 Equipamento:", e_list, key="filter_equip_setores")
        with col_filt2:
            t_list = ["Todos"] + sorted(df_unidade['tecnico_suporte'].unique().tolist())
            f_tec = st.selectbox("👤 Técnico:", t_list, key="filter_tec_setores")
        with col_filt3:
            s_list = ["Todos"] + sorted(df_unidade['status_global'].unique().tolist())
            f_status = st.selectbox("Status:", s_list, key="filter_status_setores")

        # Aplicar filtros
        df_f = df_unidade.copy()
        if f_equip != "Todos": 
            df_f = df_f[df_f['equipamento'] == f_equip]
        if f_tec != "Todos": 
            df_f = df_f[df_f['tecnico_suporte'] == f_tec]
        if f_status != "Todos": 
            df_f = df_f[df_f['status_global'] == f_status]

        if df_f.empty:
            st.warning("Nenhum registro encontrado com os filtros.")
            return

        # Grid de Setores
        setores = sorted(df_f['setor'].unique().tolist())
        cols = st.columns(4)
        
        for idx, setor in enumerate(setores):
            count = len(df_f[df_f['setor'] == setor])
            col = cols[idx % 4]
            
            if exibir_tile_setor(col, setor, count):
                st.session_state.explorer_setor = setor
                st.rerun()

    # --- NÍVEL 3: VISUALIZAÇÃO DE O.S. ---
    else:
        st.subheader(f"📂 O.S. - {st.session_state.explorer_unidade} / {st.session_state.explorer_setor}")
        
        df_setor = df[
            (df['unidade'] == st.session_state.explorer_unidade) & 
            (df['setor'] == st.session_state.explorer_setor)
        ]

        # Filtros
        col_filt1, col_filt2, col_filt3 = st.columns(3)
        with col_filt1:
            e_list = ["Todos"] + sorted(df_setor['equipamento'].unique().tolist())
            f_equip = st.selectbox("💻 Equipamento:", e_list, key="filter_equip_os")
        with col_filt2:
            t_list = ["Todos"] + sorted(df_setor['tecnico_suporte'].unique().tolist())
            f_tec = st.selectbox("👤 Técnico:", t_list, key="filter_tec_os")
        with col_filt3:
            s_list = ["Todos"] + sorted(df_setor['status_global'].unique().tolist())
            f_status = st.selectbox("Status:", s_list, key="filter_status_os")

        # Aplicar filtros
        df_f = df_setor.copy()
        if f_equip != "Todos": 
            df_f = df_f[df_f['equipamento'] == f_equip]
        if f_tec != "Todos": 
            df_f = df_f[df_f['tecnico_suporte'] == f_tec]
        if f_status != "Todos": 
            df_f = df_f[df_f['status_global'] == f_status]

        if df_f.empty:
            st.warning("Nenhum registro encontrado com os filtros.")
            return

        # Paginação
        col_pag1, col_pag2, col_pag3 = st.columns([1, 1, 2])
        with col_pag1:
            itens_por_pagina = st.selectbox(
                "📄 Registros por página:",
                [12, 20, 50],
                index=0,
                key="paginacao_os"
            )
        
        total_paginas = (len(df_f) - 1) // itens_por_pagina + 1 if len(df_f) > 0 else 1
        with col_pag2:
            pagina_atual = st.number_input(
                "Página:",
                min_value=1,
                max_value=total_paginas,
                value=1,
                key="pagina_os"
            )
        with col_pag3:
            st.write(f"📊 **{len(df_f)}** O.S. | Página **{pagina_atual}** de **{total_paginas}**")
        
        # Calcular índices
        inicio = (pagina_atual - 1) * itens_por_pagina
        fim = inicio + itens_por_pagina
        df_pagina = df_f.iloc[inicio:fim]

        # Grid de O.S.
        cols = st.columns(4)
        for idx, item in enumerate(df_pagina.itertuples()):
            col = cols[idx % 4]
            
            if exibir_tile_os(col, item.os_retirada, item.equipamento, item.status_global, item.tecnico_suporte):
                # Mostrar detalhes quando expandido
                st.markdown("---")
                col_det1, col_det2 = st.columns(2)
                with col_det1:
                    st.write(f"**Equipamento:** {item.equipamento}")
                    st.write(f"**Unidade:** {item.unidade}")
                    st.write(f"**Setor:** {item.setor}")
                with col_det2:
                    st.write(f"**Retirado por:** {item.tecnico_suporte}")
                    st.write(f"**Data Retirada:** {item.data_chamado}")
                
                # Entrega (se aplicável)
                if "Devolvido" in str(item.status_global):
                    st.markdown("**🚚 INFORMAÇÕES DE ENTREGA**")
                    os_ent = getattr(item, 'os_entrega', '-')
                    dt_ent = getattr(item, 'data_entrega', '-')
                    tec_ent = getattr(item, 'tecnico_entrega', '-')
                    
                    col_ent1, col_ent2, col_ent3 = st.columns(3)
                    with col_ent1:
                        st.write(f"**O.S. Entrega:** {os_ent}")
                    with col_ent2:
                        st.write(f"**Data:** {dt_ent}")
                    with col_ent3:
                        st.write(f"**Entregue por:** {tec_ent}")

    # Estilos customizados para melhorar visualização
    st.markdown("""
    <style>
        /* Melhorar aparência dos botões */
        .stButton > button {
            border-radius: 8px;
            font-weight: bold;
            transition: all 0.3s ease;
            min-height: 45px;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        }
        
        /* Melhorar containers */
        [data-testid="stContainer"] {
            border-radius: 12px;
        }
        
        /* Adicionar sombra aos expanders */
        [data-testid="stExpander"] {
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
    </style>
    """, unsafe_allow_html=True)

