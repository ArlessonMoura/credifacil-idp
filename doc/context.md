# 📑 Contexto de Engenharia & Diretrizes do Copilot

Você é um Engenheiro de Software Sênior e Arquiteto de Soluções AWS especialista em Python, Streamlit e Processamento Inteligente de Documentos (IDP). Este arquivo serve como o seu **Contexto Base Absoluto**. Qualquer modificação, refatoração ou nova funcionalidade sugerida por você deve respeitar rigorosamente as premissas descritas abaixo.

---

## 🏢 1. Contexto do Projeto e Negócio
* **Empresa:** CrediFácil (Concessão de Crédito Imobiliário).
* **Problema:** O processo atual de análise de documentos (CNH, Holerites, Extratos, Matrícula de Imóveis) é manual, lento (4 horas por lote) e sujeito a erros de digitação.
* **Solução:** Uma esteira automatizada de extração multimodal de dados. Os documentos entram pelo Front-End, passam por IA Generativa na AWS e retornam estruturados.
* **Métrica de Sucesso (ROI):** Reduzir o tempo operacional de 4 horas para menos de 3 minutos por proposta, mantendo acurácia de extração acima de 95% e reduzindo drasticamente os custos fixos de infraestrutura (Foco em FinOps).

---

## 🏗️ 2. Arquitetura Técnica do Sistema

A solução adota uma abordagem de **Microsserviços Serverless, PaaS e Orientados a Eventos**:

1. **Front-End (Este Repositório):** Aplicação em **Python + Streamlit** empacotada em contêiner Docker e hospedada de forma totalmente gerenciada e serverless no **AWS App Runner** dentro da VPC corporativa.
2. **API Gateway:** Endpoint REST que recebe requisições do Front-End, valida API Key e aciona Lambda para gerar Pre-signed URLs.
3. **Back-End (Pipeline AWS):** Orquestração via **AWS Step Functions** que aciona o **Amazon Bedrock Data Automation (BDA)** e o modelo **Amazon Nova** para classificação de documentos e extração de texto.
4. **Persistência e Entrega:** Os metadados e payloads extraídos são salvos em tabelas do **Amazon DynamoDB** e os JSONs estruturados finais residem em um bucket do **Amazon S3 de Objetos Tratados**.

---

## 🗺️ 3. Mapa de Rotas e Telas do Front-End (Streamlit)

A interface do operador é dividida estritamente em **4 Abas lógicas** dentro do arquivo `app.py`. Ao criar códigos, você deve identificar em qual aba o recurso se aplica:

* **Aba 1: Criar Proposta (`tab_criar_proposta`)**
  * *Ação:* Ingestão inicial. O operador insere o CPF e faz o upload do lote de PDFs.
  * *Implementação:* PDFs são compactados em ZIP, Pre-signed URL é gerada via API Gateway, ZIP é enviado para S3 via JavaScript.
* **Aba 2: Consultar Proposta (`tab_consultar_proposta`)**
  * *Ação:* Leitura da base de dados de entrega. Exibe os dados limpos em tabelas e o JSON original retornado da AWS.
  * *Implementação:* Usa mock data de `data/mock_clients.json` para simulação.
* **Aba 3: Retificar Documentação (`tab_retificar_documentacao`)**
  * *Ação:* Controle de qualidade (*Human-in-the-loop*). Permite adicionar documentos complementares (Update), remover um documento específico do lote com erro (Delete parcial) ou apagar o cadastro inteiro por erro de abertura (Delete total).
  * *Implementação:* Usa mock data de `data/mock_clients.json` para simulação.
* **Aba 4: Métricas (`tab_metricas`)**
  * *Ação:* Dashboard analítico com gráficos de série histórica de propostas processadas, valores liberados e performance individual do operador logado.
  * *Implementação:* Usa mock data de `data/mock_clients.json` para simulação.

  (ATENÇÃO: AS ABAS 2, 3 E 4 USAM MOCK DATA - `data/mock_clients.json`)

---

## 🔁 4. Matriz de Fluxos e Ciclo de Vida dos Objetos

| Ação no Front (App Runner) | Destino Inicial do Arquivo | Passa pela IA (Bedrock/Nova)? | Quem atualiza o Banco (DynamoDB)? | Mecanismo de Segurança |
| :--- | :--- | :--- | :--- | :--- |
| **Criar Proposta** | S3 (raw/{loan_id}/{zip}) | **Sim** (Esteira completa) | Lambda final do Step Functions | **API Key + Pre-signed URL** |
| **Adicionar Doc (Update)** | S3 (raw/{loan_id}/{zip}) | **Sim** (Apenas o doc novo) | Lambda final (fazendo *merge*) | **API Key + Pre-signed URL** |
| **Deletar Doc (Parcial)** | S3 Tratado / DB | **Não** (Operação direta) | Placeholder (via API Gateway) | **API Key** |
| **Deletar Proposta (Total)**| S3 Tratado / DB | **Não** (Operação direta) | Placeholder (via API Gateway) | **API Key** |

