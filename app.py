from flask import Flask, request, jsonify
from flask_cors import CORS
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

app = Flask(__name__)
CORS(app)  # Mengizinkan request dari frontend

# Definisikan variabel x untuk sympy
x = sp.Symbol('x')

def calculate_derivative(function_str):
    """
    Menghitung turunan dari fungsi yang diberikan
    
    Args:
        function_str (str): String representasi fungsi matematika
        
    Returns:
        dict: Dictionary berisi hasil perhitungan dan langkah-langkah
    """
    try:
        # Transformasi untuk parsing yang lebih baik
        transformations = standard_transformations + (implicit_multiplication_application,)
        
        # Parse string menjadi ekspresi sympy
        function_expr = parse_expr(function_str, transformations=transformations)
        
        # Hitung turunan
        derivative = sp.diff(function_expr, x)
        
        # Generate langkah-langkah penyelesaian
        steps = generate_steps(function_expr, derivative)
        
        return {
            'success': True,
            'original': str(function_expr),
            'derivative': str(derivative),
            'steps': steps
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': f'Format fungsi tidak valid: {str(e)}'
        }

def generate_steps(original, derivative):
    """
    Generate langkah-langkah penyelesaian turunan
    
    Args:
        original: Fungsi asli (sympy expression)
        derivative: Turunan fungsi (sympy expression)
        
    Returns:
        list: List berisi langkah-langkah penyelesaian
    """
    steps = []
    
    # Langkah 1: Fungsi asal
    steps.append(f"Fungsi awal: f(x) = {original}")
    
    # Langkah 2: Rumus turunan
    steps.append("Gunakan aturan turunan dasar:")
    
    # Analisis setiap term dalam fungsi
    terms = sp.Add.make_args(original)
    
    for term in terms:
        # Jika term adalah konstanta
        if term.is_constant():
            steps.append(f"  • Turunan dari konstanta {term} adalah 0")
        
        # Jika term mengandung x
        elif term.has(x):
            # Ekstrak koefisien dan pangkat
            coeff, power = extract_coeff_power(term)
            
            if power == 1:
                steps.append(f"  • Turunan dari {term} adalah {coeff}")
            elif power > 1:
                new_coeff = coeff * power
                new_power = power - 1
                if new_power == 1:
                    steps.append(f"  • Turunan dari {term} adalah {new_coeff}x (aturan pangkat: n·x^(n-1))")
                else:
                    steps.append(f"  • Turunan dari {term} adalah {new_coeff}x^{new_power} (aturan pangkat: n·x^(n-1))")
    
    # Langkah terakhir: Hasil akhir
    steps.append(f"Hasil akhir: f'(x) = {derivative}")
    
    return steps

def extract_coeff_power(term):
    """
    Ekstrak koefisien dan pangkat dari suatu term
    
    Args:
        term: Term dari ekspresi sympy
        
    Returns:
        tuple: (koefisien, pangkat)
    """
    # Default values
    coeff = 1
    power = 0
    
    # Jika term adalah Mul (perkalian)
    if term.is_Mul:
        args = term.as_ordered_factors()
        for arg in args:
            if arg.is_number:
                coeff = arg
            elif arg.is_Pow:
                power = arg.exp
            elif arg == x:
                power = 1
    
    # Jika term adalah Pow (pangkat)
    elif term.is_Pow:
        if term.base == x:
            power = term.exp
    
    # Jika term hanya x
    elif term == x:
        power = 1
    
    return coeff, power

@app.route('/')
def home():
    """Endpoint home untuk testing"""
    return jsonify({
        'message': 'Kalkulator Turunan API',
        'status': 'running',
        'endpoints': {
            '/calculate': 'POST - Hitung turunan fungsi'
        }
    })

@app.route('/calculate', methods=['POST'])
def calculate():
    """
    Endpoint untuk menghitung turunan
    
    Request body:
        {
            "function": "3*x**2 + 2*x + 1"
        }
        
    Response:
        {
            "original": "3*x**2 + 2*x + 1",
            "derivative": "6*x + 2",
            "steps": [...]
        }
    """
    try:
        # Ambil data dari request
        data = request.get_json()
        
        if not data or 'function' not in data:
            return jsonify({
                'error': 'Parameter "function" harus disertakan dalam request body'
            }), 400
        
        function_str = data['function']
        
        # Validasi input tidak kosong
        if not function_str.strip():
            return jsonify({
                'error': 'Fungsi tidak boleh kosong'
            }), 400
        
        # Hitung turunan
        result = calculate_derivative(function_str)
        
        if result['success']:
            return jsonify({
                'original': result['original'],
                'derivative': result['derivative'],
                'steps': result['steps']
            })
        else:
            return jsonify({
                'error': result['error']
            }), 400
            
    except Exception as e:
        return jsonify({
            'error': f'Terjadi kesalahan pada server: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Kalkulator Turunan Backend Server")
    print("=" * 50)
    print("Server berjalan di: http://localhost:5000")
    print("Endpoints tersedia:")
    print("  • GET  /          - Info API")
    print("  • POST /calculate - Hitung turunan")
    print("=" * 50)
    
    app.run(debug=True, port=5000)