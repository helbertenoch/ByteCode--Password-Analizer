from flask import Flask, render_template, request
import sqlite3
import random  
import string

app = Flask(__name__)

## Función para verificar_seguridad de la contraseña.
def verificar_seguridad(password):
    
    if not password:  # Manejo de un error básico.
        return "Débil", {}, 0
    
    criterios = {
        "longitud >= 8": len(password) >= 8,
        "mayúscula": any(c.isupper() for c in password),
        "minúscula": any(c.islower() for c in password),
        "número": any(c.isdigit() for c in password),
        "carácter especial": any(c in "!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?`~" for c in password)
    }

    puntos_base = sum(criterios.values()) * 10  
    longitud_extra = max(0, len(password) - 8) * 3  
    variedad = len(set(password))                 
    bonus_variedad = min(variedad, 20)             
    puntuacion = min(100, puntos_base + longitud_extra + bonus_variedad)

    if puntuacion >= 80:
        nivel = "Muy Segura"
    elif puntuacion >= 60:
        nivel = "Segura"
    elif puntuacion >= 40:
        nivel = "Aceptable"
    else:
        nivel = "Débil"

    return nivel, criterios, puntuacion

## Función para verificar si la contraseña esta en nuestra base de datos de contraseñas muy debiles.
def esta_expuesta_en_db(password):
    conexion = sqlite3.connect("contraseñas_debiles.db")
    cursor = conexion.cursor()
    cursor.execute("SELECT 1 FROM contraseñasDebiles WHERE lower(Contraseña) = lower(?) LIMIT 1;", (password,))
    found = cursor.fetchone() is not None
    conexion.close()
    return found

## Generamos una contraseña de ejemplo para el usuario
def generar_contraseña_segura(longitud=20):
    caracteres = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?`~"
    
    contraseña = ''.join(random.choice(caracteres) for _ in range(longitud))
    
    while not (
        any(c.isupper() for c in contraseña) and
        any(c.islower() for c in contraseña) and
        any(c.isdigit() for c in contraseña) and
        any(c in "!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?`~" for c in contraseña)
    ):
        contraseña = ''.join(random.choice(caracteres) for _ in range(longitud))
    
    return contraseña

## Obtenemos recomendaciones para la contraseña del usuario.
def obtener_recomendaciones(criterios):
    recomendaciones = []
    if not criterios["longitud >= 8"]:
        recomendaciones.append("Haz que tenga al menos 8 caracteres.")
    if not criterios["mayúscula"]:
        recomendaciones.append("Incluye al menos una letra mayúscula (ej. A-Z).")
    if not criterios["minúscula"]:
        recomendaciones.append("Incluye al menos una letra minúscula (ej. a-z).")
    if not criterios["número"]:
        recomendaciones.append("Incluye al menos un número (ej. 0-9).")
    if not criterios["carácter especial"]:
        recomendaciones.append("Incluye al menos un carácter especial (ej. !@#$%^&*).")
    return recomendaciones

analisis_count = 0

## Función para la pagina HTML "index"
@app.route("/", methods=["GET", "POST"])
def index():
    global analisis_count
    resultado = None
    criterios = {}
    puntuacion = 0
    mensaje_exposicion = None
    recomendaciones = []
    contraseña_sugerida = None 

    if request.method == "POST":
        analisis_count += 1
        password = request.form.get("password", "")
        resultado, criterios, puntuacion = verificar_seguridad(password)
        expuesta = esta_expuesta_en_db(password)
    
        if expuesta:
            mensaje_exposicion = "Tu contraseña es muy débil, puede estar expuesta."
        else:
            if puntuacion < 40:
                mensaje_exposicion = "Tu contraseña es débil. Añade más longitud y símbolos."
            elif puntuacion < 70:
                mensaje_exposicion = "Contraseña aceptable, puedes mejorarla."
            else:
                mensaje_exposicion = "Excelente, tu contraseña es muy segura."
        
        recomendaciones = obtener_recomendaciones(criterios)
        
        if puntuacion < 80 or recomendaciones:
            contraseña_sugerida = generar_contraseña_segura()
    
    return render_template(
        "index.html",
        resultado=resultado,
        criterios=criterios,
        mensaje_exposicion=mensaje_exposicion,
        recomendaciones=recomendaciones,
        contraseña_sugerida=contraseña_sugerida,
        analisis_count = analisis_count
    )

if __name__ == "__main__":
    app.run(debug=True)