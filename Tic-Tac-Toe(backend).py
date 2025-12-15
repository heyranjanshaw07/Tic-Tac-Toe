# File Name: Tic-Tac-Toe(backend).py
from flask import Flask, jsonify, request
from flask_cors import CORS
import math

app = Flask(__name__)
CORS(app)

# --- GAME STATE ---
board = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
game_mode = 'pvc'  # 'pvc' or 'pvp'
current_player = 1 # 1 = X, 2 = O (Used for PvP)

# --- HELPER FUNCTIONS ---
def check_winner(b, player):
    # Rows, Cols, Diagonals
    for i in range(3):
        if all([b[i][j] == player for j in range(3)]): return True
        if all([b[j][i] == player for j in range(3)]): return True
    if b[0][0] == b[1][1] == b[2][2] == player: return True
    if b[0][2] == b[1][1] == b[2][0] == player: return True
    return False

def check_draw(b):
    return all(b[i][j] != 0 for i in range(3) for j in range(3))

# --- AI ENGINE ---
def minimax(b, depth, is_maximizing):
    if check_winner(b, 2): return 10 - depth
    if check_winner(b, 1): return depth - 10
    if check_draw(b): return 0

    if is_maximizing:
        best_score = -math.inf
        for r in range(3):
            for c in range(3):
                if b[r][c] == 0:
                    b[r][c] = 2
                    score = minimax(b, depth + 1, False)
                    b[r][c] = 0
                    best_score = max(score, best_score)
        return best_score
    else:
        best_score = math.inf
        for r in range(3):
            for c in range(3):
                if b[r][c] == 0:
                    b[r][c] = 1
                    score = minimax(b, depth + 1, True)
                    b[r][c] = 0
                    best_score = min(score, best_score)
        return best_score

def get_best_move(b):
    best_score = -math.inf
    move = None
    for r in range(3):
        for c in range(3):
            if b[r][c] == 0:
                b[r][c] = 2
                score = minimax(b, 0, False)
                b[r][c] = 0
                if score > best_score:
                    best_score = score
                    move = (r, c)
    return move

# --- API ROUTES ---

@app.route('/start_game', methods=['POST'])
def start_game():
    global board, game_mode, current_player
    data = request.json
    game_mode = data.get('mode', 'pvc')
    board = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    current_player = 1 # Always start with X
    return jsonify({'status': 'started', 'mode': game_mode})

@app.route('/move', methods=['POST'])
def handle_move():
    global board, current_player
    data = request.json
    r, c = data['row'], data['col']

    if board[r][c] != 0:
        return jsonify({'error': 'Invalid move'}), 400

    # Logic for Player vs Computer
    if game_mode == 'pvc':
        # Human Move (Player 1)
        board[r][c] = 1
        if check_winner(board, 1):
            return jsonify({'board': board, 'winner': 'You', 'game_over': True})
        if check_draw(board):
            return jsonify({'board': board, 'winner': 'Draw', 'game_over': True})
        
        # AI Move (Player 2)
        move = get_best_move(board)
        if move:
            board[move[0]][move[1]] = 2
            if check_winner(board, 2):
                return jsonify({'board': board, 'winner': 'AI', 'game_over': True})
            if check_draw(board):
                return jsonify({'board': board, 'winner': 'Draw', 'game_over': True})
        
        return jsonify({'board': board, 'game_over': False, 'turn': 1})

    # Logic for Player vs Player
    else:
        board[r][c] = current_player
        
        # Check Win/Draw for current player
        player_name = "Player X" if current_player == 1 else "Player O"
        if check_winner(board, current_player):
            return jsonify({'board': board, 'winner': player_name, 'game_over': True})
        if check_draw(board):
            return jsonify({'board': board, 'winner': 'Draw', 'game_over': True})

        # Switch Turn
        current_player = 2 if current_player == 1 else 1
        return jsonify({'board': board, 'game_over': False, 'turn': current_player})

if __name__ == '__main__':
    app.run(debug=True, port=5000)