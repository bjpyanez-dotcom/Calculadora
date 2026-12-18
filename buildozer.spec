[app]

# Título de tu aplicación
title = Calculadora

# Nombre del paquete
package.name = calculadora

# Dominio del paquete (necesario para Android)
package.domain = org.test

# Carpeta donde está main.py
source.dir = .

# Extensiones de archivos que se incluirán en el APK
source.include_exts = py,png,jpg,kv,atlas

# Versión de tu app
version = 0.1

# Librerías necesarias (si usas kivymd o requests, agrégalas separadas por coma)
requirements = python3,kivy

# Ícono de la aplicación
icon.filename = %(source.dir)s/calculadora.png

# Orientación de la pantalla (portrait = vertical, landscape = horizontal)
orientation = portrait

# Pantalla completa (0 = con barra de estado arriba, 1 = pantalla completa)
fullscreen = 0

# Configuración de Android (versiones estables compatibles con Java 17)
android.api = 34
android.minapi = 21
android.ndk = 25b
android.sdk_build_tools = 34.0.0
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]

# Nivel de detalle en los registros (2 = detallado para ver errores si ocurren)
log_level = 2

# Mostrar advertencia si se ejecuta como root (0 = desactivado)
warn_on_root = 0
