#!/usr/bin/env python3
"""
Script de teste para a API PIX
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_mock_api():
    """Testa a API mock"""
    print("=== Testando API PIX Mock ===\n")
    
    # Teste 1: Criar depósito
    print("1. Testando criação de depósito...")
    deposit_data = {
        "amount": "25.50",
        "description": "Teste de depósito via script"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/pix-mock/deposit",
            json=deposit_data,
            timeout=10
        )
        
        if response.status_code == 201:
            result = response.json()
            print("✅ Depósito criado com sucesso!")
            print(f"   Transaction ID: {result['data']['transaction_id']}")
            print(f"   Status: {result['data']['status']}")
            print(f"   Valor: R$ {result['data']['amount']}")
            
            transaction_id = result['data']['transaction_id']
            
            # Teste 2: Consultar status
            print("\n2. Testando consulta de status...")
            status_response = requests.get(
                f"{BASE_URL}/api/pix-mock/status/{transaction_id}",
                timeout=10
            )
            
            if status_response.status_code == 200:
                status_result = status_response.json()
                print("✅ Status consultado com sucesso!")
                print(f"   Status atual: {status_result['data']['status']}")
            else:
                print(f"❌ Erro ao consultar status: {status_response.status_code}")
            
            # Teste 3: Simular callback
            print("\n3. Testando callback de pagamento...")
            callback_data = {
                "transaction_id": transaction_id,
                "status": "COMPLETED"
            }
            
            callback_response = requests.post(
                f"{BASE_URL}/api/pix-mock/callback",
                json=callback_data,
                timeout=10
            )
            
            if callback_response.status_code == 200:
                print("✅ Callback processado com sucesso!")
                
                # Verificar se o status foi atualizado
                time.sleep(1)
                final_status_response = requests.get(
                    f"{BASE_URL}/api/pix-mock/status/{transaction_id}",
                    timeout=10
                )
                
                if final_status_response.status_code == 200:
                    final_status = final_status_response.json()
                    print(f"   Status final: {final_status['data']['status']}")
            else:
                print(f"❌ Erro no callback: {callback_response.status_code}")
            
            # Teste 4: Listar transações
            print("\n4. Testando listagem de transações...")
            list_response = requests.get(
                f"{BASE_URL}/api/pix-mock/transactions",
                timeout=10
            )
            
            if list_response.status_code == 200:
                transactions = list_response.json()
                print("✅ Transações listadas com sucesso!")
                print(f"   Total de transações: {len(transactions['data'])}")
            else:
                print(f"❌ Erro ao listar transações: {list_response.status_code}")
                
        else:
            print(f"❌ Erro ao criar depósito: {response.status_code}")
            print(f"   Resposta: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro de conexão: {e}")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

def test_curl_examples():
    """Gera exemplos de comandos cURL"""
    print("\n=== Exemplos de comandos cURL ===\n")
    
    print("1. Criar depósito PIX:")
    print("""curl -X POST http://localhost:5000/api/pix-mock/deposit \\
  -H "Content-Type: application/json" \\
  -d '{
    "amount": "25.50",
    "description": "Depósito via cURL"
  }'""")
    
    print("\n2. Consultar status de transação:")
    print("""curl -X GET http://localhost:5000/api/pix-mock/status/txn_123456789""")
    
    print("\n3. Simular callback de pagamento:")
    print("""curl -X POST http://localhost:5000/api/pix-mock/callback \\
  -H "Content-Type: application/json" \\
  -d '{
    "transaction_id": "txn_123456789",
    "status": "COMPLETED"
  }'""")
    
    print("\n4. Listar todas as transações:")
    print("""curl -X GET http://localhost:5000/api/pix-mock/transactions""")

if __name__ == "__main__":
    test_mock_api()
    test_curl_examples()

