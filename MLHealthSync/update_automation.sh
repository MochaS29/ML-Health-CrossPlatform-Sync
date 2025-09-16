#!/bin/bash

# ML Health Cross-Platform Update Automation
# Ensures simultaneous updates to both iOS and Android apps

set -e

# Configuration
IOS_PROJECT="/Users/mocha/Development/iOS-Apps/HealthTracker"
ANDROID_PROJECT="/Users/mocha/Development/Android-Apps/MLHealthAndroid"
SYNC_DIR="/Users/mocha/Development/CrossPlatform-Sync/MLHealthSync"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}ML Health Cross-Platform Update System${NC}"
echo "================================================"

# Function to check git status
check_git_status() {
    local project_dir=$1
    local project_name=$2
    
    echo -e "\n${YELLOW}Checking $project_name git status...${NC}"
    cd "$project_dir"
    
    if [[ -n $(git status -s) ]]; then
        echo -e "${RED}Uncommitted changes in $project_name!${NC}"
        git status -s
        return 1
    fi
    
    echo -e "${GREEN}$project_name is clean${NC}"
    return 0
}

# Function to create feature branch
create_feature_branch() {
    local branch_name=$1
    
    echo -e "\n${YELLOW}Creating feature branch: $branch_name${NC}"
    
    # iOS
    cd "$IOS_PROJECT"
    git checkout -b "$branch_name"
    
    # Android
    cd "$ANDROID_PROJECT"
    git checkout -b "$branch_name"
    
    echo -e "${GREEN}Feature branches created${NC}"
}

# Function to apply update to iOS
update_ios() {
    local update_type=$1
    local file_path=$2
    local changes=$3
    
    echo -e "\n${YELLOW}Updating iOS: $file_path${NC}"
    cd "$IOS_PROJECT"
    
    case $update_type in
        "model")
            echo "Updating iOS model..."
            ;;
        "view")
            echo "Updating iOS view..."
            ;;
        "feature")
            echo "Adding iOS feature..."
            ;;
    esac
    
    # Apply changes (simplified - in reality would use proper code transformation)
    echo "$changes" >> "$file_path"
    
    echo -e "${GREEN}iOS updated${NC}"
}

# Function to apply update to Android
update_android() {
    local update_type=$1
    local file_path=$2
    local changes=$3
    
    echo -e "\n${YELLOW}Updating Android: $file_path${NC}"
    cd "$ANDROID_PROJECT"
    
    case $update_type in
        "model")
            echo "Updating Android model..."
            ;;
        "view")
            echo "Updating Android view..."
            ;;
        "feature")
            echo "Adding Android feature..."
            ;;
    esac
    
    # Apply changes (simplified - in reality would use proper code transformation)
    echo "$changes" >> "$file_path"
    
    echo -e "${GREEN}Android updated${NC}"
}

# Function to run tests
run_tests() {
    echo -e "\n${YELLOW}Running tests...${NC}"
    
    # iOS tests
    echo "Running iOS tests..."
    cd "$IOS_PROJECT"
    if command -v xcodebuild &> /dev/null; then
        xcodebuild test \
            -scheme HealthTracker \
            -destination 'platform=iOS Simulator,name=iPhone 15' \
            -quiet || echo -e "${RED}iOS tests failed${NC}"
    fi
    
    # Android tests
    echo "Running Android tests..."
    cd "$ANDROID_PROJECT"
    ./gradlew test || echo -e "${RED}Android tests failed${NC}"
    
    echo -e "${GREEN}Tests complete${NC}"
}

# Function to commit changes
commit_changes() {
    local commit_message=$1
    
    echo -e "\n${YELLOW}Committing changes...${NC}"
    
    # iOS
    cd "$IOS_PROJECT"
    git add -A
    git commit -m "$commit_message" -m "Cross-platform sync: $TIMESTAMP"
    
    # Android
    cd "$ANDROID_PROJECT"
    git add -A
    git commit -m "$commit_message" -m "Cross-platform sync: $TIMESTAMP"
    
    echo -e "${GREEN}Changes committed${NC}"
}

