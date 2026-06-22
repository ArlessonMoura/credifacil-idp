import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from pathlib import Path
import requests
import os
import zipfile
import io

# =============================================================================
# CONFIGURAÇÃO E ESTILO (AWS-THEMED DARK)
# =============================================================================

def apply_aws_theme():
    """Aplica o tema escuro corporativo alinhado com a identidade visual da AWS."""
    st.markdown("""
    <style>
    :root {
        --aws-orange: #FF9900;
        --aws-dark-blue: #232F3E;
        --aws-light-blue: #0073BB;
        --aws-gray: #545B64;
        --aws-light-gray: #F2F3F3;
    }
    
    .stApp {
        background-color: #232F3E;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #1A2633;
        color: #FF9900;
        border-radius: 4px 4px 0 0;
        padding: 10px 20px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #FF9900;
        color: #232F3E;
    }
    
    h1, h2, h3 {
        color: #FF9900 !important;
    }
    
    .stDataFrame {
        background-color: #1A2633;
        color: #F2F3F3;
    }
    
    .stMetric {
        background-color: #1A2633;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #FF9900;
    }
    
    .stMetric label {
        color: #545B64;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: #F2F3F3;
    }
    
    .stButton>button {
        background-color: #FF9900;
        color: #232F3E;
        border: none;
        border-radius: 4px;
        font-weight: 600;
        padding: 10px 20px;
    }
    
    .stButton>button:hover {
        background-color: #E88B00;
    }
    
    .stTextInput>div>div>input,
    .stSelectbox>div>div>select {
        background-color: #1A2633;
        color: #F2F3F3;
        border: 1px solid #545B64;
    }
    
    .stAlert {
        background-color: #1A2633;
        border-left: 4px solid #FF9900;
    }
    
    div[data-testid="stStatusWidget"] {
        background-color: #1A2633;
    }
    </style>
    """, unsafe_allow_html=True)


# =============================================================================
# FUNÇÕES DE BACKEND / INTEGRAÇÃO AWS
# =============================================================================

