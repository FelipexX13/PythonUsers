"""
Sistema de gestión de usuarios
================================

Aplicación de consola para administrar usuarios de forma robusta:
registra, valida, busca, ordena y separa registros buenos de malos,
capturando los errores para que el programa nunca se caiga.

Formato de cada línea en el archivo:
    nombre,edad,fecha_hora
Ejemplo:
    Carlos,25,2025-06-12 14:30:05

Por compatibilidad, también se aceptan líneas antiguas sin fecha:
    Carlos,25
"""

from datetime import datetime

# --- Nombres de archivos que usa el programa ---
ARCHIVO = "usuarios.txt"                  # base de datos de usuarios
ARCHIVO_VALIDOS = "usuarios_validos.txt"  # salida con registros correctos (reto 4)
ARCHIVO_ERRORES = "errores.txt"           # salida con registros erróneos (reto 4)


# =====================================================================
#  VALIDACIONES
# =====================================================================
def validar_nombre(nombre):
    """Devuelve (es_valido, motivo). El nombre no puede estar vacío."""
    if nombre.strip() == "":
        return False, "nombre vacío"
    return True, ""


def validar_edad(edad_texto):
    """
    Valida la edad recibida como texto.
    Devuelve (es_valido, edad_int, motivo).
    - Debe ser numérica.
    - No puede ser negativa.
    """
    try:
        edad = int(edad_texto)
    except ValueError:
        return False, None, "edad no numérica"

    if edad < 0:
        return False, None, "edad negativa"

    return True, edad, ""


def analizar_linea(linea):
    """
    Analiza una línea cruda del archivo y la separa en campos.
    Devuelve (usuario, motivo):
      - Si es válida:  ({"nombre":..., "edad":..., "fecha":...}, None)
      - Si es inválida: (None, "texto del motivo")
    Acepta 2 campos (nombre,edad) o 3 campos (nombre,edad,fecha).
    """
    campos = linea.strip().split(",")

    # Debe tener al menos nombre y edad
    if len(campos) < 2:
        return None, "formato incorrecto (faltan campos)"

    nombre = campos[0].strip()
    edad_texto = campos[1].strip()
    fecha = campos[2].strip() if len(campos) >= 3 else ""

    ok_nombre, motivo_nombre = validar_nombre(nombre)
    if not ok_nombre:
        return None, motivo_nombre

    ok_edad, edad, motivo_edad = validar_edad(edad_texto)
    if not ok_edad:
        return None, motivo_edad

    return {"nombre": nombre, "edad": edad, "fecha": fecha}, None


# =====================================================================
#  LECTURA DE USUARIOS (reutilizable por varias opciones)
# =====================================================================
def cargar_usuarios():
    """
    Lee el archivo y devuelve una lista con los usuarios VÁLIDOS.
    Las líneas mal formadas se ignoran silenciosamente (otras
    opciones, como "Mostrar usuarios", sí informan de los errores).
    Si el archivo no existe, devuelve una lista vacía.
    """
    usuarios = []
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.strip() == "":
                    continue
                usuario, _ = analizar_linea(linea)
                if usuario is not None:
                    usuarios.append(usuario)
    except FileNotFoundError:
        # No hay archivo todavía: equivale a "sin usuarios"
        return []
    except PermissionError:
        print("No se tienen permisos para leer el archivo.")
    except Exception as error:
        print(f"Ocurrió un error inesperado al cargar usuarios: {error}")
    return usuarios


# =====================================================================
#  PARTE 1 — REGISTRAR Y MOSTRAR
# =====================================================================
def registrar_usuario():
    """Pide nombre y edad, valida, evita duplicados y guarda con fecha y hora."""
    try:
        nombre = input("Ingrese el nombre del usuario: ").strip()
        ok_nombre, motivo = validar_nombre(nombre)
        if not ok_nombre:
            print("El nombre no puede estar vacío.")
            return

        # Reto 2: evitar usuarios duplicados (comparación sin distinguir mayúsculas)
        if existe_usuario(nombre):
            print(f"El usuario '{nombre}' ya está registrado. No se guardó de nuevo.")
            return

        ok_edad, edad, motivo = validar_edad(input("Ingrese la edad del usuario: ").strip())
        if not ok_edad:
            if motivo == "edad negativa":
                print("La edad no puede ser negativa.")
            else:
                print("La edad debe ser numérica.")
            return

        # Reto 5: registrar fecha y hora de creación
        fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with open(ARCHIVO, "a", encoding="utf-8") as archivo:
            archivo.write(f"{nombre},{edad},{fecha_hora}\n")
        print("Usuario registrado exitosamente.")

    except ValueError:
        print("La edad debe ser numérica.")
    except PermissionError:
        print("No se tienen permisos para escribir en el archivo.")
    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


