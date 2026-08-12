Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "🚀 Complaint Management System with SQLite" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan

# Step 1: Install requirements
Write-Host "`n1️⃣ Installing Python dependencies..." -ForegroundColor Yellow
pip install flask flask-sqlalchemy python-dotenv

# Step 2: Remove old database if exists (optional)
Write-Host "`n2️⃣ Setting up database..." -ForegroundColor Yellow
if (Test-Path "instance/complaints.db") {
    Write-Host "   Database already exists at: instance/complaints.db" -ForegroundColor Gray
} else {
    Write-Host "   New database will be created on first run" -ForegroundColor Gray
}

# Step 3: Run Flask app
Write-Host "`n3️⃣ Starting Flask Application..." -ForegroundColor Green
Write-Host "   Press Ctrl+C to stop the application`n" -ForegroundColor Gray

python app.py