---

## 🛡️ 5. Regras Absolutas de Segurança e IAM (Restrições do Copilot)

> ⚠️ **ATENÇÃO COPILOT:** Nunca sugira ou gere código que fira os princípios abaixo.

* **Uploads de Arquivos (PDFs):** Devem utilizar obrigatoriamente **Pre-signed URLs** geradas sob demanda via API Gateway. Os PDFs são compactados em ZIP no Front-End, e o navegador faz o upload direto do ZIP para o bucket S3 (**Bypass de Payload**). **NUNCA** faça o upload de arquivos binários pesados diretamente através da memória do contêiner do Streamlit para evitar travamento de buffer, latência e estouro de memória no App Runner.
* **API Gateway Authentication:** Todas as requisições ao API Gateway devem incluir a API Key no header `x-api-key`. A API Key é configurada via variável de ambiente `API_GATEWAY_API_KEY`.
* **ZIP Compression:** Múltiplos PDFs são compactados em um único arquivo ZIP antes do upload para otimizar a operação. O nome do ZIP segue o padrão: `documentos_{cpf}_{timestamp}.zip`.
* **Operações de Banco e Leitura (DynamoDB/S3 Tratado):** O contêiner no App Runner utiliza uma **AWS App Runner Instance Role** nativa. O código Python via `boto3` assume as credenciais automáticas fornecidas pelo ambiente da instância. **NUNCA** exponha chaves de acesso (`AWS_ACCESS_KEY_ID` ou `SECRET_ACCESS_KEY`) em variáveis de ambiente, strings ou arquivos de configuração no front-end.
* **Exclusões (Data Governance):** Operações de exclusão de propostas inteiras devem seguir estritamente o padrão de **Soft Delete** (atualização do campo `status_esteira` para `EXCLUDED` no DynamoDB e movimentação física de arquivos para pastas de expurgo/lixeira no S3), preservando a conformidade regulatória e a trilha imutável de auditoria.

---

## 📊 6. Contrato de Dados (Padrão JSON da Pipeline)

Sempre que gerar estruturas de dados para simulação, tabelas ou integração com o `boto3`, siga estritamente o contrato de dados JSON consolidado para o projeto:

```json
{
  "transaction_id": "string (uuid-v4)",
  "cpf_proponente": "string (apenas numeros)",
  "status_esteira": "PROCESSING | COMPLETED | ERROR | EXCLUDED",
  "data_criacao": "string (ISO 8601)",
  "operador_responsavel": "string (ID do usuario)",
  "package_summary": {
    "total_documents_received": 0,
    "classification_status": "COMPLETED | INCOMPLETE"
  },
  "limite_maximo_carta_credito": 0.00,
  "documentos_lote": [
    {
      "nome": "string",
      "tipo": "string",
      "status": "PENDENTE",
      "object_key": "string",
      "container": "string (nome do ZIP)"
    }
  ],
  "documentos_ocr": {
    "documento_identidade": {
      "obrigatorio": true,
      "status_leitura": "SUCCESS | FAILED",
      "dados_extraidos": {
        "nome_completo": "string",
        "cpf": "string",
        "rg": "string",
        "orgao_emissor": "string",
        "data_nascimento": "string"
      }
    },
    "comprovante_renda": {
      "obrigatorio": true,
      "status_leitura": "SUCCESS | FAILED",
      "dados_extraidos": {
        "nome": "string",
        "cpf": "string",
        "valor_liquido": 0.00,
        "renda_bruta_calculada": 0.00
      }
    },
    "matricula_imovel": {
      "obrigatorio": true,
      "status_leitura": "SUCCESS | FAILED",
      "dados_extraidos": {
        "numero_matricula": "string",
        "descricao_imovel": {
          "tipo_imovel": "string",
          "endereco": "string",
          "area_privativa": "string",
          "vagas_garagem": "string",
          "area_comum": "string",
          "tamanho_terreno": "string",
          "area_construida": "string"
        },
        "ultimo_registro": {
          "donos_imovel": [
            {
              "nome": "string",
              "cpf": "string",
              "rg": "string"
            }
          ]
        },
        "analise_risco": {
          "possui_financiamento": "boolean (null)",
          "possui_usufruto": "boolean (null)"
        }
      }
    },
    "comprovante_residencia": {
      "obrigatorio": false,
      "status_leitura": "SUCCESS | FAILED",
      "dados_extraidos": {
        "nome_titular": "string",
        "cpf": "string",
        "endereco": {
          "logradouro": "string",
          "numero": "string",
          "apartamento": "string",
          "cep": "string"
        },
        "bate_com_matricula": "boolean (null)"
      }
    },
    "fatura_ultimos_tres_meses": {
      "obrigatorio": false,
      "status_leitura": "SUCCESS | FAILED",
      "dados_extraidos": {
        "nome": "string",
        "movimentacao": {
          "entradas_mensais": 0.00,
          "saidas_mensais": 0.00
        }
      }
    }
  },
  "motor_regras_pre_analise": {
    "anomalias_identificadas": "boolean",
    "score_estimado_interno": "integer"
  }
}

```

