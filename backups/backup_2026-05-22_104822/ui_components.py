import streamlit as st
import pandas as pd
from datetime import date, datetime
from config import CORES
from chamados import (
    reabrir_chamado, 
    registrar_chegada_peca, 
    atualizar_assistencia,
    registrar_entrega_suporte
)

# ==========================================
# COMPONENTES DE INTERFACE
# ==========================================

def get_badge_status(status):
    """Retorna o HTML do badge de status com base no status"""
    c = CORES
    
    if "Devolvido" in status:
        icone = "🏁"
        cor = c['status_devolvido']
        texto = "DEVOLVIDO"
    elif "Pronto" in status:
        icone = "✅"
        cor = c['status_pronto']
        texto = "PRONTO"
    elif "Estoque" in status:
        icone = "📦"
        cor = c['status_estoque']
        texto = "AGUARDANDO PEÇA"
    else:
        icone = "🛠️"
        cor = c['status_bancada']
        texto = "NA BANCADA"
    
    badge = f"""
    {icone} <span style='background:{cor}; color:{"black" if cor == c["status_estoque"] else "white"}; 
    padding:3px 10px; border-radius:12px; font-size:11px;'>{texto}</span>
    """
    return badge

def renderizar_acoes_do_cartao(row, perfil_usuario):
    """Renderiza o card de um chamado com todas as ações possíveis"""
    
    # Badge de status
    status = row['status_global']
    st.markdown(f"**Status:** {get_badge_status(status)}", unsafe_allow_html=True)
    
    # Defeito relatado
    st.markdown("**🚨 Defeito Relatado / Motivo:**")
    defeito = row.get('defeito_relatado')
    if defeito:
        st.write(defeito)
    else:
        st.write("*Nenhum defeito informado.*")
    
    st.markdown("---")
    
    # Informações principais em colunas
    c1, c2 = st.columns(2)
    with c1:
        st.write(f"**Técnico Suporte:** {row['tecnico_suporte']}")
        st.write(f"**Unidade:** {row['unidade']} / {row['setor']} ({row['empresa']})")
        st.write(f"**Retirado em:** {row['data_chamado']}")
    with c2:
        os_manut = row.get('os_manutencao')
        st.write(f"**O.S. Manutenção:** {os_manut if os_manut else '-'}")
        
        os_entrega = row.get('os_entrega')
        data_entrega = row.get('data_entrega')
        if os_entrega and data_entrega:
            st.write(f"**Entrega Final:** OS {os_entrega} em {data_entrega}")
    
    st.markdown("---")
    
    # Histórico de relatos
    st.markdown("**📋 Histórico de Relatos (Assistência):**")
    relato = row.get('relato_assistencia')
    if relato:
        st.info(relato)
    else:
        st.write("*Nenhum relato técnico registrado ainda.*")
    
    st.markdown("---")
    
    # === AÇÕES PARA PERFIL ASSISTÊNCIA/ADMIN ===
    if perfil_usuario in ["Assistência", "Admin"]:
        
        sub_status = row.get('sub_status_assist')
        
        # Se já está concluído, mostrar botão de reabrir
        if sub_status == 'Concluído':
            if st.button("🔄 Reabrir este Chamado", key=f"reabrir_{row['id']}"):
                reabrir_chamado(row['id'])
                st.rerun()
        else:
            # Se está aguardando peça
            if sub_status == 'Aguardando Peça':
                st.warning("⚠️ Equipamento aguardando peça no estoque.")
                if st.button("📦 A Peça Chegou! Voltar para Bancada", type="primary", key=f"chegou_{row['id']}"):
                    registrar_chegada_peca(row['id'])
                    st.rerun()
            
            # Formulário de atualização
            with st.form(key=f"form_ass_{row['id']}", clear_on_submit=True):
                st.markdown("**✏️ Atualizar Chamado**")
                
                c_m1, c_m2 = st.columns([1, 2])
                
                # Data de início do serviço
                data_manut = row.get('data_manutencao')
                if pd.notna(data_manut) and str(data_manut).strip():
                    try:
                        dt_ini = datetime.strptime(str(data_manut), '%Y-%m-%d').date()
                    except:
                        dt_ini = date.today()
                else:
                    dt_ini = date.today()
                
                dt_m = c_m1.date_input("Início do Serviço", value=dt_ini, key=f"dt_ini_{row['id']}")
                
                # OS interna
                os_manut = row.get('os_manutencao')
                os_m = c_m2.text_input(
                    "OS Interna", 
                    value=os_manut if os_manut else f"AST-{row['os_retirada']}", 
                    key=f"os_m_{row['id']}"
                )
                
                # Novo relato
                novo_relato = st.text_area(
                    "Nova Observação (Deixe em branco se não houver):", 
                    key=f"novo_relato_{row['id']}"
                )
                
                # Decisão
                decisao = st.radio(
                    "Status do Reparo:",
                    ["Ainda trabalhando (Salvar Relato)", "Sim (Fechar Chamado)", "Não (Solicitar Peça)"],
                    horizontal=True,
                    key=f"decisao_{row['id']}"
                )
                
                if st.form_submit_button("Salvar Modificações"):
                    peca = row.get('peca_solicitada', 'Não')
                    relato_antigo = row.get('relato_assistencia', '')
                    atualizar_assistencia(
                        row['id'], os_m, dt_m, novo_relato, decisao, 
                        peca, relato_antigo, st.session_state.usuario
                    )
                    st.rerun()

    # === AÇÕES PARA PERFIL SUPORTE/ADMIN (Entrega) ===
    if perfil_usuario in ["Suporte", "Admin"] and status == 'Pronto para Devolução (Suporte)':
        with st.form(key=f"form_sup_{row['id']}"):
            st.markdown("**📤 Registrar Entrega**")
            
            ce1, ce2 = st.columns(2)
            os_e = ce1.text_input("O.S. de Entrega", key=f"os_e_{row['id']}")
            dt_e = ce2.date_input("Data de Entrega", date.today(), key=f"dt_e_{row['id']}")
            
            if st.form_submit_button("Finalizar Ciclo"):
                if os_e:
                    registrar_entrega_suporte(row['id'], os_e, dt_e)
                    st.rerun()
                else:
                    st.error("Digite a O.S. de Entrega.")