from flask import Flask, request, jsonify
import os
import random
from solver_core import is_solvable, a_star

# Try to import flask_cors, fallback to manual CORS if not available
try:
    from flask_cors import CORS
    FLASK_CORS_AVAILABLE = True
except ImportError:
    FLASK_CORS_AVAILABLE = False

app = Flask(__name__)

# Enable CORS for development
if os.getenv('FLASK_ENV') == 'development':
    if FLASK_CORS_AVAILABLE:
        CORS(app, origins=['http://localhost:5173', 'http://localhost:3000'])
    else:
        # Manual CORS headers fallback
        @app.after_request
        def after_request(response):
            response.headers.add('Access-Control-Allow-Origin', 'http://localhost:5173')
            response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
            response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
            return response

@app.route('/api/solve', methods=['POST'])
def solve():
    """Solve 8-puzzle board using A* algorithm"""
    try:
        data = request.get_json()
        
        if not data or 'start' not in data:
            return jsonify({'error': 'Missing start board'}), 400
        
        start_board = data['start']
        
        # Validate board shape and values
        if not isinstance(start_board, list) or len(start_board) != 9:
            return jsonify({'error': 'Board must be array of 9 numbers'}), 400
        
        if not all(isinstance(x, int) and 0 <= x <= 8 for x in start_board):
            return jsonify({'error': 'Board must contain integers 0-8'}), 400
        
        if len(set(start_board)) != 9:
            return jsonify({'error': 'Board must contain unique values 0-8'}), 400
        
        # Check if puzzle is solvable
        if not is_solvable(start_board):
            return jsonify({'error': 'Puzzle is unsolvable'}), 400
        
        # Solve the puzzle using A*
        steps, meta = a_star(start_board)
        
        return jsonify({
            'steps': steps,
            'expanded': meta['expanded'],
            'cost': meta['cost'],
            'max_frontier': meta['max_frontier']
        })
        
    except NotImplementedError:
        return jsonify({'error': 'Solver not implemented', 'solver_unimplemented': True}), 501
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'ok': True})


@app.route('/api/random', methods=['GET'])
def random_board():
    """Generate a random 8-puzzle board"""
    try:
        # Get solvable parameter from query string
        solvable_param = request.args.get('solvable', 'true')
        require_solvable = solvable_param.lower() in ['true', '1', 'yes']
        
        # Generate random permutation of 0-8
        board = list(range(9))
        random.shuffle(board)
        
        # If solvable=true, keep sampling until we get a solvable board
        if require_solvable:
            attempts = 0
            while not is_solvable(board) and attempts < 100:
                random.shuffle(board)
                attempts += 1
            
            if not is_solvable(board):
                return jsonify({'error': 'Could not generate solvable board after 100 attempts'}), 500
        
        return jsonify({'board': board})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
