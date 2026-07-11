$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

Start-Process "http://127.0.0.1:8000/dashboard"
Start-Process "http://127.0.0.1:8000/docs"
Start-Process "http://127.0.0.1:8000/"
Start-Process "http://127.0.0.1:8000/health"
Start-Process "http://127.0.0.1:5555"
Start-Process "http://127.0.0.1:15672"
Start-Process "http://127.0.0.1:8081/db/todo_db/todos"