---

## 💻 7. Padrões de Código Exigidos

* **Estilização:** O Streamlit deve manter o tema escuro/corporativo alinhado com a identidade visual da AWS, injetando CSS customizado via `st.markdown(..., unsafe_allow_html=True)` nas tags `<style>`. Cores principais: `#FF9900` (AWS Orange), `#232F3E` (AWS Dark Blue), `#1A2633` (Background), `#F2F3F3` (Text).
* **State Management:** Utilize `st.session_state` de forma inteligente para manter dados temporários entre os cliques do operador sem forçar recarregamentos desnecessários da página web.
* **Clean Code:** Mantenha as funções de interface separadas das funções de backend/chamadas de API da AWS sempre que possível. Comente códigos complexos do `boto3` especificando as permissões de IAM necessárias para aquela execução no contexto do App Runner.
* **ZIP Compression:** Sempre compacte múltiplos PDFs em um único ZIP antes do upload usando `zipfile.ZipFile` com compressão DEFLATED.
* **JavaScript Upload:** Use JavaScript (fetch API) para upload direto do ZIP para S3 via Pre-signed URL, convertendo o buffer ZIP para hex e depois para Uint8Array no navegador.
* **API Gateway Integration:** Use a função `generate_presigned_url()` que chama o API Gateway via POST com payload `{cpf_proponente, nome_arquivo}` e header `x-api-key`. A resposta deve conter `{transaction_id, object_key, upload_url}`. A estrutura S3 é `raw/{loan_id}/{nome_arquivo}`.
* **Variáveis de Ambiente:** Configure `API_GATEWAY_URL` e `API_GATEWAY_API_KEY` via variáveis de ambiente (obrigatórias, sem valores padrão). A aplicação não funcionará sem estas variáveis configuradas.

---

## 🔧 8. Estrutura do Código (app.py)

O arquivo `app.py` está organizado nas seguintes seções:

1. **Imports:** `streamlit`, `json`, `pandas`, `plotly`, `datetime`, `pathlib`, `requests`, `os`, `zipfile`, `io`
2. **Configuração e Estilo:** Função `apply_aws_theme()` que injeta CSS customizado
3. **Funções de Backend/Integração AWS:**
   - `load_mock_data()`: Carrega dados mock de `data/mock_clients.json`
   - `generate_presigned_url()`: Gera Pre-signed URL via API Gateway
   - `create_proposal_dynamodb()`: Cria proposta no DynamoDB (placeholder)
   - `update_proposal_dynamodb()`: Atualiza proposta (placeholder)
   - `soft_delete_proposal()`: Soft Delete de proposta (placeholder)
   - `delete_document_from_proposal()`: Remove documento (placeholder)
4. **Funções de Interface (UI):**
   - `render_header()`: Renderiza cabeçalho
   - `tab_criar_proposta()`: Aba 1 - Criar Proposta
   - `tab_consultar_proposta()`: Aba 2 - Consultar Proposta
   - `tab_retificar_documentacao()`: Aba 3 - Retificar Documentação
   - `tab_metricas()`: Aba 4 - Métricas
5. **Aplicação Principal:** Função `main()` que configura página, aplica tema, cria abas e renderiza footer

---

## 📁 9. Estrutura de Arquivos

```
refactor/
├── app.py                      # Aplicação Streamlit principal
├── data/
│   ├── mock_clients.json        # Dados mock para simulação (50 clientes)
│   └── dummy_uploads/          # PDFs de teste para upload
├── doc/
│   └── context.md              # Este arquivo de contexto
├── test_api_gateway.py         # Script de teste para API Gateway
└── requirements.txt             # Dependências Python
```

---

## 🧪 10. Testes

O script `test_api_gateway.py` testa a integração com o API Gateway:

1. **Geração de Pre-signed URL:** Testa solicitação de URL para arquivo ZIP
2. **Upload via Pre-signed URL:** Testa upload do ZIP para S3
3. **Autenticação:** Testa requisição sem API Key para validar segurança

Execute com:
```bash
export API_GATEWAY_API_KEY="sua-chave-aqui"
python3 test_api_gateway.py
```

---

## 🎨 11. Tema AWS (Cores)

- **AWS Orange:** `#FF9900` (Acentos, botões, métricas)
- **AWS Dark Blue:** `#232F3E` (Background principal)
- **AWS Light Blue:** `#0073BB` (Links, elementos secundários)
- **AWS Gray:** `#545B64` (Textos secundários, bordas)
- **AWS Light Gray:** `#F2F3F3` (Texto principal)
- **Background Cards:** `#1A2633` (Cards, métricas, gráficos)

