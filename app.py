from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__, static_url_path='/styles', static_folder='styles')
# La secret_key es vital para que 'flash' funcione
app.secret_key = 'hacking_lab_secret_key'

# Función para conectar a la base de datos
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        usuario = request.form.get("username")
        clave = request.form.get("password")
        
        if not usuario or not clave:
            flash("Error: Todos los campos son obligatorios.", "danger")
            return redirect(url_for('register'))

        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO users (name, password) VALUES (?, ?)', (usuario, clave))
            conn.commit()
            conn.close()
            
            # --- AQUÍ ESTÁ EL ARREGLO ---
            flash("¡Registrado correctamente! Ya puedes iniciar sesión.", "success")
            return redirect(url_for('home')) 
            
        except sqlite3.IntegrityError:
            flash("Error: El nombre de usuario ya existe.", "warning")
            return redirect(url_for('register'))
        except Exception as e:
            flash(f"Error crítico: {e}", "danger")
            return redirect(url_for('register'))
            
    return render_template("register.html")

@app.route("/login", methods=["POST"])
def login():
    usuario = request.form.get("username")
    clave = request.form.get("password")
    
    try:
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE name = ? AND password = ?', (usuario, clave)).fetchone()
        conn.close()
    except Exception as e:
        return f"Error de base de datos: {e}"
    
    if user:
        return f"""
<head>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Inter', sans-serif;
            background-color: #050505;
            -webkit-font-smoothing: antialiased;
        }}
        .glass-card {{
            background: rgba(20, 20, 20, 0.6);
            border: 1px solid rgba(255, 255, 255, 0.08);
            backdrop-filter: blur(10px);
        }}
    </style>
</head>
<body class="flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-md glass-card p-12 rounded-[40px] text-center">
        <div class="mb-8 inline-flex items-center justify-center w-16 h-16 rounded-full border border-zinc-800">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-8 w-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1" d="M5 13l4 4L19 7" />
            </svg>
        </div>
        
        <h1 class="text-white text-3xl font-light tracking-tighter mb-4">Acceso Concedido</h1>
        
        <p class="text-zinc-500 text-sm mb-8 leading-relaxed">
            Sesión iniciada correctamente. <br>
            Bienvenido al sistema, <span class="text-white font-medium">{usuario}</span>.
        </p>
        
        <div class="pt-6 border-t border-zinc-900">
            <a href="/" class="text-zinc-500 hover:text-white transition-colors text-xs font-bold tracking-[0.2em] uppercase">
                Cerrar Sesión
            </a>
        </div>
    </div>
</body>
"""
    else:
        # Usamos flash también para el error de login
        flash("Credenciales incorrectas. Inténtalo de nuevo.", "danger")
        return redirect(url_for('home'))

if __name__ == "__main__":
    app.run(debug=True)