# API PIX - Sistema de Pagamentos

## 📋 Visão Geral

Esta API PIX permite integrar pagamentos instantâneos em sua aplicação, oferecendo funcionalidades para:
- Criar depósitos PIX com geração automática de QR Code
- Consultar status de transações em tempo real
- Receber notificações de pagamento via webhook
- Gerenciar transações de forma segura

## 🚀 Instalação e Configuração

### Pré-requisitos
- Python 3.11+
- pip (gerenciador de pacotes Python)

### Instalação

1. **Clone ou extraia o projeto:**
```bash
cd pix-api
```

2. **Ative o ambiente virtual:**
```bash
source venv/bin/activate
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure suas credenciais:**
Edite o arquivo `src/routes/pix.py` e substitua as credenciais:
```python
client_id = "SEU_CLIENT_ID"
client_secret = "SEU_CLIENT_SECRET"
```

5. **Execute a aplicação:**
```bash
python src/main.py
```

A API estará disponível em: `http://localhost:5000`

## 🔗 Endpoints da API

### 1. Criar Depósito PIX

**Endpoint:** `POST /api/pix/deposit`

**Descrição:** Cria um novo depósito PIX e retorna QR Code e chave PIX.

**Parâmetros de Entrada:**
```json
{
  "amount": "10.50",
  "description": "Descrição do depósito"
}
```

**Resposta de Sucesso (201):**
```json
{
  "success": true,
  "data": {
    "qr_code_url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
    "pix_code": "00020126580014br.gov.bcb.pix...",
    "transaction_id": "txn_123456789",
    "amount": "10.50",
    "description": "Descrição do depósito",
    "status": "PENDENTE"
  }
}
```

**Exemplo cURL:**
```bash
curl -X POST http://localhost:5000/api/pix/deposit \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "25.50",
    "description": "Depósito para conta"
  }'
```

### 2. Consultar Status da Transação

**Endpoint:** `GET /api/pix/status/{transaction_id}`

**Descrição:** Consulta o status atual de uma transação PIX.

**Resposta de Sucesso (200):**
```json
{
  "success": true,
  "data": {
    "transaction_id": "txn_123456789",
    "status": "PAGO"
  }
}
```

**Exemplo cURL:**
```bash
curl -X GET http://localhost:5000/api/pix/status/txn_123456789
```

### 3. Webhook de Notificação

**Endpoint:** `POST /api/pix/callback`

**Descrição:** Recebe notificações de mudança de status de pagamento.

**Parâmetros de Entrada:**
```json
{
  "transaction_id": "txn_123456789",
  "status": "COMPLETED"
}
```

**Resposta de Sucesso (200):**
```json
{
  "success": true,
  "message": "Callback recebido com sucesso!"
}
```

**Exemplo cURL:**
```bash
curl -X POST http://localhost:5000/api/pix/callback \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_123456789",
    "status": "COMPLETED"
  }'
```

### 4. Listar Transações

**Endpoint:** `GET /api/pix/transactions`

**Descrição:** Lista todas as transações registradas no sistema.

**Resposta de Sucesso (200):**
```json
{
  "success": true,
  "data": [
    {
      "transaction_id": "txn_123456789",
      "status": "PAGO"
    }
  ]
}
```

**Exemplo cURL:**
```bash
curl -X GET http://localhost:5000/api/pix/transactions
```

## 🧪 API Mock para Testes

Para facilitar o desenvolvimento e testes, incluímos uma versão mock da API que não depende de credenciais externas:

### Endpoints Mock:
- `POST /api/pix-mock/deposit` - Criar depósito (mock)
- `GET /api/pix-mock/status/{id}` - Consultar status (mock)
- `POST /api/pix-mock/callback` - Webhook (mock)
- `GET /api/pix-mock/transactions` - Listar transações (mock)

### Exemplo de Teste Completo:

```bash
# 1. Criar depósito
RESPONSE=$(curl -s -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "25.50", "description": "Teste"}')

# 2. Extrair transaction_id
TRANSACTION_ID=$(echo $RESPONSE | jq -r '.data.transaction_id')

# 3. Consultar status
curl -X GET http://localhost:5000/api/pix-mock/status/$TRANSACTION_ID

# 4. Simular pagamento
curl -X POST http://localhost:5000/api/pix-mock/callback \
  -H "Content-Type: application/json" \
  -d "{\"transaction_id\": \"$TRANSACTION_ID\", \"status\": \"COMPLETED\"}"

# 5. Verificar status final
curl -X GET http://localhost:5000/api/pix-mock/status/$TRANSACTION_ID
```

## 📊 Status de Transações

| Status | Descrição |
|--------|-----------|
| `PENDENTE` | Transação criada, aguardando pagamento |
| `PAGO` | Pagamento confirmado e processado |
| `CANCELLED` | Transação cancelada |
| `FAILED` | Falha no processamento |