def mostrar_usuarios():
    """
    Lista todos los usuarios. (Reto 3) Valida cada línea: si una está
    mal formada, informa qué línea falla y continúa con las demás.
    """
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            lineas = archivo.readlines()

        if not any(linea.strip() for linea in lineas):
            print("No hay usuarios registrados.")
            return

        print("\nUsuarios registrados:")
        errores = 0
        for numero, linea in enumerate(lineas, start=1):
            if linea.strip() == "":
                continue
            usuario, motivo = analizar_linea(linea)
            if usuario is None:
                errores += 1
                print(f"  [Línea {numero}] formato inválido ({motivo}): {linea.strip()}")
                continue

            fecha = f", Registrado: {usuario['fecha']}" if usuario["fecha"] else ""
            print(f"  Nombre: {usuario['nombre']}, Edad: {usuario['edad']}{fecha}")

        if errores:
            print(f"\nSe encontraron {errores} línea(s) con problemas (se omitieron).")

    except FileNotFoundError:
        print("No se encontró el archivo de usuarios.")
    except PermissionError:
        print("No se tienen permisos para leer el archivo.")
    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


# =====================================================================
#  PARTE 2 — RETOS DE MEJORA
# =====================================================================
def existe_usuario(nombre):
    """Reto 2: indica si ya existe un usuario con ese nombre (ignora mayúsculas)."""
    nombre = nombre.strip().lower()
    return any(u["nombre"].lower() == nombre for u in cargar_usuarios())


def buscar_usuario():
    """Reto 1: busca un usuario por nombre y muestra sus datos."""
    nombre = input("Ingrese el nombre a buscar: ").strip().lower()
    if nombre == "":
        print("Debe ingresar un nombre para buscar.")
        return

    for usuario in cargar_usuarios():
        if usuario["nombre"].lower() == nombre:
            fecha = usuario["fecha"] if usuario["fecha"] else "no registrada"
            print("\nUsuario encontrado:")
            print(f"  Nombre: {usuario['nombre']}")
            print(f"  Edad: {usuario['edad']}")
            print(f"  Fecha de registro: {fecha}")
            return

    print(f"No se encontró ningún usuario con el nombre '{nombre}'.")


def procesar_archivo_con_errores():
    """
    Reto 4: lee un archivo de entrada (que puede contener errores) y separa
    los registros en dos archivos de salida:
      - usuarios_validos.txt  -> registros correctos
      - errores.txt           -> registros inválidos, con el motivo del error
    """
    ruta_entrada = input(
        "Nombre del archivo a procesar [Enter para 'entrada_con_errores.txt']: "
    ).strip()
    if ruta_entrada == "":
        ruta_entrada = "entrada_con_errores.txt"

    try:
        with open(ruta_entrada, "r", encoding="utf-8") as entrada:
            lineas = entrada.readlines()
    except FileNotFoundError:
        print(f"No se encontró el archivo '{ruta_entrada}'.")
        return
    except PermissionError:
        print(f"No se tienen permisos para leer '{ruta_entrada}'.")
        return
    except Exception as error:
        print(f"Ocurrió un error inesperado al leer el archivo: {error}")
        return

    validos = []
    invalidos = []
    for numero, linea in enumerate(lineas, start=1):
        if linea.strip() == "":
            continue
        usuario, motivo = analizar_linea(linea)
        if usuario is None:
            # Guardamos la línea original + el motivo para revisarla fácilmente
            invalidos.append(f"{linea.strip()}  -> {motivo}")
        else:
            validos.append(linea.strip())

    try:
        with open(ARCHIVO_VALIDOS, "w", encoding="utf-8") as salida_ok:
            salida_ok.write("\n".join(validos) + ("\n" if validos else ""))
        with open(ARCHIVO_ERRORES, "w", encoding="utf-8") as salida_err:
            salida_err.write("\n".join(invalidos) + ("\n" if invalidos else ""))
    except PermissionError:
        print("No se tienen permisos para escribir los archivos de salida.")
        return
    except Exception as error:
        print(f"Ocurrió un error inesperado al escribir los archivos: {error}")
        return

    print("\nProcesamiento completado:")
    print(f"  {len(validos)} registro(s) válido(s)  -> {ARCHIVO_VALIDOS}")
    print(f"  {len(invalidos)} registro(s) inválido(s) -> {ARCHIVO_ERRORES}")


