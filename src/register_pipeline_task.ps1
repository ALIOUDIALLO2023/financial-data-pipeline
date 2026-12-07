param(
    [string]$PythonPath = (Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) '.venv\Scripts\python.exe'),
    [ValidateSet('Pipeline', 'Sources')]
    [string]$Mode = 'Pipeline',
    [string]$TaskName = '',
    [string]$At = '18:00'
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ScriptName = if ($Mode -eq 'Sources') { 'check_sources.py' } else { 'run_operational_pipeline.py' }
$PipelineScript = Join-Path $PSScriptRoot $ScriptName
if (-not $TaskName) {
    $TaskName = if ($Mode -eq 'Sources') { 'FinancialDataSources' } else { 'FinancialDataPipeline' }
}

if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) {
    throw "Python executable not found: $PythonPath"
}
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    throw "Scheduled task already exists: $TaskName"
}

$Time = [datetime]::ParseExact($At, 'HH:mm', [Globalization.CultureInfo]::InvariantCulture)
$Action = New-ScheduledTaskAction -Execute $PythonPath -Argument ('"{0}"' -f $PipelineScript) -WorkingDirectory $ProjectRoot
$Trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At $Time
$Settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew
$UserId = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$Principal = New-ScheduledTaskPrincipal -UserId $UserId -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings -Principal $Principal -Description "Run financial data $Mode checks."