#!/usr/bin/env python3
"""
ML Health Cross-Platform Sync Coordinator
Ensures iOS and Android apps maintain feature parity and synchronized updates
"""

import os
import json
import hashlib
import difflib
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import yaml
import re

class MLHealthSyncCoordinator:
    def __init__(self):
        self.ios_path = Path(os.path.dirname(os.path.abspath(__file__))) / ".." / "ios-app"
        self.android_path = Path(os.path.dirname(os.path.abspath(__file__))) / ".." / "android-app"
        self.sync_config_path = Path("/Users/mocha/Development/CrossPlatform-Sync/MLHealthSync")
        self.sync_config_path.mkdir(parents=True, exist_ok=True)
        
        self.feature_map_file = self.sync_config_path / "feature_mapping.json"
        self.sync_log_file = self.sync_config_path / "sync_log.json"
        self.parity_report_file = self.sync_config_path / "parity_report.md"
        
        self.load_feature_mapping()
        self.load_sync_log()
    
    def load_feature_mapping(self):
        """Load or create feature mapping between iOS and Android"""
        if self.feature_map_file.exists():
            with open(self.feature_map_file, 'r') as f:
                self.feature_map = json.load(f)
        else:
            self.feature_map = self.create_initial_feature_mapping()
            self.save_feature_mapping()
    
    def create_initial_feature_mapping(self) -> Dict:
        """Create initial mapping between iOS and Android components"""
        return {
            "models": {
                "ios": {
                    "ExerciseEntry": "Models/ExerciseEntry.swift",
                    "FoodEntry": "Models/FoodEntry.swift",
                    "SupplementEntry": "Models/SupplementEntry.swift",
                    "WeightEntry": "Models/WeightEntry.swift",
                    "WaterEntry": "Models/WaterEntry.swift",
                    "CustomFood": "Models/CustomFood.swift",
                    "CustomRecipe": "Models/CustomRecipe.swift",
                    "MealPlan": "Models/MealPlan.swift",
                    "Goal": "Models/Goal.swift",
                    "UserProfile": "Models/UserProfile.swift"
                },
                "android": {
                    "ExerciseEntry": "data/entities/CoreEntities.kt",
                    "FoodEntry": "data/entities/CoreEntities.kt",
                    "SupplementEntry": "data/entities/CoreEntities.kt",
                    "WeightEntry": "data/entities/CoreEntities.kt",
                    "WaterEntry": "data/entities/CoreEntities.kt",
                    "CustomFood": "data/entities/CoreEntities.kt",
                    "CustomRecipe": "data/entities/CoreEntities.kt",
                    "MealPlan": "data/entities/CoreEntities.kt",
                    "Goal": "data/models/Models.kt",
                    "UserProfile": "data/models/Models.kt"
                }
            },
            "views": {
                "ios": {
                    "Dashboard": "Views/HybridDashboardView.swift",
                    "Diary": "Views/DiaryView.swift",
                    "FoodTracking": "Views/FoodTrackingView.swift",
                    "ExerciseTracking": "Views/ExerciseTrackingView.swift",
                    "WeightTracking": "Views/WeightTrackingView.swift",
                    "WaterTracking": "Views/WaterTrackingView.swift",
                    "SupplementTracking": "Views/EnhancedSupplementTrackingView.swift",
                    "MealPlanning": "Views/MealPlanning/EnhancedMealPlanningView.swift",
                    "Goals": "Views/Goals/GoalsView.swift",
                    "Profile": "Views/ProfileView.swift",
                    "Settings": "Views/MoreView.swift"
                },
                "android": {
                    "Dashboard": "ui/screens/DashboardScreen.kt",
                    "Diary": "ui/screens/DiaryScreen.kt",
                    "FoodTracking": "ui/screens/FoodTrackingScreen.kt",
                    "ExerciseTracking": "ui/screens/ExerciseTrackingScreen.kt",
                    "WeightTracking": "ui/screens/WeightTrackingScreen.kt",
                    "WaterTracking": "ui/screens/WaterTrackingScreen.kt",
                    "SupplementTracking": "ui/screens/SupplementTrackingScreen.kt",
                    "MealPlanning": "ui/screens/MealPlanningScreen.kt",
                    "Goals": "ui/screens/GoalsScreen.kt",
                    "Profile": "ui/screens/ProfileScreen.kt",
                    "Settings": "ui/screens/SettingsScreen.kt"
                }
            },
            "features": {
                "BarcodeScan": {
                    "ios": ["Views/BarcodeScannerView.swift", "Services/BarcodeService.swift"],
                    "android": ["ui/screens/BarcodeScanScreen.kt", "services/BarcodeService.kt"]
                },
                "AIInsights": {
                    "ios": ["Views/AllAIInsightsView.swift", "Services/AIService.swift"],
                    "android": ["ui/screens/AIInsightsScreen.kt", "services/AIService.kt"]
                },
                "Achievements": {
                    "ios": ["Services/AchievementManager.swift", "Views/CelebrationView.swift"],
                    "android": ["services/AchievementManager.kt", "ui/components/CelebrationView.kt"]
                },
                "IntermittentFasting": {
                    "ios": ["Views/IntermittentFastingView.swift", "Models/FastingSession.swift"],
                    "android": ["ui/screens/FastingScreen.kt", "data/models/FastingSession.kt"]
                },
                "RecipeImport": {
                    "ios": ["Views/ImportRecipeView.swift", "Services/RecipeImportService.swift"],
                    "android": ["ui/screens/RecipeImportScreen.kt", "services/RecipeImportService.kt"]
                }
            },
            "colors": {
                "ios": "Styles/Colors.swift",
                "android": "ui/theme/Color.kt"
            },
            "navigation": {
                "ios": "ContentView.swift",
                "android": "navigation/Navigation.kt"
            }
        }
    
    def save_feature_mapping(self):
        """Save feature mapping to disk"""
        with open(self.feature_map_file, 'w') as f:
            json.dump(self.feature_map, f, indent=2)
    
    def load_sync_log(self):
        """Load synchronization history"""
        if self.sync_log_file.exists():
            with open(self.sync_log_file, 'r') as f:
                self.sync_log = json.load(f)
        else:
            self.sync_log = []
    
    def save_sync_log(self):
        """Save synchronization log"""
        with open(self.sync_log_file, 'w') as f:
            json.dump(self.sync_log, f, indent=2)
    
    def analyze_feature_parity(self) -> Dict:
        """Analyze feature parity between iOS and Android"""
        parity_report = {
            "timestamp": datetime.now().isoformat(),
            "models": {"matched": [], "ios_only": [], "android_only": []},
            "views": {"matched": [], "ios_only": [], "android_only": []},
            "features": {"complete": [], "partial": [], "missing": []},
            "recommendations": []
        }
        
        # Check models
        for model_name, ios_path in self.feature_map["models"]["ios"].items():
            android_path = self.feature_map["models"]["android"].get(model_name)
            ios_file = self.ios_path / ios_path
            
            if android_path:
                android_file = self.android_path / android_path
                if ios_file.exists() and android_file.exists():
                    parity_report["models"]["matched"].append(model_name)
                elif ios_file.exists():
                    parity_report["models"]["ios_only"].append(model_name)
                    parity_report["recommendations"].append(
                        f"Implement {model_name} in Android at {android_path}"
                    )
            elif ios_file.exists():
                parity_report["models"]["ios_only"].append(model_name)
                parity_report["recommendations"].append(
                    f"Create Android equivalent for {model_name}"
                )
        
        # Check views
        for view_name, ios_path in self.feature_map["views"]["ios"].items():
            android_path = self.feature_map["views"]["android"].get(view_name)
            ios_file = self.ios_path / ios_path
            
            if android_path:
                android_file = self.android_path / android_path
                if ios_file.exists() and android_file.exists():
                    parity_report["views"]["matched"].append(view_name)
                elif ios_file.exists():
                    parity_report["views"]["ios_only"].append(view_name)
                    parity_report["recommendations"].append(
                        f"Implement {view_name} screen in Android"
                    )
        
        # Check features
        for feature_name, paths in self.feature_map["features"].items():
            ios_files_exist = all(
                (self.ios_path / path).exists() for path in paths["ios"]
            )
            android_files_exist = all(
                (self.android_path / path).exists() for path in paths.get("android", [])
            )
            
            if ios_files_exist and android_files_exist:
                parity_report["features"]["complete"].append(feature_name)
            elif ios_files_exist and not android_files_exist:
                parity_report["features"]["missing"].append(feature_name)
                parity_report["recommendations"].append(
                    f"Implement {feature_name} feature in Android"
                )
            elif ios_files_exist or android_files_exist:
                parity_report["features"]["partial"].append(feature_name)
        
        return parity_report
    
    def generate_parity_report(self):
        """Generate comprehensive parity report"""
        report = self.analyze_feature_parity()
        
        markdown_content = f"""# ML Health Cross-Platform Parity Report
Generated: {report['timestamp']}

## Summary
- **Models**: {len(report['models']['matched'])} matched, {len(report['models']['ios_only'])} iOS-only, {len(report['models']['android_only'])} Android-only
- **Views**: {len(report['views']['matched'])} matched, {len(report['views']['ios_only'])} iOS-only, {len(report['views']['android_only'])} Android-only
- **Features**: {len(report['features']['complete'])} complete, {len(report['features']['partial'])} partial, {len(report['features']['missing'])} missing

## Models Parity
### ✅ Matched Models
{chr(10).join('- ' + m for m in report['models']['matched'])}

### ⚠️ iOS-Only Models
{chr(10).join('- ' + m for m in report['models']['ios_only'])}

### ⚠️ Android-Only Models
{chr(10).join('- ' + m for m in report['models']['android_only'])}

## Views Parity
### ✅ Matched Views
{chr(10).join('- ' + v for v in report['views']['matched'])}

### ⚠️ iOS-Only Views
{chr(10).join('- ' + v for v in report['views']['ios_only'])}

### ⚠️ Android-Only Views
{chr(10).join('- ' + v for v in report['views']['android_only'])}

## Features Implementation
### ✅ Complete Features
{chr(10).join('- ' + f for f in report['features']['complete'])}

### ⚠️ Partial Features
{chr(10).join('- ' + f for f in report['features']['partial'])}

### ❌ Missing Features
{chr(10).join('- ' + f for f in report['features']['missing'])}

## Recommendations
{chr(10).join('- ' + r for r in report['recommendations'])}

## Sync Configuration
- iOS Path: `{self.ios_path}`
- Android Path: `{self.android_path}`
- Feature Mapping: `{self.feature_map_file}`
"""
        
        with open(self.parity_report_file, 'w') as f:
            f.write(markdown_content)
        
        print(f"Parity report generated: {self.parity_report_file}")
        return report
    
    def sync_color_schemes(self):
        """Synchronize color schemes between platforms"""
        ios_colors_file = self.ios_path / "Styles/Colors.swift"
        android_colors_file = self.android_path / "app/src/main/java/com/mochasmindlab/mlhealth/ui/theme/Color.kt"
        
        if not ios_colors_file.exists():
            print(f"iOS colors file not found: {ios_colors_file}")
            return
        
        # Extract colors from iOS
        ios_colors = self.extract_ios_colors(ios_colors_file)
        
        # Generate Android colors
        self.generate_android_colors(ios_colors, android_colors_file)
        
        print(f"Color schemes synchronized: {len(ios_colors)} colors")
    
    def extract_ios_colors(self, file_path: Path) -> Dict[str, str]:
        """Extract color definitions from iOS Swift file"""
        colors = {}
        with open(file_path, 'r') as f:
            content = f.read()
            
            # Match Color definitions
            pattern = r'static let (\w+) = Color\(hex: "([#\w]+)"\)'
            matches = re.findall(pattern, content)
            
            for name, hex_value in matches:
                colors[name] = hex_value
        
        return colors
    
    def generate_android_colors(self, colors: Dict[str, str], output_path: Path):
        """Generate Android color definitions from iOS colors"""
        kotlin_content = """package com.mochasmindlab.mlhealth.ui.theme

import androidx.compose.ui.graphics.Color

// Auto-generated from iOS color definitions
// Last sync: {timestamp}

""".format(timestamp=datetime.now().isoformat())
        
        for name, hex_value in colors.items():
            # Convert camelCase to PascalCase for Kotlin
            kotlin_name = name[0].upper() + name[1:] if name else name
            kotlin_content += f"val {kotlin_name} = Color(0xFF{hex_value.replace('#', '')})\n"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(kotlin_content)
    
    def create_sync_workflow(self):
        """Create GitHub Actions workflow for automated sync"""
        workflow_content = """name: ML Health Cross-Platform Sync

on:
  push:
    branches: [ main ]
    paths:
      - 'ios/**'
      - 'android/**'
  pull_request:
    branches: [ main ]

jobs:
  sync-check:
    runs-on: macos-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install pyyaml
    
    - name: Run sync coordinator
      run: |
        python sync_coordinator.py --check-parity
    
    - name: Upload parity report
      uses: actions/upload-artifact@v3
      with:
        name: parity-report
        path: parity_report.md
    
    - name: Comment PR with parity status
      if: github.event_name == 'pull_request'
      uses: actions/github-script@v6
      with:
        script: |
          const fs = require('fs');
          const report = fs.readFileSync('parity_report.md', 'utf8');
          github.rest.issues.createComment({
            issue_number: context.issue.number,
            owner: context.repo.owner,
            repo: context.repo.repo,
            body: report
          });
"""
        
        workflow_path = self.sync_config_path / ".github/workflows/sync.yml"
        workflow_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(workflow_path, 'w') as f:
            f.write(workflow_content)
        
        print(f"GitHub Actions workflow created: {workflow_path}")
    
    def generate_android_screen_from_ios(self, ios_view_name: str):
        """Generate Android Compose screen from iOS SwiftUI view"""
        ios_view_path = self.feature_map["views"]["ios"].get(ios_view_name)
        if not ios_view_path:
            print(f"iOS view {ios_view_name} not found in feature map")
            return
        
        ios_file = self.ios_path / ios_view_path
        if not ios_file.exists():
            print(f"iOS file not found: {ios_file}")
            return
        
        # Parse iOS view structure
        with open(ios_file, 'r') as f:
            ios_content = f.read()
        
        # Generate corresponding Android Compose code
        android_code = self.convert_swiftui_to_compose(ios_content, ios_view_name)
        
        # Save Android file
        android_path = self.feature_map["views"]["android"].get(ios_view_name)
        if android_path:
            android_file = self.android_path / "app/src/main/java/com/mochasmindlab/mlhealth" / android_path
            android_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(android_file, 'w') as f:
                f.write(android_code)
            
            print(f"Generated Android screen: {android_file}")
    
    def convert_swiftui_to_compose(self, swiftui_code: str, view_name: str) -> str:
        """Convert SwiftUI view to Jetpack Compose (simplified)"""
        # This is a simplified converter - in production, use a proper AST parser
        
        compose_template = """package com.mochasmindlab.mlhealth.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel

@Composable
fun {view_name}(
    modifier: Modifier = Modifier,
    viewModel: {view_name}ViewModel = hiltViewModel(),
    onNavigateBack: () -> Unit = {{}}
) {{
    // Auto-generated from iOS {view_name}
    // TODO: Implement view logic
    
    Scaffold(
        topBar = {{
            TopAppBar(
                title = {{ Text("{view_name}") }},
                navigationIcon = {{
                    IconButton(onClick = onNavigateBack) {{
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back")
                    }}
                }}
            )
        }}
    ) {{ paddingValues ->
        Column(
            modifier = modifier
                .fillMaxSize()
                .padding(paddingValues)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {{
            // TODO: Port view content from iOS
            Text("TODO: Implement {view_name}")
        }}
    }}
}}
""".format(view_name=view_name)
        
        return compose_template
    
    def run_sync(self, auto_fix: bool = False):
        """Run complete synchronization process"""
        print("Starting ML Health Cross-Platform Sync...")
        
        # Generate parity report
        report = self.generate_parity_report()
        
        # Sync color schemes
        self.sync_color_schemes()
        
        # Log sync operation
        self.sync_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": "sync",
            "report": report
        })
        self.save_sync_log()
        
        if auto_fix:
            print("\nAuto-fixing missing components...")
            for view in report["views"]["ios_only"]:
                print(f"Generating Android screen for {view}")
                self.generate_android_screen_from_ios(view)
        
        print("\nSync complete! Check parity_report.md for details.")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="ML Health Cross-Platform Sync Coordinator")
    parser.add_argument("--check-parity", action="store_true", help="Check feature parity only")
    parser.add_argument("--sync", action="store_true", help="Run full synchronization")
    parser.add_argument("--auto-fix", action="store_true", help="Auto-generate missing components")
    parser.add_argument("--setup-workflow", action="store_true", help="Set up GitHub Actions workflow")
    
    args = parser.parse_args()
    
    coordinator = MLHealthSyncCoordinator()
    
    if args.setup_workflow:
        coordinator.create_sync_workflow()
    elif args.check_parity:
        coordinator.generate_parity_report()
    elif args.sync:
        coordinator.run_sync(auto_fix=args.auto_fix)
    else:
        # Default action
        coordinator.run_sync(auto_fix=False)