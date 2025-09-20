# Guia Completo de Comandos cURL - API PIX

## 🚀 Introdução

Este guia fornece exemplos práticos de como usar a API PIX através de comandos cURL. Todos os exemplos podem ser executados diretamente no terminal.

## 🔧 Configuração Inicial

### Variáveis de Ambiente (Opcional)
```bash
export API_BASE="http://localhost:5000"
export CONTENT_TYPE="Content-Type: application/json"
```

## 📋 API Principal (/api/pix/)

### 1. Criar Depósito PIX

**Comando Básico:**
```bash
curl -X POST http://localhost:5000/api/pix/deposit \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "25.50",
    "description": "Depósito para conta corrente"
  }'
```

**Com Formatação de Resposta:**
```bash
curl -X POST http://localhost:5000/api/pix/deposit \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "100.00",
    "description": "Pagamento de fatura"
  }' | jq '.'
```

**Salvando Transaction ID:**
```bash
RESPONSE=$(curl -s -X POST http://localhost:5000/api/pix/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "50.00", "description": "Teste"}')

TRANSACTION_ID=$(echo $RESPONSE | jq -r '.data.transaction_id')
echo "Transaction ID: $TRANSACTION_ID"
```

### 2. Consultar Status de Transação

**Comando Básico:**
```bash
curl -X GET http://localhost:5000/api/pix/status/txn_123456789
```

**Com Transaction ID Dinâmico:**
```bash
curl -X GET http://localhost:5000/api/pix/status/$TRANSACTION_ID | jq '.'
```

**Verificação de Status com Loop:**
```bash
#!/bin/bash
TRANSACTION_ID="txn_123456789"
while true; do
  STATUS=$(curl -s http://localhost:5000/api/pix/status/$TRANSACTION_ID | jq -r '.data.status')
  echo "Status atual: $STATUS"
  if [ "$STATUS" = "PAGO" ]; then
    echo "Pagamento confirmado!"
    break
  fi
  sleep 5
done
```

### 3. Webhook de Callback

**Simular Pagamento Aprovado:**
```bash
curl -X POST http://localhost:5000/api/pix/callback \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_123456789",
    "status": "COMPLETED"
  }'
```

**Simular Pagamento Cancelado:**
```bash
curl -X POST http://localhost:5000/api/pix/callback \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_123456789",
    "status": "CANCELLED"
  }'
```

### 4. Listar Transações

**Comando Básico:**
```bash
curl -X GET http://localhost:5000/api/pix/transactions
```

**Com Formatação:**
```bash
curl -X GET http://localhost:5000/api/pix/transactions | jq '.data[]'
```

## 🧪 API Mock (/api/pix-mock/)

### 1. Criar Depósito Mock

**Comando Básico:**
```bash
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "15.75",
    "description": "Teste de depósito mock"
  }'
```

**Múltiplos Depósitos:**
```bash
# Depósito 1
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "10.00", "description": "Depósito 1"}'

# Depósito 2
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "20.00", "description": "Depósito 2"}'
```

### 2. Consultar Status Mock

**Comando Básico:**
```bash
curl -X GET http://localhost:5000/api/pix-mock/status/txn_abc123
```

### 3. Callback Mock

**Comando Básico:**
```bash
curl -X POST http://localhost:5000/api/pix-mock/callback \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "txn_abc123",
    "status": "COMPLETED"
  }'
```

### 4. Listar Transações Mock

**Comando Básico:**
```bash
curl -X GET http://localhost:5000/api/pix-mock/transactions
```

## 🔄 Fluxos Completos

### Fluxo 1: Criar e Monitorar Pagamento

```bash
#!/bin/bash

echo "=== Criando depósito ==="
RESPONSE=$(curl -s -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "99.99", "description": "Teste completo"}')

echo $RESPONSE | jq '.'

TRANSACTION_ID=$(echo $RESPONSE | jq -r '.data.transaction_id')
echo "Transaction ID: $TRANSACTION_ID"

echo -e "\n=== Consultando status inicial ==="
curl -s http://localhost:5000/api/pix-mock/status/$TRANSACTION_ID | jq '.'

echo -e "\n=== Simulando pagamento ==="
curl -s -X POST http://localhost:5000/api/pix-mock/callback \
  -H "Content-Type: application/json" \
  -d "{\"transaction_id\": \"$TRANSACTION_ID\", \"status\": \"COMPLETED\"}" | jq '.'

echo -e "\n=== Verificando status final ==="
curl -s http://localhost:5000/api/pix-mock/status/$TRANSACTION_ID | jq '.'
```

### Fluxo 2: Teste de Validação

