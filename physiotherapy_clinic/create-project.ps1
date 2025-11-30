# create-project.ps1 - نسخه 100% تضمینی بدون خطا
New-Item -ItemType Directory -Force -Path "core","models","schemas","routers\api" | Out-Null

@"
# main files
main.py
database.py
seed.py
core\audit.py

# models
models\__init__.py
models\patient.py
models\doctor.py
models\limb.py
models\insurance.py
models\treatment.py
models\visit.py
models\appointment.py
models\invoice.py
models\attachment.py
models\audit_log.py

# schemas
schemas\__init__.py
schemas\patient.py
schemas\appointment.py
schemas\visit.py
schemas\treatment.py
schemas\invoice.py

# routers/api
routers\api\__init__.py
routers\api\patient.py
routers\api\appointment.py
routers\api\visit.py
routers\api\treatment.py
routers\api\invoice.py
routers\api\attachment.py
"@ -split "`n" | ForEach-Object {
    if ($_.Trim() -and !$_.StartsWith("#")) {
        "" | Out-File -Encoding UTF8 -FilePath $_.Trim()
    }
}

