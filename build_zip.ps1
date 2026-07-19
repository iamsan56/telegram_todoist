$ErrorActionPreference = "Stop"

Write-Host "Cleaning up previous builds..."
if (Test-Path -Path "package") { Remove-Item -Path "package" -Recurse -Force }
if (Test-Path -Path "deployment.zip") { Remove-Item -Path "deployment.zip" -Force }

Write-Host "Creating package directory..."
New-Item -ItemType Directory -Path "package" | Out-Null

Write-Host "Installing dependencies (requests only - boto3 is built into Lambda)..."
pip install requests -t package --quiet

Write-Host "Copying source files..."
Copy-Item "lambda_function.py" -Destination "package"
Copy-Item "database_dynamo.py" -Destination "package"

Write-Host "Zipping the package..."
Compress-Archive -Path "package\*" -DestinationPath "deployment.zip"

Write-Host "Cleaning up package folder..."
Remove-Item -Path "package" -Recurse -Force

$size = (Get-Item "deployment.zip").length / 1KB
Write-Host "Success! deployment.zip is ready ($([math]::Round($size))KB) to be uploaded to AWS Lambda."
