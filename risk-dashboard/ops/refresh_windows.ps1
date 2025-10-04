# Tableau Server Extract Refresh Script for Risk Dashboard (Windows PowerShell)
# This script refreshes Tableau extracts using tabcmd

param(
    [Parameter(Position=0)]
    [ValidateSet("refresh", "status", "publish", "help")]
    [string]$Command = "refresh",
    
    [Parameter(Position=1)]
    [string]$DatasourceFile = ""
)

# Configuration
$TABLEAU_SERVER_URL = if ($env:TABLEAU_SERVER_URL) { $env:TABLEAU_SERVER_URL } else { "https://your-tableau-server.com" }
$TABLEAU_USERNAME = if ($env:TABLEAU_USERNAME) { $env:TABLEAU_USERNAME } else { "your_username" }
$TABLEAU_PASSWORD = if ($env:TABLEAU_PASSWORD) { $env:TABLEAU_PASSWORD } else { "your_password" }
$TABLEAU_SITE_ID = if ($env:TABLEAU_SITE_ID) { $env:TABLEAU_SITE_ID } else { "your_site_id" }
$PROJECT_NAME = if ($env:PROJECT_NAME) { $env:PROJECT_NAME } else { "Risk Dashboard" }
$WORKBOOK_NAME = if ($env:WORKBOOK_NAME) { $env:WORKBOOK_NAME } else { "RealTimeRisk" }

# Logging
$LOG_FILE = "tableau_refresh.log"
$TIMESTAMP = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

# Function to log messages
function Write-Log {
    param([string]$Message)
    $LogEntry = "[$TIMESTAMP] $Message"
    Write-Host $LogEntry
    Add-Content -Path $LOG_FILE -Value $LogEntry
}

# Function to check if tabcmd is installed
function Test-Tabcmd {
    try {
        $null = Get-Command tabcmd -ErrorAction Stop
        Write-Log "tabcmd found in PATH"
        return $true
    }
    catch {
        Write-Log "ERROR: tabcmd is not installed or not in PATH"
        Write-Log "Please install Tableau Server Command Line Utility"
        return $false
    }
}

# Function to login to Tableau Server
function Connect-Tableau {
    Write-Log "Logging into Tableau Server..."
    
    try {
        $LoginResult = & tabcmd login --server $TABLEAU_SERVER_URL --username $TABLEAU_USERNAME --password $TABLEAU_PASSWORD --site $TABLEAU_SITE_ID
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Successfully logged into Tableau Server"
            return $true
        } else {
            Write-Log "ERROR: Failed to login to Tableau Server"
            return $false
        }
    }
    catch {
        Write-Log "ERROR: Failed to login to Tableau Server - $($_.Exception.Message)"
        return $false
    }
}

# Function to refresh extract
function Update-Extract {
    Write-Log "Starting extract refresh for workbook: $WORKBOOK_NAME"
    
    try {
        # Get the workbook ID
        $WorkbookInfo = & tabcmd get workbook $WORKBOOK_NAME --project $PROJECT_NAME --format csv
        if ($LASTEXITCODE -ne 0) {
            Write-Log "ERROR: Could not find workbook: $WORKBOOK_NAME"
            return $false
        }
        
        Write-Log "Found workbook: $WORKBOOK_NAME"
        
        # Refresh the extract
        $RefreshResult = & tabcmd refreshextracts --workbook $WORKBOOK_NAME --project $PROJECT_NAME
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Successfully refreshed extract for workbook: $WORKBOOK_NAME"
            return $true
        } else {
            Write-Log "ERROR: Failed to refresh extract for workbook: $WORKBOOK_NAME"
            return $false
        }
    }
    catch {
        Write-Log "ERROR: Failed to refresh extract - $($_.Exception.Message)"
        return $false
    }
}

