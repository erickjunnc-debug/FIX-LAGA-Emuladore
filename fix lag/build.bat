@echo off
setlocal enabledelayedexpansion
title COMPILADOR FIX CHARQUI v15.0
color 0A
cls

:: Configuración de colores ANSI (opcional)
set "GREEN=[92m"
set "RED=[91m"
set "YELLOW=[93m"
set "CYAN=[96m"
set "RESET=[0m"

echo ========================================
echo    FIX CHARQUI - COMPILADOR PROFESIONAL
echo    Versión 15.0 MEJORADA
echo ========================================
echo.

:: ============================================================================
:: FUNCIONES
:: ============================================================================
:print_status
echo [!] %~1
exit /b

:print_success
echo [✅] %~1
exit /b

:print_error
echo [❌] %~1
exit /b

:print_warning
echo [⚠️] %~1
exit /b

:print_step
echo.
echo [%~1] %~2
exit /b

:check_error
if %errorlevel% neq 0 (
    call :print_error "%~1"
    if "%~2"=="pause" pause
    exit /b 1
)
exit /b 0

:: ============================================================================
:: VERIFICAR ADMINISTRADOR
:: ============================================================================
call :print_step "1/8" "Verificando permisos de administrador..."
net session >nul 2>&1
if %errorlevel% neq 0 (
    call :print_error "Este script necesita permisos de administrador"
    call :print_warning "Ejecuta como Administrador (clic derecho -> Ejecutar como administrador)"
    pause
    exit /b 1
)
call :print_success "Permisos de administrador OK"
echo.

:: ============================================================================
:: VERIFICAR PYTHON
:: ============================================================================
call :print_step "2/8" "Verificando Python..."

:: Buscar Python en diferentes ubicaciones
set "PYTHON_PATH="
for %%p in (python python3 py) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "tokens=*" %%i in ('where %%p 2^>nul') do (
            set "PYTHON_PATH=%%i"
            goto :python_found
        )
    )
)

:python_found
if not defined PYTHON_PATH (
    call :print_error "Python no encontrado en el sistema"
    echo.
    echo Soluciones:
    echo   1. Instalar Python desde https://www.python.org/downloads/
    echo   2. Asegurar que Python esté en el PATH
    echo   3. Reiniciar la terminal después de instalar
    echo.
    pause
    exit /b 1
)

%PYTHON_PATH% --version 2>nul
if errorlevel 1 (
    call :print_error "Error al ejecutar Python"
    pause
    exit /b 1
)
call :print_success "Python encontrado: %PYTHON_PATH%"
echo.

:: ============================================================================
:: INSTALAR DEPENDENCIAS
:: ============================================================================
call :print_step "3/8" "Instalando/Actualizando dependencias..."

:: Crear archivo de requisitos
echo Creando requirements.txt...
(
echo psutil>=5.9.0
echo pynput>=1.7.6
echo pywin32>=306
echo Pillow>=10.0.0
echo pyinstaller>=6.0.0
echo requests>=2.31.0
echo colorama>=0.4.6
) > requirements.txt

:: Instalar dependencias con progreso
echo Instalando dependencias...
%PYTHON_PATH% -m pip install --upgrade pip --quiet
if errorlevel 1 (
    call :print_warning "Error al actualizar pip, continuando..."
)

:: Instalar con requirements.txt
%PYTHON_PATH% -m pip install -r requirements.txt --quiet --no-cache-dir
if errorlevel 1 (
    call :print_error "Error al instalar dependencias"
    call :print_warning "Intentando instalación individual..."
    
    :: Intentar instalación individual
    %PYTHON_PATH% -m pip install psutil pynput pywin32 Pillow pyinstaller --quiet
    if errorlevel 1 (
        call :print_error "Fallo total en instalación de dependencias"
        pause
        exit /b 1
    )
)

:: Verificar instalación
%PYTHON_PATH% -c "import psutil, pynput, win32api, PIL, PyInstaller" 2>nul
if errorlevel 1 (
    call :print_warning "Algunas dependencias no se cargaron correctamente"
) else (
    call :print_success "Todas las dependencias instaladas correctamente"
)
echo.

:: ============================================================================
:: VERIFICAR ARCHIVO MAIN.PY
:: ============================================================================
call :print_step "4/8" "Verificando archivo fuente..."

