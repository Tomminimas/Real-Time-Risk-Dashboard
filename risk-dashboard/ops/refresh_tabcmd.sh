#!/bin/bash
# Tableau Server Extract Refresh Script for Risk Dashboard
# This script refreshes Tableau extracts using tabcmd

# Configuration
TABLEAU_SERVER_URL="${TABLEAU_SERVER_URL:-https://your-tableau-server.com}"
TABLEAU_USERNAME="${TABLEAU_USERNAME:-your_username}"
TABLEAU_PASSWORD="${TABLEAU_PASSWORD:-your_password}"
TABLEAU_SITE_ID="${TABLEAU_SITE_ID:-your_site_id}"
PROJECT_NAME="${PROJECT_NAME:-Risk Dashboard}"
WORKBOOK_NAME="${WORKBOOK_NAME:-RealTimeRisk}"

# Logging
LOG_FILE="tableau_refresh.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Function to log messages
log_message() {
    echo "[$TIMESTAMP] $1" | tee -a "$LOG_FILE"
}

# Function to check if tabcmd is installed
check_tabcmd() {
    if ! command -v tabcmd &> /dev/null; then
        log_message "ERROR: tabcmd is not installed or not in PATH"
        log_message "Please install Tableau Server Command Line Utility"
        exit 1
    fi
}

# Function to login to Tableau Server
login_tableau() {
    log_message "Logging into Tableau Server..."
    
    if tabcmd login --server "$TABLEAU_SERVER_URL" \
                    --username "$TABLEAU_USERNAME" \
                    --password "$TABLEAU_PASSWORD" \
                    --site "$TABLEAU_SITE_ID"; then
        log_message "Successfully logged into Tableau Server"
        return 0
    else
        log_message "ERROR: Failed to login to Tableau Server"
        return 1
    fi
}

# Function to refresh extract
refresh_extract() {
    log_message "Starting extract refresh for workbook: $WORKBOOK_NAME"
    
    # Get the workbook ID
    WORKBOOK_ID=$(tabcmd get workbook "$WORKBOOK_NAME" --project "$PROJECT_NAME" --format csv | grep "$WORKBOOK_NAME" | cut -d',' -f1)
    
    if [ -z "$WORKBOOK_ID" ]; then
        log_message "ERROR: Could not find workbook: $WORKBOOK_NAME"
        return 1
    fi
    
    log_message "Found workbook ID: $WORKBOOK_ID"
    
    # Refresh the extract
    if tabcmd refreshextracts --workbook "$WORKBOOK_NAME" --project "$PROJECT_NAME"; then
        log_message "Successfully refreshed extract for workbook: $WORKBOOK_NAME"
        return 0
    else
        log_message "ERROR: Failed to refresh extract for workbook: $WORKBOOK_NAME"
        return 1
    fi
}

# Function to publish updated datasource
publish_datasource() {
    local datasource_file="$1"
    
    if [ ! -f "$datasource_file" ]; then
        log_message "ERROR: Datasource file not found: $datasource_file"
        return 1
    fi
    
    log_message "Publishing datasource: $datasource_file"
    
    if tabcmd publish "$datasource_file" --project "$PROJECT_NAME" --overwrite; then
        log_message "Successfully published datasource: $datasource_file"
        return 0
    else
        log_message "ERROR: Failed to publish datasource: $datasource_file"
        return 1
    fi
}

# Function to check extract status
check_extract_status() {
    log_message "Checking extract status..."
    
    if tabcmd get extractstasks --project "$PROJECT_NAME"; then
        log_message "Extract status retrieved successfully"
        return 0
    else
        log_message "ERROR: Failed to retrieve extract status"
        return 1
    fi
}

# Function to logout from Tableau Server
logout_tableau() {
    log_message "Logging out from Tableau Server..."
    tabcmd logout
    log_message "Logged out from Tableau Server"
}

# Main execution
main() {
    log_message "Starting Tableau refresh process..."
    
    # Check prerequisites
    check_tabcmd
    
    # Login to Tableau Server
    if ! login_tableau; then
        exit 1
    fi
    
    # Refresh extract
    if ! refresh_extract; then
        logout_tableau
        exit 1
    fi
    
    # Check extract status
    check_extract_status
    
    # Logout
    logout_tableau
    
    log_message "Tableau refresh process completed successfully"
}

# Handle script arguments
case "${1:-refresh}" in
    "refresh")
        main
        ;;
    "status")
        check_tabcmd
        login_tableau
        check_extract_status
        logout_tableau
        ;;
    "publish")
        if [ -z "$2" ]; then
            log_message "ERROR: Please provide datasource file path"
            log_message "Usage: $0 publish <datasource_file>"
            exit 1
        fi
        check_tabcmd
        login_tableau
        publish_datasource "$2"
        logout_tableau
        ;;
    "help")
        echo "Usage: $0 [refresh|status|publish|help]"
        echo ""
        echo "Commands:"
        echo "  refresh  - Refresh Tableau extracts (default)"
        echo "  status   - Check extract status"
        echo "  publish  - Publish datasource file"
        echo "  help     - Show this help message"
        echo ""
        echo "Environment Variables:"
        echo "  TABLEAU_SERVER_URL  - Tableau Server URL"
        echo "  TABLEAU_USERNAME    - Tableau username"
        echo "  TABLEAU_PASSWORD    - Tableau password"
        echo "  TABLEAU_SITE_ID     - Tableau site ID"
        echo "  PROJECT_NAME        - Tableau project name"
        echo "  WORKBOOK_NAME       - Tableau workbook name"
        ;;
    *)
        log_message "ERROR: Unknown command: $1"
        log_message "Use '$0 help' for usage information"
        exit 1
        ;;
esac