# Function to publish updated datasource
function Publish-Datasource {
    param([string]$DatasourceFile)
    
    if (-not (Test-Path $DatasourceFile)) {
        Write-Log "ERROR: Datasource file not found: $DatasourceFile"
        return $false
    }
    
    Write-Log "Publishing datasource: $DatasourceFile"
    
    try {
        $PublishResult = & tabcmd publish $DatasourceFile --project $PROJECT_NAME --overwrite
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Successfully published datasource: $DatasourceFile"
            return $true
        } else {
            Write-Log "ERROR: Failed to publish datasource: $DatasourceFile"
            return $false
        }
    }
    catch {
        Write-Log "ERROR: Failed to publish datasource - $($_.Exception.Message)"
        return $false
    }
}

# Function to check extract status
function Get-ExtractStatus {
    Write-Log "Checking extract status..."
    
    try {
        $StatusResult = & tabcmd get extractstasks --project $PROJECT_NAME
        if ($LASTEXITCODE -eq 0) {
            Write-Log "Extract status retrieved successfully"
            return $true
        } else {
            Write-Log "ERROR: Failed to retrieve extract status"
            return $false
        }
    }
    catch {
        Write-Log "ERROR: Failed to retrieve extract status - $($_.Exception.Message)"
        return $false
    }
}

# Function to logout from Tableau Server
function Disconnect-Tableau {
    Write-Log "Logging out from Tableau Server..."
    try {
        & tabcmd logout
        Write-Log "Logged out from Tableau Server"
    }
    catch {
        Write-Log "Warning: Error during logout - $($_.Exception.Message)"
    }
}

# Function to show help
function Show-Help {
    Write-Host "Usage: .\refresh_windows.ps1 [refresh|status|publish|help] [datasource_file]"
    Write-Host ""
    Write-Host "Commands:"
    Write-Host "  refresh  - Refresh Tableau extracts (default)"
    Write-Host "  status   - Check extract status"
    Write-Host "  publish  - Publish datasource file"
    Write-Host "  help     - Show this help message"
    Write-Host ""
    Write-Host "Environment Variables:"
    Write-Host "  TABLEAU_SERVER_URL  - Tableau Server URL"
    Write-Host "  TABLEAU_USERNAME    - Tableau username"
    Write-Host "  TABLEAU_PASSWORD    - Tableau password"
    Write-Host "  TABLEAU_SITE_ID     - Tableau site ID"
    Write-Host "  PROJECT_NAME        - Tableau project name"
    Write-Host "  WORKBOOK_NAME       - Tableau workbook name"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\refresh_windows.ps1 refresh"
    Write-Host "  .\refresh_windows.ps1 status"
    Write-Host "  .\refresh_windows.ps1 publish datasource.tdsx"
}

# Main execution
function Start-RefreshProcess {
    Write-Log "Starting Tableau refresh process..."
    
    # Check prerequisites
    if (-not (Test-Tabcmd)) {
        exit 1
    }
    
    # Login to Tableau Server
    if (-not (Connect-Tableau)) {
        exit 1
    }
    
    # Refresh extract
    if (-not (Update-Extract)) {
        Disconnect-Tableau
        exit 1
    }
    
    # Check extract status
    Get-ExtractStatus
    
    # Logout
    Disconnect-Tableau
    
    Write-Log "Tableau refresh process completed successfully"
}

# Handle script arguments
switch ($Command) {
    "refresh" {
        Start-RefreshProcess
    }
    "status" {
        if (-not (Test-Tabcmd)) { exit 1 }
        Connect-Tableau
        Get-ExtractStatus
        Disconnect-Tableau
    }
    "publish" {
        if ([string]::IsNullOrEmpty($DatasourceFile)) {
            Write-Log "ERROR: Please provide datasource file path"
            Write-Log "Usage: .\refresh_windows.ps1 publish <datasource_file>"
            exit 1
        }
        if (-not (Test-Tabcmd)) { exit 1 }
        Connect-Tableau
        Publish-Datasource $DatasourceFile
        Disconnect-Tableau
    }
    "help" {
        Show-Help
    }
    default {
        Write-Log "ERROR: Unknown command: $Command"
        Write-Log "Use '.\refresh_windows.ps1 help' for usage information"
        exit 1
    }
}