if not exist "main.py" (
    call :print_error "No se encuentra main.py en el directorio actual"
    echo.
    echo Por favor, asegura que main.py esté en la misma carpeta que este script
    echo Directorio actual: %cd%
    echo.
    pause
    exit /b 1
)

:: Verificar sintaxis básica
%PYTHON_PATH% -m py_compile main.py 2>nul
if errorlevel 1 (
    call :print_warning "Posibles errores de sintaxis en main.py"
    call :print_warning "El código se compilará de todas formas, pero revisa posibles errores"
) else (
    call :print_success "Archivo main.py verificado"
)
echo.

:: ============================================================================
:: CREAR ICONO MEJORADO
:: ============================================================================
call :print_step "5/8" "Creando icono personalizado..."

:: Usar Python para crear un icono más profesional
%PYTHON_PATH% -c "from PIL import Image, ImageDraw, ImageFont; import math; img = Image.new('RGBA', (256,256), (0,0,0,0)); draw = ImageDraw.Draw(img); draw.ellipse([20,20,236,236], fill=(220,40,40,255)); draw.ellipse([40,40,216,216], fill=(180,30,30,255)); draw.rectangle([100,80,156,176], fill=(255,255,255,255)); draw.rectangle([80,100,176,156], fill=(255,255,255,255)); draw.ellipse([100,100,156,156], fill=(220,40,40,255)); img.save('icono.ico', format='ICO', sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])" 2>nul

if not exist "icono.ico" (
    call :print_warning "No se pudo crear icono personalizado, usando icono por defecto"
    :: Crear icono simple como fallback
    %PYTHON_PATH% -c "from PIL import Image, ImageDraw; i=Image.new('RGBA',(256,256),(220,40,40,255)); d=ImageDraw.Draw(i); d.rectangle([100,80,156,176],fill='white'); d.rectangle([80,100,176,156],fill='white'); i.save('icono.ico')" 2>nul
) else (
    call :print_success "Icono creado exitosamente"
)
echo.

:: ============================================================================
:: CREAR VERSION INFO
:: ============================================================================
call :print_step "6/8" "Creando información de versión..."

:: Obtener fecha actual
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set "datetime=%%I"
set "YEAR=%datetime:~0,4%"
set "MONTH=%datetime:~4,2%"
set "DAY=%datetime:~6,2%"

:: Crear version.txt mejorado
(
echo # UTF-8
echo VSVersionInfo^(
echo   ffi=FixedFileInfo^(
echo     filevers=(15, 0, 0, 0^),
echo     prodvers=(15, 0, 0, 0^),
echo     mask=0x3f,
echo     flags=0x0,
echo     OS=0x40004,
echo     fileType=0x1,
echo     subtype=0x0,
echo     date=(0, 0^)
echo     ^),
echo   kids=[
echo     StringFileInfo^(
echo       [
echo       StringTable^(
echo         u'040904B0',
echo         [StringStruct(u'CompanyName', u'FIX CHARQUI'^),
echo         StringStruct(u'FileDescription', u'Control de Internet Profesional v15.0'^),
echo         StringStruct(u'FileVersion', u'15.0.0.0'^),
echo         StringStruct(u'InternalName', u'FIXCHARQUI'^),
echo         StringStruct(u'LegalCopyright', u'© %YEAR% FIX CHARQUI'^),
echo         StringStruct(u'OriginalFilename', u'FIXCHARQUI.exe'^),
echo         StringStruct(u'ProductName', u'FIX CHARQUI'^),
echo         StringStruct(u'ProductVersion', u'15.0.0.0'^),
echo         StringStruct(u'Comments', u'Compilado el %DAY%/%MONTH%/%YEAR%'^),
echo         StringStruct(u'Website', u'https://github.com'^)]^)
echo       ]^),
echo     VarFileInfo([VarStruct(u'Translation', [1033, 1200]^)]^)
echo   ]
echo ^)
) > version.txt

if exist "version.txt" (
    call :print_success "Información de versión creada"
) else (
    call :print_warning "No se pudo crear version.txt"
)
echo.

:: ============================================================================
:: COMPILAR EJECUTABLE
:: ============================================================================
call :print_step "7/8" "Compilando ejecutable (esto puede tomar varios minutos)..."

:: Limpiar compilaciones previas
if exist "dist" rmdir /s /q dist >nul 2>&1
if exist "build" rmdir /s /q build >nul 2>&1
if exist "*.spec" del /q *.spec >nul 2>&1