## ⚠️ Códigos de Erro

| Código | Descrição |
|--------|-----------|
| 400 | Dados inválidos ou ausentes |
| 404 | Transação não encontrada |
| 500 | Erro interno do servidor |

## 🔐 Segurança

### Autenticação
A API utiliza autenticação via token Bearer obtido através das credenciais `client_id` e `client_secret`.

### CORS
A API está configurada para aceitar requisições de qualquer origem (CORS habilitado).

### Webhook Security
Para produção, recomenda-se implementar:
- Verificação de assinatura HMAC
- Whitelist de IPs
- Rate limiting

## 🌐 Como o Gateway se Comunica

### Fluxo de Comunicação:

1. **Criação do Depósito:**
   ```
   Sua Aplicação → API PIX → Gateway de Pagamento
   ```
   - Sua aplicação envia dados do depósito
   - API PIX autentica com o gateway
   - Gateway retorna QR Code e chave PIX

2. **Monitoramento de Status:**
   ```
   Sua Aplicação → API PIX (consulta periódica)
   ```
   - Consulte o endpoint `/status/{id}` periodicamente
   - Recomendado: intervalo de 5-10 segundos

3. **Notificações via Webhook:**
   ```
   Gateway de Pagamento → API PIX → Sua Aplicação
   ```
   - Gateway envia notificação para `/callback`
   - API PIX atualiza status interno
   - Sua aplicação consulta status atualizado

### Configuração do Webhook:

No arquivo `src/deposit.py`, configure a URL do seu webhook:
```python
"clientCallbackUrl": "https://sua-api.com/callback"
```

### Exemplo de Integração:

```python
import requests
import time

class PixIntegration:
    def __init__(self, base_url):
        self.base_url = base_url
    
    def criar_deposito(self, valor, descricao):
        response = requests.post(
            f"{self.base_url}/api/pix/deposit",
            json={"amount": valor, "description": descricao}
        )
        return response.json()
    
    def consultar_status(self, transaction_id):
        response = requests.get(
            f"{self.base_url}/api/pix/status/{transaction_id}"
        )
        return response.json()
    
    def aguardar_pagamento(self, transaction_id, timeout=300):
        start_time = time.time()
        while time.time() - start_time < timeout:
            status = self.consultar_status(transaction_id)
            if status['data']['status'] == 'PAGO':
                return True
            time.sleep(5)
        return False

# Uso
pix = PixIntegration("http://localhost:5000")
deposito = pix.criar_deposito("25.50", "Pagamento teste")
transaction_id = deposito['data']['transaction_id']

# Exibir QR Code para o usuário
print(f"QR Code: {deposito['data']['qr_code_url']}")
print(f"Chave PIX: {deposito['data']['pix_code']}")

# Aguardar pagamento
if pix.aguardar_pagamento(transaction_id):
    print("Pagamento confirmado!")
else:
    print("Timeout - pagamento não confirmado")
```

## 🚀 Deploy em Produção

### Usando o Manus Deploy:

```bash
# Deploy da API
cd pix-api
# A API será implantada automaticamente
```

### Configurações de Produção:

1. **Variáveis de Ambiente:**
```bash
export CLIENT_ID="seu_client_id"
export CLIENT_SECRET="seu_client_secret"
export WEBHOOK_URL="https://sua-api.com/callback"
```

2. **Configuração de HTTPS:**
- Use certificados SSL válidos
- Configure reverse proxy (nginx/apache)

3. **Monitoramento:**
- Implemente logs estruturados
- Configure alertas para falhas
- Monitore performance dos endpoints

## 📝 Logs e Debugging

### Ativar Logs Detalhados:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Logs Importantes:
- Criação de transações
- Mudanças de status
- Erros de autenticação
- Timeouts de API

## 🔧 Troubleshooting

### Problemas Comuns:

1. **Erro de Autenticação:**
   - Verifique `client_id` e `client_secret`
   - Confirme se as credenciais estão ativas

2. **Timeout na API:**
   - Verifique conectividade de rede
   - Aumente timeout nas requisições

3. **Webhook não recebido:**
   - Confirme URL do webhook
   - Verifique firewall/proxy
   - Teste conectividade externa

4. **QR Code não carrega:**
   - Verifique dependência `qrcode[pil]`
   - Confirme geração do base64

## 📞 Suporte

Para suporte técnico ou dúvidas sobre integração:
- Documentação da API: `http://localhost:5000`
- Logs da aplicação: verifique console da aplicação
- Testes: execute `python test_api.py`

## 📄 Licença

Este projeto é fornecido como exemplo de integração PIX. Adapte conforme suas necessidades específicas.