```bash
#!/bin/bash

echo "=== Teste 1: Depósito sem valor ==="
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"description": "Sem valor"}'

echo -e "\n=== Teste 2: Valor inválido ==="
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "-10.00", "description": "Valor negativo"}'

echo -e "\n=== Teste 3: Transação inexistente ==="
curl -X GET http://localhost:5000/api/pix-mock/status/inexistente

echo -e "\n=== Teste 4: Callback inválido ==="
curl -X POST http://localhost:5000/api/pix-mock/callback \
  -H "Content-Type: application/json" \
  -d '{"status": "COMPLETED"}'
```

## 📊 Comandos de Monitoramento

### Verificar Status da API

```bash
# Verificar se a API está respondendo
curl -I http://localhost:5000/

# Verificar endpoint de documentação
curl -s http://localhost:5000/ | grep -o "<title>.*</title>"
```

### Monitoramento Contínuo

```bash
#!/bin/bash
# Monitor de transações em tempo real

while true; do
  echo "=== $(date) ==="
  TRANSACTIONS=$(curl -s http://localhost:5000/api/pix-mock/transactions | jq '.data | length')
  echo "Total de transações: $TRANSACTIONS"
  
  if [ $TRANSACTIONS -gt 0 ]; then
    echo "Últimas transações:"
    curl -s http://localhost:5000/api/pix-mock/transactions | jq '.data[-3:]'
  fi
  
  echo "---"
  sleep 10
done
```

## 🔍 Debugging e Troubleshooting

### Comandos de Debug

**Verbose Output:**
```bash
curl -v -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "10.00", "description": "Debug test"}'
```

**Timeout Configurado:**
```bash
curl --connect-timeout 5 --max-time 10 \
  -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "10.00", "description": "Timeout test"}'
```

**Salvar Headers:**
```bash
curl -D headers.txt -X GET http://localhost:5000/api/pix-mock/transactions
cat headers.txt
```

### Testes de Performance

**Múltiplas Requisições:**
```bash
#!/bin/bash
for i in {1..10}; do
  echo "Requisição $i"
  time curl -s -X POST http://localhost:5000/api/pix-mock/deposit \
    -H "Content-Type: application/json" \
    -d "{\"amount\": \"$i.00\", \"description\": \"Teste $i\"}" > /dev/null
done
```

**Teste de Carga Simples:**
```bash
# Executar 50 requisições em paralelo
seq 1 50 | xargs -n1 -P10 -I{} curl -s -X GET http://localhost:5000/api/pix-mock/transactions > /dev/null
echo "Teste de carga concluído"
```

## 📝 Exemplos com Diferentes Valores

### Valores Monetários Diversos

```bash
# Centavos
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "0.01", "description": "Um centavo"}'

# Valor médio
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "150.75", "description": "Valor médio"}'

# Valor alto
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "9999.99", "description": "Valor alto"}'
```

### Descrições Variadas

```bash
# Caracteres especiais
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "25.00", "description": "Pagamento com acentuação: ção, ã, é"}'

# Descrição longa
curl -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "50.00", "description": "Esta é uma descrição muito longa para testar como a API lida com textos extensos e verificar se há limitações de tamanho"}'
```

## 🛠️ Scripts Utilitários

### Script de Limpeza

```bash
#!/bin/bash
# Limpar todas as transações (reiniciar servidor)
echo "Reiniciando servidor para limpar transações..."
# Note: Em produção, implementar endpoint de limpeza
```

### Script de Backup

```bash
#!/bin/bash
# Backup das transações
DATE=$(date +%Y%m%d_%H%M%S)
curl -s http://localhost:5000/api/pix-mock/transactions > "backup_transactions_$DATE.json"
echo "Backup salvo em: backup_transactions_$DATE.json"
```

## 📋 Checklist de Testes

```bash
#!/bin/bash
echo "=== CHECKLIST DE TESTES API PIX ==="

# 1. Criar depósito válido
echo "✓ Teste 1: Criar depósito válido"
curl -s -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "10.00", "description": "Teste válido"}' | jq '.success'

# 2. Valor inválido
echo "✓ Teste 2: Valor inválido"
curl -s -X POST http://localhost:5000/api/pix-mock/deposit \
  -H "Content-Type: application/json" \
  -d '{"amount": "0", "description": "Valor zero"}' | jq '.success'

# 3. Consultar transação existente
echo "✓ Teste 3: Consultar transação"
curl -s http://localhost:5000/api/pix-mock/transactions | jq '.success'

# 4. Callback válido
echo "✓ Teste 4: Callback válido"
curl -s -X POST http://localhost:5000/api/pix-mock/callback \
  -H "Content-Type: application/json" \
  -d '{"transaction_id": "test", "status": "COMPLETED"}' | jq '.success'

echo "=== TESTES CONCLUÍDOS ==="
```

Este guia fornece uma base sólida para interagir com a API PIX usando cURL. Todos os comandos podem ser adaptados conforme suas necessidades específicas.