:: Opciones de compilación optimizadas
set "PYINSTALLER_OPTS=--onefile --windowed --noconfirm --clean"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --name=FIXCHARQUI"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --icon=icono.ico"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --uac-admin"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --version-file=version.txt"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --add-data=icono.ico;."

:: Hidden imports mejorados
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=pynput.keyboard._win32"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=pynput.mouse._win32"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=win32api"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=win32con"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=win32process"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=win32security"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --hidden-import=psutil._psutil_windows"

:: Optimizaciones
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --strip"
set "PYINSTALLER_OPTS=%PYINSTALLER_OPTS% --noupx"  :: UPX a veces causa problemas

:: Ejecutar compilación
echo Iniciando PyInstaller...
%PYTHON_PATH% -m PyInstaller %PYINSTALLER_OPTS% main.py

if errorlevel 1 (
    call :print_error "Falló la compilación del ejecutable"
    echo.
    echo Posibles causas:
    echo   - Errores de sintaxis en main.py
    echo   - Dependencias faltantes
    echo   - Espacio insuficiente en disco
    echo.
    pause
    exit /b 1
)

:: Verificar que se creó el ejecutable
if not exist "dist\FIXCHARQUI.exe" (
    call :print_error "No se encontró el ejecutable generado"
    pause
    exit /b 1
)

call :print_success "Compilación completada exitosamente"
echo.

:: ============================================================================
:: OPTIMIZAR Y COMPRIMIR
:: ============================================================================
call :print_step "8/8" "Optimizando y comprimiendo..."

:: Obtener tamaño del ejecutable
for %%A in ("dist\FIXCHARQUI.exe") do set "size=%%~zA"
set /a "size_mb=%size% / 1048576"

:: Intentar comprimir con UPX si está disponible
where upx >nul 2>&1
if errorlevel 1 (
    call :print_warning "UPX no encontrado, omitiendo compresión"
) else (
    echo Comprimiendo con UPX...
    upx --best --compress-icons=0 "dist\FIXCHARQUI.exe" >nul 2>&1
    if errorlevel 1 (
        call :print_warning "No se pudo comprimir el ejecutable"
    ) else (
        :: Recalcular tamaño después de UPX
        for %%A in ("dist\FIXCHARQUI.exe") do set "size=%%~zA"
        set /a "size_mb=%size% / 1048576"
        call :print_success "Ejecutable comprimido exitosamente"
    )
)
echo.

:: ============================================================================
:: LIMPIEZA FINAL
:: ============================================================================
call :print_step "FINAL" "Limpiando archivos temporales..."

:: Eliminar archivos temporales
if exist "build" rmdir /s /q build >nul 2>&1
if exist "*.spec" del /q *.spec >nul 2>&1
if exist "icono.ico" del /q icono.ico >nul 2>&1
if exist "version.txt" del /q version.txt >nul 2>&1
if exist "requirements.txt" del /q requirements.txt >nul 2>&1
if exist "main.spec" del /q main.spec >nul 2>&1

:: Limpiar cache de Python
%PYTHON_PATH% -c "import shutil; import os; [shutil.rmtree(os.path.join(root, '__pycache__')) for root, dirs, files in os.walk('.') if '__pycache__' in dirs]" 2>nul

call :print_success "Limpieza completada"
echo.

:: ============================================================================
:: RESULTADO FINAL
:: ============================================================================
echo ========================================
echo    ✅ COMPILACIÓN EXITOSA v15.0
echo ========================================
echo.
echo 📁 EJECUTABLE CREADO:
echo    %cd%\dist\FIXCHARQUI.exe
echo.
echo 📊 ESTADÍSTICAS:
echo    • Tamaño: %size_mb% MB
echo    • Versión: 15.0.0.0
echo    • Fecha: %DAY%/%MONTH%/%YEAR%
echo.
echo 🚀 CARACTERÍSTICAS:
echo    • Modo administrador integrado
echo    • Interfaz profesional
echo    • Control total de internet
echo    • Hotkeys personalizables
echo.
echo 📝 NOTAS:
echo    • Ejecuta siempre como administrador
echo    • Compatible con Windows 10/11
echo    • No requiere Python instalado
echo.
echo ========================================
echo.
echo ¿Deseas abrir la carpeta de destino? (S/N)
choice /n /c:SN
if errorlevel 2 goto :end
explorer "%~dp0dist"
echo.

:end
pause
exit /b 0