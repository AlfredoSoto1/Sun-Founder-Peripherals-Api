# Sun-Founder Peripherals API

## Run from a terminal

Use the commands for your operating system from the project root. These commands create a Python 3.14 virtual environment, install the dependencies, and start the development server.

### Windows (PowerShell)

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

If you use Command Prompt instead of PowerShell, activate with `.venv\Scripts\activate.bat`.

### macOS

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

### Linux

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

The API is available at <http://127.0.0.1:8000>. Interactive API documentation is available at <http://127.0.0.1:8000/docs>.

### Session ownership

The API allows one client IP to hold the active session at a time. `POST /sessions/acquire` succeeds only when no IP currently owns the session; another acquire request receives `401 Unauthorized`, including one from the current owner. `GET /pictures/{picture_id}` and `DELETE /sessions/drop` require the request IP to own the active session. Requests from other IPs, requests without a client IP, and drops when no session is active receive `401 Unauthorized`.

### Peripheral endpoints

All peripheral endpoints require the active session owner. Camera image retrieval is `GET /pictures/{picture_id}`. Robot operations are `POST /robot/reset` and `POST /robot/coordinates` with an `x` and `y` JSON body. Read the ultrasonic sensor with `GET /ultrasonic/read`; set an active buzzer with `PUT /buzzer` and an `active` boolean JSON body; open and close the servo gate with `POST /gate/open` and `POST /gate/close`. The hardware routes return `503 Service Unavailable` until their Raspberry Pi GPIO adapters are configured.

### Raspberry Pi 5 GPIO setup

On Raspberry Pi OS, install the native build prerequisites for `lgpio` before installing the Python requirements:

```bash
sudo apt update
sudo apt install python3-dev swig liblgpio-dev
python -m pip install -r requirements.txt
```

The hardware module configures GPIO Zero to use the `lgpio` pin factory. Call `configure_gpio()` before creating GPIO devices. Raspberry Pi OS provides GPIO Zero, and GPIO Zero documents `lgpio` as the working pin factory for Raspberry Pi 5.

## Run from VS Code

1. Open this project folder in VS Code.
2. Run **Python: Select Interpreter** from the Command Palette and select `.venv\Scripts\python.exe` on Windows or `.venv/bin/python` on macOS and Linux.
3. If dependencies are not installed in that environment, open the integrated terminal and run `python -m pip install -r requirements.txt`.
4. Open **Run and Debug**, select **FastAPI: backend.main**, and press **F5**.

The launch configuration explicitly uses `.venv` (`Scripts/python.exe` on Windows or `bin/python` on macOS and Linux). It will not fall back to a system Python if that environment is missing. The configuration runs Uvicorn without auto-reload so the VS Code debugger can attach directly to the server process.
