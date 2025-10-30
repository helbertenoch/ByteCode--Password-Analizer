import sqlite3

def insertarContraseñasDesdeTxt(archivo):
    try:
        conexion = sqlite3.connect('./contraseñas_debiles.db')
        cursor = conexion.cursor()

        # Abrir y leer el archivo .txt
        with open(archivo, 'r', encoding='utf-8') as archivo:
            # Leer la primera línea del archivo
            linea = archivo.readline()
            
            # Dividir la línea por comas y limpiar espacios en blanco
            titulos = [t.strip() for t in linea.split(',')]
        
        # Preparar los datos en el formato de lista de tuplas que requiere executemany()
        datos_para_insertar = [(titulo,) for titulo in titulos]

        # Consulta SQL con el marcador de posición para el título
        sql_insert = "INSERT INTO contraseñasDebiles (Contraseña) VALUES (?)"

        # Usar executemany() para insertar todos los registros de una vez
        cursor.executemany(sql_insert, datos_para_insertar)
        
        # Confirmar los cambios
        conexion.commit()
        print(f"Se insertaron {cursor.rowcount} títulos en la tabla.")

    except sqlite3.Error as error:
        print("Error al insertar los datos:", error)
    except FileNotFoundError:
        print(f"Error: El archivo '{archivo}' no fue encontrado.")
    finally:
        if conexion:
            conexion.close()

if __name__ == "__main__":
    
    archivo = "./contraseñasMasDebiles.txt"
    
    # Llamamos a la función para insertar los datos
    insertarContraseñasDesdeTxt(archivo)
