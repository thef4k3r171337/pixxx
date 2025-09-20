from flask import Blueprint, request, jsonify
import uuid
import base64
import qrcode
from io import BytesIO

pix_mock_bp = Blueprint('pix_mock', __name__)

# Simulação de um banco de dados para o status das transações
transaction_status = {}

@pix_mock_bp.route('/deposit', methods=['POST'])
def create_pix_deposit_mock():
    """
    Endpoint para criar um depósito PIX (versão mock para testes)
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

        # Gerar dados mock
        transaction_id = f"txn_{uuid.uuid4().hex[:12]}"
        
        # Gerar QR Code mock
        pix_code = f"00020126580014br.gov.bcb.pix2536{transaction_id}5204000053039865802BR5925TESTE PIX API6009SAO PAULO62070503***6304"
        
        # Gerar QR Code localmente
        img = qrcode.make(pix_code)
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        qr_code_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        # Simula o status inicial da transação como PENDENTE
        transaction_status[transaction_id] = 'PENDENTE'
        
        # Retorna os dados da resposta de forma JSON
        return jsonify({
            'success': True,
            'data': {
                'qr_code_url': f"data:image/png;base64,{qr_code_base64}",
                'pix_code': pix_code,
                'transaction_id': transaction_id,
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

@pix_mock_bp.route('/status/<transaction_id>', methods=['GET'])
def get_payment_status_mock(transaction_id):
    """
    Endpoint para consultar o status de uma transação PIX (versão mock)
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

@pix_mock_bp.route('/callback', methods=['POST'])
def pix_callback_mock():
    """
    Endpoint para receber notificações de status de pagamento (webhook mock)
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

@pix_mock_bp.route('/transactions', methods=['GET'])
def list_transactions_mock():
    """
    Endpoint para listar todas as transações (versão mock)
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