@st.cache_data
def load_mock_data():
    """Carrega os dados mock do arquivo JSON."""
    mock_file = Path("data/mock_clients.json")
    if mock_file.exists():
        with open(mock_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def generate_presigned_url(cpf_proponente, nome_arquivo):
    """
    Gera uma Pre-signed URL chamando a Lambda via API Gateway.
    
    NOTA: Esta função chama a API Gateway que aciona a Lambda para gerar
    a URL assinada. Os arquivos são organizados no S3 como: raw/{loan_id}/{nome_arquivo}
    
    Permissões IAM necessárias: Nenhuma (chamada HTTP pública via API Gateway)
    
    Args:
        cpf_proponente: CPF do proponente (apenas números)
        nome_arquivo: Nome do arquivo a ser feito upload
    
    Returns:
        dict com transaction_id, object_key e upload_url, ou None em caso de erro
    """
    api_gateway_url = os.environ.get('API_GATEWAY_URL')
    api_key = os.environ.get('API_GATEWAY_API_KEY')
    
    if not api_gateway_url:
        st.error("API_GATEWAY_URL não está configurada nas variáveis de ambiente.")
        return None
    
    if not api_key:
        st.error("API_GATEWAY_API_KEY não está configurada nas variáveis de ambiente.")
        return None
    
    payload = {
        "cpf_proponente": cpf_proponente,
        "nome_arquivo": nome_arquivo
    }
    
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['x-api-key'] = api_key
    
    try:
        response = requests.post(
            api_gateway_url,
            json=payload,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Erro ao gerar Pre-signed URL: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.error(f"Erro de conexão com API Gateway: {e}")
        return None


def create_proposal_dynamodb(cpf, documentos_lote, operador_id, transaction_id):
    """
    Cria uma nova proposta no DynamoDB via Lambda.
    
    NOTA: Em produção, esta função chama uma Lambda via API Gateway que
    aciona o Step Functions para orquestrar o pipeline de processamento
    (Bedrock Data Automation + Amazon Nova).
    
    Permissões IAM necessárias: Nenhuma (chamada HTTP via API Gateway)
    """
    # Placeholder para implementação real via API Gateway
    proposal_data = {
        "transaction_id": transaction_id,
        "cpf_proponente": cpf,
        "status_esteira": "PROCESSING",
        "data_criacao": datetime.now().isoformat(),
        "operador_responsavel": operador_id,
        "package_summary": {
            "total_documents_received": len(documentos_lote),
            "classification_status": "INCOMPLETE"
        },
        "documentos_lote": documentos_lote
    }
    
    return proposal_data


def update_proposal_dynamodb(transaction_id, update_data):
    """
    Atualiza uma proposta no DynamoDB (merge de dados) via Lambda.
    
    NOTA: Em produção, chama Lambda via API Gateway para atualizar o DynamoDB.
    
    Permissões IAM necessárias: Nenhuma (chamada HTTP via API Gateway)
    """
    # Placeholder para implementação real via API Gateway
    pass


def soft_delete_proposal(transaction_id):
    """
    Realiza Soft Delete de uma proposta (atualiza status_esteira para EXCLUDED) via Lambda.
    
    NOTA: Em produção, chama Lambda via API Gateway que atualiza o DynamoDB
    e move os arquivos fisicamente para pasta de expurgo no S3.
    
    Permissões IAM necessárias: Nenhuma (chamada HTTP via API Gateway)
    """
    # Placeholder para implementação real via API Gateway
    pass


def delete_document_from_proposal(transaction_id, document_name):
    """
    Remove um documento específico do lote (Delete parcial) via Lambda.
    
    NOTA: Em produção, chama Lambda via API Gateway que remove o registro
    do DynamoDB e o arquivo do S3 Tratado.
    
    Permissões IAM necessárias: Nenhuma (chamada HTTP via API Gateway)
    """
    # Placeholder para implementação real via API Gateway
    pass


# =============================================================================
# FUNÇÕES DE INTERFACE (UI)
# =============================================================================

def render_header():
    """Renderiza o cabeçalho da aplicação."""
    st.markdown("""
    <div style='text-align: center; padding: 20px;'>
        <h1 style='color: #FF9900;'>CrediFácil - Esteira de Análise de Documentos</h1>
        <p style='color: #F2F3F3;'>Sistema automatizado de extração multimodal de dados via AWS AI</p>
    </div>
    """, unsafe_allow_html=True)


def tab_criar_proposta():
    """Aba 1: Criar Proposta - Ingestão inicial de documentos."""
    st.header("Criar Nova Proposta")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        cpf_input = st.text_input(
            "CPF do Proponente",
            placeholder="Digite apenas os números (ex: 12345678900)",
            max_chars=11,
            key="cpf_input"
        )
        
        if cpf_input and not cpf_input.isdigit():
            st.error("O CPF deve conter apenas números.")
            return
    
    with col2:
        operador_id = st.text_input(
            "ID do Operador",
            value="#USR-0000",
            key="operador_id"
        )
    
    st.markdown("---")
    st.subheader("Upload de Documentos")
    st.info("Os arquivos serão compactados em um ZIP e enviados diretamente para o S3 via Pre-signed URL (bypass de payload no contêiner)")
    
    uploaded_files = st.file_uploader(
        "Selecione os documentos (PDF)",
        type=['pdf'],
        accept_multiple_files=True,
        key="pdf_uploader"
    )
    
    if uploaded_files:
        st.write(f"**{len(uploaded_files)} arquivo(s) selecionado(s):**")
        for file in uploaded_files:
            st.write(f"- {file.name}")
    
    col_submit, col_clear = st.columns([1, 1])
    
    with col_submit:
        if st.button("Iniciar Processamento", type="primary", use_container_width=True):
            if not cpf_input or len(cpf_input) != 11:
                st.error("Por favor, insira um CPF válido com 11 dígitos.")
            elif not uploaded_files:
                st.error("Por favor, selecione pelo menos um documento.")
            else:
                # Compacta todos os arquivos em um único ZIP
                with st.spinner("Compactando arquivos e gerando Pre-signed URL..."):
                    # Cria o ZIP em memória
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                        for file in uploaded_files:
                            zip_file.writestr(file.name, file.read())
                    zip_buffer.seek(0)
                    
                    # Nome do arquivo ZIP
                    zip_filename = f"documentos_{cpf_input}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
                    
                    # Gera uma única Pre-signed URL para o ZIP
                    result = generate_presigned_url(cpf_input, zip_filename)
                    
                    if result:
                        transaction_id = result["transaction_id"]
                        
                        # Cria a lista de documentos dentro do ZIP
                        documentos_lote = []
                        for file in uploaded_files:
                            documentos_lote.append({
                                "nome": file.name,
                                "tipo": "documento_identidade",  # Seria classificado pela IA
                                "status": "PENDENTE",
                                "object_key": result["object_key"],  # Mesmo object_key para todos (ZIP)
                                "container": zip_filename
                            })
                        
                        upload_urls = [{
                            "nome": zip_filename,
                            "upload_url": result["upload_url"],
                            "object_key": result["object_key"]
                        }]
                    else:
                        st.error("Erro ao gerar URL para o arquivo ZIP")
                        return
                
                # Exibe as informações do upload
                st.success(f"Arquivo ZIP '{zip_filename}' gerado com {len(uploaded_files)} documentos!")
                st.info(f"Transaction ID: {transaction_id}")
                st.info("O arquivo ZIP será enviado diretamente para o S3 via JavaScript (bypass de payload)")
                st.info(f"Estrutura no S3: raw/{transaction_id}/{zip_filename}")
                
                # Armazena no session_state para uso no JavaScript
                st.session_state.upload_urls = upload_urls
                st.session_state.uploaded_files = uploaded_files
                st.session_state.cpf_input = cpf_input
                st.session_state.operador_id = operador_id
                st.session_state.zip_buffer = zip_buffer.getvalue()
                st.session_state.zip_filename = zip_filename
                
                # Componente JavaScript para upload direto do ZIP
                st.markdown(f"""
                <div id="upload-status"></div>
                <script>
                const uploadUrl = """ + json.dumps(upload_urls[0]["upload_url"]) + """;
                const zipData = """ + json.dumps(zip_buffer.getvalue().hex()) + """;
                const zipFilename = """ + json.dumps(zip_filename) + """;
                
                async function uploadZip() {{
                    const statusDiv = document.getElementById('upload-status');
                    
                    try {{
                        // Converte hex string para bytes
                        const zipBytes = new Uint8Array(zipData.match(/.{{1,2}}/g).map(byte => parseInt(byte, 16)));
                        const zipBlob = new Blob([zipBytes], {{ type: 'application/zip' }});
                        
                        statusDiv.innerHTML = '<p style="color: #FF9900;">Enviando ZIP para o S3...</p>';
                        
                        const response = await fetch(uploadUrl, {{
                            method: 'PUT',
                            body: zipBlob,
                            headers: {{
                                'Content-Type': 'application/zip'
                            }}
                        }});
                        
                        if (response.ok) {{
                            statusDiv.innerHTML = '<p style="color: #00FF00;">ZIP enviado com sucesso para o S3!</p>';
                        }} else {{
                            statusDiv.innerHTML = '<p style="color: #FF0000;">Erro ao enviar ZIP para o S3. Status: ' + response.status + '</p>';
                        }}
                    }} catch (error) {{
                        statusDiv.innerHTML = '<p style="color: #FF0000;">Erro no upload: ' + error.message + '</p>';
                    }}
                }}
                
                // Chama a função automaticamente
                uploadZip();
                </script>
                """, unsafe_allow_html=True)
                
                # Cria a proposta no DynamoDB após gerar as URLs
                proposal = create_proposal_dynamodb(cpf_input, documentos_lote, operador_id, transaction_id)
                
                st.markdown("---")
                st.subheader("Resumo da Proposta")
                st.json(proposal)
                
                st.info("O pipeline AWS (Step Functions + Bedrock) iniciará o processamento automaticamente e extrairá os arquivos do ZIP.")
    
    with col_clear:
        if st.button("Limpar", use_container_width=True):
            st.session_state.cpf_input = ""
            st.session_state.pdf_uploader = None
            st.session_state.upload_urls = None
            st.rerun()


def tab_consultar_proposta():
    """Aba 2: Consultar Proposta - Exibe dados da base de entrega."""
    st.header("Consultar Proposta")
    
    mock_data = load_mock_data()
    
    if not mock_data:
        st.warning("Nenhum dado encontrado.")
        return
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.selectbox(
            "Filtrar por Status",
            ["Todos", "COMPLETED", "PROCESSING", "ERROR", "EXCLUDED"],
            key="status_filter"
        )
    
    with col2:
        cpf_filter = st.text_input(
            "Filtrar por CPF",
            placeholder="Digite o CPF...",
            key="cpf_filter"
        )
    
    with col3:
        transaction_filter = st.text_input(
            "Filtrar por Transaction ID",
            placeholder="tx-XXXX",
            key="transaction_filter"
        )
    
    # Aplica filtros
    filtered_data = mock_data.copy()
    
    if status_filter != "Todos":
        filtered_data = [d for d in filtered_data if d.get("status_esteira") == status_filter]
    
    if cpf_filter:
        filtered_data = [d for d in filtered_data if cpf_filter in d.get("cpf_proponente", "")]
    
    if transaction_filter:
        filtered_data = [d for d in filtered_data if transaction_filter in d.get("transaction_id", "")]
    
    st.write(f"**{len(filtered_data)} proposta(s) encontrada(s)**")
    
    if not filtered_data:
        st.info("Nenhuma proposta encontrada com os filtros selecionados.")
        return
    
    # Tabela resumida
    df_summary = pd.DataFrame([
        {
            "Transaction ID": d["transaction_id"],
            "CPF": d["cpf_proponente"],
            "Status": d["status_esteira"],
            "Data Criação": d["data_criacao"],
            "Operador": d["operador_responsavel"],
            "Docs Recebidos": d["package_summary"]["total_documents_received"],
            "Limite Crédito": f"R$ {d.get('limite_maximo_carta_credito', 0):,.2f}"
        }
        for d in filtered_data
    ])
    
    st.dataframe(df_summary, use_container_width=True, hide_index=True)
    
    # Detalhes expandidos
    st.markdown("---")
    st.subheader("Detalhes da Proposta")
    
    selected_transaction = st.selectbox(
        "Selecione uma proposta para ver detalhes",
        [d["transaction_id"] for d in filtered_data],
        key="selected_transaction"
    )
    
    if selected_transaction:
        proposal = next((d for d in filtered_data if d["transaction_id"] == selected_transaction), None)
        
        if proposal:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Status", proposal["status_esteira"])
            
            with col2:
                st.metric("Score Interno", proposal["motor_regras_pre_analise"]["score_estimado_interno"])
            
            with col3:
                st.metric("Anomalias", "Sim" if proposal["motor_regras_pre_analise"]["anomalias_identificadas"] else "Não")
            
            st.markdown("---")
            
            st.subheader("Documentos do Lote")
            docs_df = pd.DataFrame(proposal.get("documentos_lote", []))
            if not docs_df.empty:
                st.dataframe(docs_df, use_container_width=True, hide_index=True)
            
            st.subheader("Dados Extraídos (OCR)")
            
            with st.expander("Documento de Identidade", expanded=True):
                id_doc = proposal["documentos_ocr"].get("documento_identidade", {})
                if id_doc.get("status_leitura") == "SUCCESS":
                    st.json(id_doc["dados_extraidos"])
                else:
                    st.warning(f"Status: {id_doc.get('status_leitura', 'N/A')}")
            
            with st.expander("Comprovante de Renda"):
                income_doc = proposal["documentos_ocr"].get("comprovante_renda", {})
                if income_doc.get("status_leitura") == "SUCCESS":
                    st.json(income_doc["dados_extraidos"])
                else:
                    st.warning(f"Status: {income_doc.get('status_leitura', 'N/A')}")
            
            with st.expander("Matrícula do Imóvel"):
                property_doc = proposal["documentos_ocr"].get("matricula_imovel", {})
                if property_doc.get("status_leitura") == "SUCCESS":
                    st.json(property_doc["dados_extraidos"])
                else:
                    st.warning(f"Status: {property_doc.get('status_leitura', 'N/A')}")
            
            # JSON completo
            st.markdown("---")
            with st.expander("Ver JSON Completo"):
                st.json(proposal)


def tab_retificar_documentacao():
    """Aba 3: Retificar Documentação - Human-in-the-loop para controle de qualidade."""
    st.header("Retificar Documentação")
    st.info("Human-in-the-loop: Controle de qualidade e correções manuais")
    
    mock_data = load_mock_data()
    
    if not mock_data:
        st.warning("Nenhum dado encontrado.")
        return
    
    # Seleção da proposta
    transaction_options = [d["transaction_id"] for d in mock_data]
    selected_transaction = st.selectbox(
        "Selecione a proposta para retificar",
        transaction_options,
        key="retificar_transaction"
    )
    
    if selected_transaction:
        proposal = next((d for d in mock_data if d["transaction_id"] == selected_transaction), None)
        
        if proposal:
            # Informações da proposta
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Transaction ID", proposal["transaction_id"])
            
            with col2:
                st.metric("Status Atual", proposal["status_esteira"])
            
            with col3:
                st.metric("CPF", proposal["cpf_proponente"])
            
            st.markdown("---")
            
            # Ações disponíveis
            action = st.radio(
                "Selecione a ação desejada:",
                ["Adicionar Documento (Update)", "Remover Documento (Delete Parcial)", "Excluir Proposta (Delete Total)"],
                key="retificar_action"
            )
            
            if action == "Adicionar Documento (Update)":
                st.subheader("Adicionar Documento Complementar")
                
                new_file = st.file_uploader(
                    "Selecione o novo documento (PDF)",
                    type=['pdf'],
                    key="new_doc_upload"
                )
                
                doc_type = st.selectbox(
                    "Tipo do documento",
                    ["documento_identidade", "comprovante_renda", "matricula_imovel", 
                     "comprovante_residencia", "fatura_ultimos_tres_meses"],
                    key="new_doc_type"
                )
                
                if st.button("Adicionar Documento", type="primary"):
                    if new_file and doc_type:
                        st.success(f"Documento '{new_file.name}' adicionado ao lote!")
                        st.info("O arquivo será enviado via Pre-signed URL e processado pelo pipeline AWS.")
                        st.info("O Lambda fará o merge dos dados no DynamoDB.")
                    else:
                        st.error("Por favor, selecione um arquivo e o tipo do documento.")
            
            elif action == "Remover Documento (Delete Parcial)":
                st.subheader("Remover Documento Específico")
                
                docs_lote = proposal.get("documentos_lote", [])
                if docs_lote:
                    doc_to_remove = st.selectbox(
                        "Selecione o documento para remover",
                        [f"{d['nome']} ({d['tipo']}) - {d['status']}" for d in docs_lote],
                        key="doc_to_remove"
                    )
                    
                    if st.button("Remover Documento", type="primary"):
                        st.warning(f"Documento '{doc_to_remove}' será removido do lote.")
                        st.info("O arquivo será removido do S3 Tratado e o registro atualizado no DynamoDB.")
                        st.success("Documento removido com sucesso!")
                else:
                    st.info("Nenhum documento no lote para remover.")
            
            elif action == "Excluir Proposta (Delete Total)":
                st.subheader("Excluir Proposta Completa")
                
                st.error("ATENÇÃO: Esta ação é irreversível!")
                st.warning("Esta ação realizará um Soft Delete:")
                st.markdown("""
                - O status_esteira será atualizado para 'EXCLUDED' no DynamoDB
                - Os arquivos serão movidos para pasta de expurgo/lixeira no S3
                - A trilha de auditoria será preservada para conformidade regulatória
                """)
                
                confirm_cpf = st.text_input(
                    "Confirme digitando o CPF da proposta:",
                    placeholder="Digite o CPF para confirmar...",
                    key="confirm_cpf"
                )
                
                if st.button("Confirmar Exclusão Total", type="primary"):
                    if confirm_cpf == proposal["cpf_proponente"]:
                        st.success(f"Proposta {proposal['transaction_id']} excluída com sucesso (Soft Delete)!")
                        st.info("Arquivos movidos para pasta de expurgo no S3.")
                        st.info("Status atualizado para EXCLUDED no DynamoDB.")
                    else:
                        st.error("CPF não confere. Exclusão cancelada.")


def tab_metricas():
    """Aba 4: Métricas - Dashboard analítico com gráficos."""
    st.header("Métricas e Analytics")
    
    mock_data = load_mock_data()
    
    if not mock_data:
        st.warning("Nenhum dado encontrado para análise.")
        return
    
    # KPIs principais
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_propostas = len(mock_data)
    completed = len([d for d in mock_data if d["status_esteira"] == "COMPLETED"])
    processing = len([d for d in mock_data if d["status_esteira"] == "PROCESSING"])
    error = len([d for d in mock_data if d["status_esteira"] == "ERROR"])
    excluded = len([d for d in mock_data if d["status_esteira"] == "EXCLUDED"])
    
    with col1:
        st.metric("Total Propostas", total_propostas)
    
    with col2:
        st.metric("Concluídas", completed, delta=f"{(completed/total_propostas)*100:.1f}%")
    
    with col3:
        st.metric("Em Processamento", processing)
    
    with col4:
        st.metric("Com Erro", error)
    
    with col5:
        st.metric("Excluídas", excluded)
    
    st.markdown("---")
    
    # Gráfico de status
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribuição por Status")
        status_counts = pd.DataFrame([
            {"Status": d["status_esteira"], "Count": 1}
            for d in mock_data
        ]).groupby("Status").count().reset_index()
        
        fig_status = px.pie(
            status_counts,
            values="Count",
            names="Status",
            color_discrete_map={
                "COMPLETED": "#00FF00",
                "PROCESSING": "#FF9900",
                "ERROR": "#FF0000",
                "EXCLUDED": "#808080"
            },
            hole=0.4
        )
        fig_status.update_traces(textposition='inside', textinfo='percent+label')
        fig_status.update_layout(
            paper_bgcolor="#1A2633",
            font=dict(color="#F2F3F3"),
            showlegend=True
        )
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col2:
        st.subheader("Limite de Crédito por Proposta")
        credit_limits = pd.DataFrame([
            {
                "Transaction ID": d["transaction_id"][:10],
                "Limite Crédito": d.get("limite_maximo_carta_credito", 0),
                "Status": d["status_esteira"]
            }
            for d in mock_data
        ])
        
        fig_credit = px.bar(
            credit_limits,
            x="Transaction ID",
            y="Limite Crédito",
            color="Status",
            color_discrete_map={
                "COMPLETED": "#00FF00",
                "PROCESSING": "#FF9900",
                "ERROR": "#FF0000",
                "EXCLUDED": "#808080"
            },
            title="Limite Máximo de Carta de Crédito"
        )
        fig_credit.update_layout(
            paper_bgcolor="#1A2633",
            plot_bgcolor="#232F3E",
            font=dict(color="#F2F3F3"),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#545B64")
        )
        st.plotly_chart(fig_credit, use_container_width=True)
    
    st.markdown("---")
    
    # Gráfico temporal
    st.subheader("Série Histórica de Propostas")
    
    timeline_data = pd.DataFrame([
        {
            "Data": datetime.fromisoformat(d["data_criacao"].replace('T', ' ')).strftime('%Y-%m-%d'),
            "Propostas": 1,
            "Status": d["status_esteira"]
        }
        for d in mock_data
    ]).groupby("Data").count().reset_index()
    
    fig_timeline = px.line(
        timeline_data,
        x="Data",
        y="Propostas",
        markers=True,
        title="Propostas por Dia"
    )
    fig_timeline.update_layout(
        paper_bgcolor="#1A2633",
        plot_bgcolor="#232F3E",
        font=dict(color="#F2F3F3"),
        xaxis=dict(gridcolor="#545B64"),
        yaxis=dict(gridcolor="#545B64")
    )
    fig_timeline.update_traces(line=dict(color="#FF9900", width=3))
    st.plotly_chart(fig_timeline, use_container_width=True)
    
    st.markdown("---")
    
    # Performance por operador
    st.subheader("Performance por Operador")
    
    operator_data = pd.DataFrame([
        {
            "Operador": d["operador_responsavel"],
            "Propostas": 1,
            "Status": d["status_esteira"]
        }
        for d in mock_data
    ]).groupby(["Operador", "Status"]).count().reset_index()
    
    fig_operator = px.bar(
        operator_data,
        x="Operador",
        y="Propostas",
        color="Status",
        barmode="group",
        color_discrete_map={
            "COMPLETED": "#00FF00",
            "PROCESSING": "#FF9900",
            "ERROR": "#FF0000",
            "EXCLUDED": "#808080"
        },
        title="Propostas Processadas por Operador"
    )
    fig_operator.update_layout(
        paper_bgcolor="#1A2633",
        plot_bgcolor="#232F3E",
        font=dict(color="#F2F3F3"),
        xaxis=dict(gridcolor="#545B64"),
        yaxis=dict(gridcolor="#545B64")
    )
    st.plotly_chart(fig_operator, use_container_width=True)
    
    # Score médio
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Score Interno Médio")
        scores = [d["motor_regras_pre_analise"]["score_estimado_interno"] for d in mock_data]
        avg_score = sum(scores) / len(scores)
        
        fig_score = go.Figure(go.Indicator(
            mode="gauge+number",
            value=avg_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Score Médio"},
            gauge={
                'axis': {'range': [0, 1000]},
                'bar': {'color': "#FF9900"},
                'steps': [
                    {'range': [0, 400], 'color': "#FF0000"},
                    {'range': [400, 700], 'color': "#FF9900"},
                    {'range': [700, 1000], 'color': "#00FF00"}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 700
                }
            }
        ))
        fig_score.update_layout(
            paper_bgcolor="#1A2633",
            font=dict(color="#F2F3F3")
        )
        st.plotly_chart(fig_score, use_container_width=True)
    
    with col2:
        st.subheader("Anomalias Identificadas")
        anomalias = sum([1 for d in mock_data if d["motor_regras_pre_analise"]["anomalias_identificadas"]])
        
        fig_anomalias = go.Figure(go.Indicator(
            mode="number+gauge",
            value=anomalias,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Propostas com Anomalias"},
            gauge={
                'axis': {'range': [None, len(mock_data)]},
                'bar': {'color': "#FF0000"},
                'steps': [
                    {'range': [0, len(mock_data)], 'color': "#1A2633"}
                ]
            }
        ))
        fig_anomalias.update_layout(
            paper_bgcolor="#1A2633",
            font=dict(color="#F2F3F3")
        )
        st.plotly_chart(fig_anomalias, use_container_width=True)


# =============================================================================
# APLICAÇÃO PRINCIPAL
# =============================================================================

def main():
    """Função principal da aplicação Streamlit."""
    
    # Configuração da página
    st.set_page_config(
        page_title="CrediFácil - Esteira de Análise",
        page_icon="�️",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Aplica tema AWS
    apply_aws_theme()
    
    # Renderiza cabeçalho
    render_header()
    
    # Inicializa session_state
    if "current_tab" not in st.session_state:
        st.session_state.current_tab = "Criar Proposta"
    
    # Cria as abas
    tab1, tab2, tab3, tab4 = st.tabs([
        "Criar Proposta",
        "Consultar Proposta",
        "Retificar Documentação",
        "Métricas"
    ])
    
    with tab1:
        tab_criar_proposta()
    
    with tab2:
        tab_consultar_proposta()
    
    with tab3:
        tab_retificar_documentacao()
    
    with tab4:
        tab_metricas()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 20px; color: #545B64;'>
        <p>CrediFácil - Powered by AWS AI Services</p>
        <p>Amazon Bedrock Data Automation • Amazon Nova • Step Functions • DynamoDB • S3</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
