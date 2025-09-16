# ML Health Cross-Platform Synchronization System

## Overview
This system ensures perfect feature parity between the iOS (HealthTracker) and Android (MLHealthAndroid) versions of the ML Health app. Any change made to one platform is automatically mirrored to the other.

## Components

### 1. Sync Coordinator (`sync_coordinator.py`)
Main synchronization engine that:
- Analyzes feature parity between platforms
- Generates detailed parity reports
- Auto-generates missing components
- Synchronizes color schemes and resources

### 2. Real-time Sync (`realtime_sync.py`)
File watcher that:
- Monitors changes in both iOS and Android projects
- Automatically mirrors changes to the corresponding platform
- Converts Swift ↔ Kotlin code (basic transpilation)
- Maintains sync logs

### 3. Update Automation (`update_automation.sh`)
Automated update system that:
- Creates synchronized feature branches
- Applies updates to both platforms simultaneously
- Runs tests on both platforms
- Creates pull requests for review

## Quick Start

### Initial Setup
```bash
# Install dependencies
pip3 install watchdog pyyaml

# Check current parity status
./sync_coordinator.py --check-parity

# Run full synchronization
./sync_coordinator.py --sync --auto-fix
```

### Start Real-time Sync
```bash
# Start watching for changes
./realtime_sync.py

# This will monitor both projects and automatically mirror changes
```

### Apply Updates
```bash
# Add new feature to both platforms
./update_automation.sh feature user-authentication

# Apply bugfix to both platforms
./update_automation.sh bugfix crash-on-launch

# Prepare release
./update_automation.sh release 1.2.0
```

## Feature Mapping

The system maintains a comprehensive mapping between iOS and Android components:

### Models
| iOS | Android |
|-----|---------|
| `Models/FoodEntry.swift` | `data/entities/CoreEntities.kt` |
| `Models/ExerciseEntry.swift` | `data/entities/CoreEntities.kt` |
| `Models/Goal.swift` | `data/models/Models.kt` |
| `Models/UserProfile.swift` | `data/models/Models.kt` |

### Views/Screens
| iOS View | Android Screen |
|----------|----------------|
| `HybridDashboardView.swift` | `DashboardScreen.kt` |
| `DiaryView.swift` | `DiaryScreen.kt` |
| `FoodTrackingView.swift` | `FoodTrackingScreen.kt` |
| `ExerciseTrackingView.swift` | `ExerciseTrackingScreen.kt` |

### Services
| iOS Service | Android Service |
|-------------|-----------------|
| `AchievementManager.swift` | `AchievementManager.kt` |
| `BarcodeService.swift` | `BarcodeService.kt` |
| `AIService.swift` | `AIService.kt` |

## Synchronization Rules

1. **Model Changes**: When a Core Data model is modified in iOS, the corresponding Room entity in Android is updated
2. **View Changes**: SwiftUI view changes trigger updates to Jetpack Compose screens
3. **Color Scheme**: Color definitions are automatically synchronized
4. **Resources**: Images and assets are copied and converted as needed
5. **Business Logic**: Service and manager classes are kept in sync

## Workflow

### For New Features
1. Create feature in iOS first (primary platform)
2. Run `./sync_coordinator.py --sync --auto-fix`
3. Review and refine auto-generated Android code
4. Test on both platforms
5. Commit with synchronized changes

### For Bug Fixes
1. Fix bug on affected platform
2. Run real-time sync to mirror fix
3. Test on both platforms
4. Create synchronized pull requests

### For Releases
1. Run parity check: `./sync_coordinator.py --check-parity`
2. Fix any discrepancies
3. Update version: `./update_automation.sh release X.Y.Z`
4. Build and test both apps
5. Deploy simultaneously

## Configuration

Edit `sync_config.json` to customize:
```json
{
  "enabled": true,
  "auto_sync": true,
  "sync_interval": 5,
  "excluded_paths": [".git", "build", "DerivedData"],
  "sync_models": true,
  "sync_views": true,
  "sync_services": true,
  "sync_resources": true
}
```

## Reports

### Parity Report
Generated at `parity_report.md`, shows:
- Matched components ✅
- Platform-specific components ⚠️
- Missing components ❌
- Recommendations for achieving full parity

### Sync Log
Located at `sync_log.jsonl`, tracks:
- All synchronization events
- File changes and timestamps
- Source and target files
- Change hashes for verification

## CI/CD Integration

### GitHub Actions
The system includes a GitHub Actions workflow (`.github/workflows/sync.yml`) that:
- Runs parity checks on every PR
- Comments PR with parity status
- Blocks merge if parity is broken
- Auto-generates missing components (optional)

### Pre-commit Hook
Add to `.git/hooks/pre-commit`:
```bash
#!/bin/bash
python3 /path/to/sync_coordinator.py --check-parity
if [ $? -ne 0 ]; then
  echo "Parity check failed! Run sync before committing."
  exit 1
fi
```

## Troubleshooting

### Common Issues

1. **Files not syncing**
   - Check `sync_config.json` settings
   - Verify file paths in `feature_mapping.json`
   - Check sync logs for errors

2. **Code conversion errors**
   - Review transpilation rules
   - Manually adjust complex conversions
   - Use AST-based transpiler for production

3. **Merge conflicts**
   - Stop real-time sync
   - Resolve conflicts manually
   - Restart sync after resolution

## Best Practices

1. **Primary Platform First**: Develop new features on iOS first, then sync to Android
2. **Test Both**: Always test on both platforms before committing
3. **Review Generated Code**: Auto-generated code may need refinement
4. **Maintain Mapping**: Update `feature_mapping.json` when adding new components
5. **Regular Parity Checks**: Run parity reports weekly or before releases

## Advanced Features

### Custom Transpilation Rules
Add custom Swift ↔ Kotlin conversion rules in:
- `convert_swift_to_kotlin()` method
- `convert_kotlin_to_swift()` method

### Platform-Specific Code
Mark platform-specific code with comments:
```swift
// PLATFORM_SPECIFIC: iOS only
```
```kotlin
// PLATFORM_SPECIFIC: Android only
```

### Automated Testing
The system can trigger platform-specific tests:
- iOS: XCTest via `xcodebuild`
- Android: JUnit via `gradlew test`

## Support

For issues or questions:
1. Check sync logs for detailed error information
2. Run parity report to identify discrepancies
3. Review feature mapping for correct file associations

## License

This synchronization system is part of the ML Health project and follows the same licensing terms.