# Function to create pull requests
create_pull_requests() {
    local branch_name=$1
    local pr_title=$2
    local pr_body=$3
    
    echo -e "\n${YELLOW}Creating pull requests...${NC}"
    
    # iOS PR
    cd "$IOS_PROJECT"
    if command -v gh &> /dev/null; then
        gh pr create \
            --title "$pr_title (iOS)" \
            --body "$pr_body" \
            --label "cross-platform-sync"
    fi
    
    # Android PR
    cd "$ANDROID_PROJECT"
    if command -v gh &> /dev/null; then
        gh pr create \
            --title "$pr_title (Android)" \
            --body "$pr_body" \
            --label "cross-platform-sync"
    fi
    
    echo -e "${GREEN}Pull requests created${NC}"
}

# Function to sync feature parity
sync_feature_parity() {
    echo -e "\n${YELLOW}Checking feature parity...${NC}"
    
    cd "$SYNC_DIR"
    python3 sync_coordinator.py --check-parity
    
    if [ -f "parity_report.md" ]; then
        echo -e "${GREEN}Parity report generated${NC}"
        cat parity_report.md
    fi
}

# Function to generate update plan
generate_update_plan() {
    local update_description=$1
    
    cat > "$SYNC_DIR/update_plan_$TIMESTAMP.json" << EOF
{
  "timestamp": "$TIMESTAMP",
  "description": "$update_description",
  "ios_changes": [],
  "android_changes": [],
  "test_requirements": [],
  "rollback_plan": {
    "ios_branch": "main",
    "android_branch": "main"
  }
}
EOF
    
    echo -e "${GREEN}Update plan generated: update_plan_$TIMESTAMP.json${NC}"
}

# Main update workflow
main() {
    case $1 in
        "feature")
            echo "Adding new feature: $2"
            
            # Check git status
            check_git_status "$IOS_PROJECT" "iOS" || exit 1
            check_git_status "$ANDROID_PROJECT" "Android" || exit 1
            
            # Create feature branches
            branch_name="feature/$2_$TIMESTAMP"
            create_feature_branch "$branch_name"
            
            # Generate update plan
            generate_update_plan "Add feature: $2"
            
            # Apply updates (would be customized per feature)
            # update_ios "feature" "path/to/file" "changes"
            # update_android "feature" "path/to/file" "changes"
            
            # Run tests
            run_tests
            
            # Commit changes
            commit_changes "Add feature: $2"
            
            # Create PRs
            create_pull_requests "$branch_name" "Add feature: $2" "Synchronized cross-platform feature implementation"
            
            # Check final parity
            sync_feature_parity
            ;;
            
        "bugfix")
            echo "Applying bugfix: $2"
            
            branch_name="bugfix/$2_$TIMESTAMP"
            create_feature_branch "$branch_name"
            
            # Apply fixes
            # ...similar workflow
            ;;
            
        "sync")
            echo "Synchronizing platforms..."
            sync_feature_parity
            
            cd "$SYNC_DIR"
            python3 sync_coordinator.py --sync --auto-fix
            ;;
            
        "release")
            echo "Preparing release: $2"
            
            # Update version numbers
            ios_version=$2
            android_version_code=$(echo $2 | tr -d '.')
            
            # iOS version update
            cd "$IOS_PROJECT"
            /usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString $ios_version" HealthTracker/Info.plist
            
            # Android version update
            cd "$ANDROID_PROJECT"
            sed -i '' "s/versionName \".*\"/versionName \"$ios_version\"/" app/build.gradle.kts
            sed -i '' "s/versionCode .*/versionCode $android_version_code/" app/build.gradle.kts
            
            echo -e "${GREEN}Version updated to $2${NC}"
            ;;
            
        *)
            echo "Usage: $0 {feature|bugfix|sync|release} [name/version]"
            echo ""
            echo "Examples:"
            echo "  $0 feature user-authentication"
            echo "  $0 bugfix crash-on-launch"
            echo "  $0 sync"
            echo "  $0 release 1.2.0"
            exit 1
            ;;
    esac
    
    echo -e "\n${GREEN}Update automation complete!${NC}"
}

# Run main function with arguments
main "$@"