# =====================================================================
#  RETOS OPCIONALES (puntos extra)
# =====================================================================
def contar_usuarios():
    """Cuenta cuántos usuarios válidos hay registrados."""
    total = len(cargar_usuarios())
    print(f"Hay {total} usuario(s) registrado(s).")


def eliminar_usuario():
    """Elimina un usuario por nombre, reescribiendo el archivo."""
    nombre = input("Ingrese el nombre del usuario a eliminar: ").strip().lower()
    if nombre == "":
        print("Debe ingresar un nombre.")
        return

    usuarios = cargar_usuarios()
    quedan = [u for u in usuarios if u["nombre"].lower() != nombre]

    if len(quedan) == len(usuarios):
        print(f"No se encontró ningún usuario con el nombre '{nombre}'.")
        return

    try:
        with open(ARCHIVO, "w", encoding="utf-8") as archivo:
            for u in quedan:
                fecha = u["fecha"] if u["fecha"] else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                archivo.write(f"{u['nombre']},{u['edad']},{fecha}\n")
        print(f"Usuario '{nombre}' eliminado correctamente.")
    except PermissionError:
        print("No se tienen permisos para escribir en el archivo.")
    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


def edad_promedio():
    """Calcula la edad promedio de los usuarios registrados."""
    usuarios = cargar_usuarios()
    if not usuarios:
        print("No hay usuarios registrados para calcular el promedio.")
        return
    promedio = sum(u["edad"] for u in usuarios) / len(usuarios)
    print(f"La edad promedio es {promedio:.1f} años.")


def ordenar_usuarios():
    """Muestra los usuarios ordenados por nombre o por edad."""
    usuarios = cargar_usuarios()
    if not usuarios:
        print("No hay usuarios registrados.")
        return

    criterio = input("Ordenar por (n)ombre o (e)dad: ").strip().lower()
    if criterio == "e":
        usuarios.sort(key=lambda u: u["edad"])
        titulo = "por edad"
    else:
        usuarios.sort(key=lambda u: u["nombre"].lower())
        titulo = "por nombre"

    print(f"\nUsuarios ordenados {titulo}:")
    for u in usuarios:
        print(f"  Nombre: {u['nombre']}, Edad: {u['edad']}")


# =====================================================================
#  MENÚ PRINCIPAL
# =====================================================================
def menu():
    opcion = ""
    while opcion != "9":
        print("\n ==== GESTIÓN DE USUARIOS ====")
        print("1. Registrar usuario")
        print("2. Mostrar usuarios")
        print("3. Buscar usuario")
        print("4. Procesar archivo con errores (separar buenos/malos)")
        print("5. Contar usuarios")
        print("6. Eliminar usuario")
        print("7. Calcular edad promedio")
        print("8. Ordenar usuarios")
        print("9. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            registrar_usuario()
        elif opcion == "2":
            mostrar_usuarios()
        elif opcion == "3":
            buscar_usuario()
        elif opcion == "4":
            procesar_archivo_con_errores()
        elif opcion == "5":
            contar_usuarios()
        elif opcion == "6":
            eliminar_usuario()
        elif opcion == "7":
            edad_promedio()
        elif opcion == "8":
            ordenar_usuarios()
        elif opcion == "9":
            print("Programa finalizado.")
        else:
            print("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    menu()
