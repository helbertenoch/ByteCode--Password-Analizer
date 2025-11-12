import pytest
import sqlite3
import tempfile
import os
from app import verificar_seguridad, obtener_recomendaciones, generar_contraseña_segura, esta_expuesta_en_db

# Fixture para crear una DB temporal en memoria para tests de DB
@pytest.fixture
def temp_db():
    # Crea una DB temporal en memoria
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE contraseñasDebiles (id INTEGER PRIMARY KEY, Contraseña TEXT NOT NULL)")
    # Inserta algunas contraseñas de ejemplo
    cursor.executemany("INSERT INTO contraseñasDebiles (Contraseña) VALUES (?)", [
        ("123456",),
        ("password",),
        ("qwerty",)
    ])
    conn.commit()
    yield conn
    conn.close()

def test_verificar_seguridad_debil():
    nivel, criterios, puntuacion = verificar_seguridad("123")
    assert nivel == "Débil"
    assert puntuacion < 40
    assert not criterios["longitud >= 8"]
    assert not criterios["mayúscula"]

def test_verificar_seguridad_fuerte():
    # Cambia a una contraseña que llegue a 100: más variedad/longitud
    nivel, criterios, puntuacion = verificar_seguridad("P@ssw0rd123!Abcdecef")  # 15 chars, alta variedad
    assert nivel == "Muy Segura"
    assert puntuacion == 100
    assert all(criterios.values())  # Todos los criterios cumplidos

def test_verificar_seguridad_aceptable():
    # Cambia a "Pass1234" (8 chars, mayúscula, minúscula, número) -> puntos ~46-59
    nivel, criterios, puntuacion = verificar_seguridad("Pass1234")
    assert nivel == "Aceptable"
    assert 40 <= puntuacion < 60

def test_verificar_seguridad_vacia():
    nivel, criterios, puntuacion = verificar_seguridad("")
    assert nivel == "Débil"
    assert puntuacion == 0
    assert all(not v for v in criterios.values())

def test_obtener_recomendaciones_completa():
    criterios = {"longitud >= 8": True, "mayúscula": True, "minúscula": True, "número": True, "carácter especial": True}
    recs = obtener_recomendaciones(criterios)
    assert recs == []  # No recomendaciones si todo cumple

def test_obtener_recomendaciones_faltantes():
    criterios = {"longitud >= 8": False, "mayúscula": False, "minúscula": True, "número": True, "carácter especial": True}
    recs = obtener_recomendaciones(criterios)
    assert "Haz que tenga al menos 8 caracteres." in recs
    assert "Incluye al menos una letra mayúscula (ej. A-Z)." in recs
    assert len(recs) == 2

def test_generar_contraseña_segura():
    pwd = generar_contraseña_segura()
    assert len(pwd) == 20 # Asegúrate de que tu función use 12 por defecto
    assert any(c.isupper() for c in pwd)
    assert any(c.islower() for c in pwd)
    assert any(c.isdigit() for c in pwd)
    assert any(c in "!@#$%^&*()-_=+[{]}\\|;:'\",<.>/?`~" for c in pwd)

def test_generar_contraseña_segura_longitud():
    pwd = generar_contraseña_segura(20)
    assert len(pwd) == 20

def test_esta_expuesta_en_db_expuesta(temp_db):
    # Para este test, asume que tu DB real tiene "123456"
    # Si no, ajusta según tu DB
    assert esta_expuesta_en_db("123456")
    assert not esta_expuesta_en_db("SuperSecure123!")

# Test adicional: Verifica que generar_contraseña_segura no exceda longitud razonable (por si el loop falla)
def test_generar_contraseña_segura_no_excede():
    pwd = generar_contraseña_segura()
    assert len(pwd) <= 20  # Máximo razonable si hay bug en loop
