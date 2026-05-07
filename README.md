# Trabajo Práctico Nro 2 - Inteligencia Artificial

El chatbot esta creado usando la herramienta
[Rasa](https://github.com/rasahq/rasa).
El sistema corresponde a un **Librería**, por lo cual solo contesta mensajes referentes a libros, en específico las acciones de:

1. Buscar un libro por título
2. Buscar libros por autor

## Que hace

- saluda y se despide
- busca un libro por titulo usando Open Library
- busca libros de un autor usando Open Library
- reconoce `chitchat`
- maneja `fallback`
- maneja `no-input` con timeout de 30 segundos cuando el bot queda esperando un dato

## Instalacion recomendada en Windows

### Paso 1. Instalar Git

Si no tenes Git instalado, descargalo desde:

- [https://git-scm.com/download/win](https://git-scm.com/download/win)

Despues de instalarlo, cerrá y abrí nuevamente la terminal.

Verificá que funcione con:

```powershell
git --version
```

### Paso 2. Clonar el repositorio

Parate en la carpeta donde quieras guardar el proyecto y clonalo:

```powershell
git clone <URL_DEL_REPOSITORIO>
cd chatbot-code
```

### Paso 3. Instalar Python 3.10

Este proyecto debe ejecutarse con Python 3.10.

Si no lo tenes instalado, en Windows podés instalarlo con `winget`:

```powershell
winget install -e --id Python.Python.3.10
```

Cuando termine la instalación, cerrá y abrí nuevamente PowerShell.

Verificá que Python 3.10 haya quedado disponible:

```powershell
py --list
py -3.10 --version
```

### Paso 4. Crear el entorno virtual

Desde la carpeta del proyecto, creá un entorno virtual usando Python 3.10:

```powershell
py -3.10 -m venv .venv
```

### Paso 5. Activar el entorno virtual

Activá el entorno virtual con:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la ejecución de scripts, ejecutá primero este comando y luego activá nuevamente el entorno:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Si salió bien, la terminal debería mostrar el prefijo `.venv` al comienzo de la línea.

### Paso 6. Actualizar pip

Con el entorno virtual activado, actualizá `pip`:

```powershell
python -m pip install --upgrade pip
```

### Paso 7. Instalar las dependencias del proyecto

Instalá las dependencias necesarias para correr Rasa y el action server:

```powershell
pip install -r requirements.txt
```

### Paso 8. Verificar que Rasa quedó instalado

Verificá la instalación con:

```powershell
python --version
rasa --version
```

`python --version` debe mostrar una versión `3.10.x`.

### Paso 9. Entrenar el modelo

Antes de ejecutar el chatbot, entrená el modelo:

```powershell
rasa train
```

Este paso genera el modelo dentro de la carpeta `models/`.

### Paso 10. Levantar el action server

Abrí una primera terminal en la carpeta del proyecto, activá el entorno virtual y ejecutá:

```powershell
.\.venv\Scripts\Activate.ps1
rasa run actions
```

Dejá esa terminal abierta.

### Paso 11. Levantar el chatbot en consola

Abrí una segunda terminal en la carpeta del proyecto, activá el entorno virtual y ejecutá:

```powershell
.\.venv\Scripts\Activate.ps1
rasa shell
```

### Paso 12. Probar el sistema

Una vez levantado el chatbot, podés probar mensajes como:

```text
hola
quiero buscar un libro
Rayuela
mostrame libros de Borges
como estas
chau
```

## Ejecucion

Resumen rapido del orden correcto:

1. instalar Python 3.10
2. crear y activar el entorno virtual
3. instalar dependencias
4. ejecutar `rasa train`
5. ejecutar `rasa run actions` en una terminal
6. ejecutar `rasa shell` en otra terminal

## Estructura

- `config.yml`: pipeline NLU y policies
- `domain.yml`: intents, slots, respuestas y acciones
- `data/`: ejemplos NLU, reglas e historias
- `actions/actions.py`: integracion con Open Library y timeout
- `endpoints.yml`: conexion con el action server
