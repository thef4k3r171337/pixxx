from flask import Blueprint, request, jsonify
from src.auth import authenticate
from src.deposit import create_deposit

pix_bp = Blueprint('pix', __name__)

# Configurações da API
client_id = "iagohotpay(hot)_6656FA84"
client_secret = "4df7c31cad3efc3edadb61eeba0b79fb6bc4c2eef93c11d6e0860589c8fb1315c9cec04d52e633e6b9f9f38f25f2e89f9bc0"

# Autenticação
token = authenticate(client_id, client_secret)

# Simulação de um banco de dados para o status das transações
transaction_status = {}

@pix_bp.route('/deposit', methods=['POST'])
def create_pix_deposit():
    """
    Endpoint para criar um depósito PIX
    """
    try:
        # Receber os dados JSON enviados pelo cliente
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Dados JSON não fornecidos'}), 400
            
        amount = data.get('amount')
        description = data.get('description', 'Depósito PIX')
        
        if not amount:
            return jsonify({'error': 'Campo "amount" é obrigatório'}), 400

        # Validar se o valor é numérico e positivo
        try:
            amount_float = float(amount)
            if amount_float <= 0:
                return jsonify({'error': 'O valor deve ser maior que zero'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Valor inválido'}), 400

        # Chama a função para criar o depósito
        deposit_data = create_deposit(token, amount, description)
        
        # Simula o status inicial da transação como PENDENTE
        transaction_status[deposit_data['transaction_id']] = 'PENDENTE'
        
        # Retorna os dados da resposta de forma JSON
        return jsonify({
            'success': True,
            'data': {
                'qr_code_url': deposit_data['pix_qr_code'],
                'pix_code': deposit_data['pix_key'],
                'transaction_id': deposit_data['transaction_id'],
                'amount': amount,
                'description': description,
                'status': 'PENDENTE'
            }
        }), 201
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao criar o depósito PIX: {str(e)}'
        }), 500

@pix_bp.route('/status/<transaction_id>', methods=['GET'])
def get_payment_status(transaction_id):
    """
    Endpoint para consultar o status de uma transação PIX
    """
    try:
        # Verifica o status da transação simulada
        if transaction_id in transaction_status:
            status = transaction_status[transaction_id]
            return jsonify({
                'success': True,
                'data': {
                    'transaction_id': transaction_id,
                    'status': status
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Transação não encontrada'
            }), 404

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao verificar o status da transação: {str(e)}'
        }), 500

@pix_bp.route('/callback', methods=['POST'])
def pix_callback():
    """
    Endpoint para receber notificações de status de pagamento (webhook)
    """
    try:
        # Receber os dados do webhook
        data = request.json
        
        if not data:
            return jsonify({'error': 'Dados JSON não fornecidos'}), 400
        
        transaction_id = data.get('transaction_id')
        status = data.get('status')
        
        if not transaction_id or not status:
            return jsonify({'error': 'Campos "transaction_id" e "status" são obrigatórios'}), 400
        
        # Lógica para atualizar o status da transação
        if status == 'COMPLETED':
            # Alterando o status para 'PAGO' quando o pagamento for confirmado
            if transaction_id in transaction_status:
                transaction_status[transaction_id] = 'PAGO'
                print(f"Status da transação {transaction_id} alterado para PAGO!")
        elif status in ['CANCELLED', 'FAILED']:
            if transaction_id in transaction_status:
                transaction_status[transaction_id] = status
                print(f"Status da transação {transaction_id} alterado para {status}!")
        
        # Enviar confirmação de que o callback foi recebido com sucesso
        return jsonify({
            'success': True,
            'message': 'Callback recebido com sucesso!'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao processar o webhook: {str(e)}'
        }), 500

@pix_bp.route('/transactions', methods=['GET'])
def list_transactions():
    """
    Endpoint para listar todas as transações
    """
    try:
        transactions = []
        for transaction_id, status in transaction_status.items():
            transactions.append({
                'transaction_id': transaction_id,
                'status': status
            })
        
        return jsonify({
            'success': True,
            'data': transactions
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro ao listar transações: {str(e)}'
        }), 500

