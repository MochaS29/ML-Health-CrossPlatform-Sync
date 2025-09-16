#!/usr/bin/env python3
"""
Real-time Cross-Platform Sync for ML Health
Watches for changes in either iOS or Android and automatically mirrors them
"""

import os
import sys
import time
import json
import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import subprocess
import re

class CrossPlatformSyncHandler(FileSystemEventHandler):
    def __init__(self, ios_path, android_path, sync_config):
        self.ios_path = Path(ios_path)
        self.android_path = Path(android_path)
        self.sync_config = sync_config
        self.last_sync = {}
        self.sync_queue = []
        
    def on_modified(self, event):
        if event.is_directory:
            return
            
        file_path = Path(event.src_path)
        
        # Skip certain files
        if self.should_skip_file(file_path):
            return
            
        # Determine platform and find corresponding file
        if str(self.ios_path) in str(file_path):
            self.handle_ios_change(file_path)
        elif str(self.android_path) in str(file_path):
            self.handle_android_change(file_path)
    
    def should_skip_file(self, file_path):
        """Check if file should be skipped"""
        skip_patterns = [
            '.git', '.build', 'build', '.gradle', 'DerivedData',
            '.DS_Store', '*.pbxproj', '*.xcworkspace', '*.lock'
        ]
        
        for pattern in skip_patterns:
            if pattern in str(file_path):
                return True
        return False
    
    def handle_ios_change(self, ios_file):
        """Handle iOS file change and mirror to Android"""
        relative_path = ios_file.relative_to(self.ios_path)
        
        # Find corresponding Android file
        android_file = self.find_android_equivalent(relative_path)
        
        if android_file:
            print(f"iOS change detected: {relative_path}")
            self.mirror_change_to_android(ios_file, android_file)
    
    def handle_android_change(self, android_file):
        """Handle Android file change and mirror to iOS"""
        relative_path = android_file.relative_to(self.android_path)
        
        # Find corresponding iOS file
        ios_file = self.find_ios_equivalent(relative_path)
        
        if ios_file:
            print(f"Android change detected: {relative_path}")
            self.mirror_change_to_ios(android_file, ios_file)
    
    def find_android_equivalent(self, ios_relative_path):
        """Find Android equivalent for iOS file"""
        path_str = str(ios_relative_path)
        
        # Model mappings
        if 'Models/' in path_str:
            if 'FoodEntry' in path_str or 'ExerciseEntry' in path_str:
                return self.android_path / 'app/src/main/java/com/mochasmindlab/mlhealth/data/entities/CoreEntities.kt'
            elif 'Goal' in path_str or 'UserProfile' in path_str:
                return self.android_path / 'app/src/main/java/com/mochasmindlab/mlhealth/data/models/Models.kt'
        
        # View mappings
        elif 'Views/' in path_str:
            view_name = path_str.split('/')[-1].replace('View.swift', '')
            return self.android_path / f'app/src/main/java/com/mochasmindlab/mlhealth/ui/screens/{view_name}Screen.kt'
        
        # Service mappings
        elif 'Services/' in path_str:
            service_name = path_str.split('/')[-1].replace('.swift', '')
            return self.android_path / f'app/src/main/java/com/mochasmindlab/mlhealth/services/{service_name}.kt'
        
        return None
    
    def find_ios_equivalent(self, android_relative_path):
        """Find iOS equivalent for Android file"""
        path_str = str(android_relative_path)
        
        # Model mappings
        if 'data/entities/' in path_str:
            return self.ios_path / 'HealthTracker/Models'
        elif 'data/models/' in path_str:
            return self.ios_path / 'HealthTracker/Models'
        
        # View mappings
        elif 'ui/screens/' in path_str:
            screen_name = path_str.split('/')[-1].replace('Screen.kt', '')
            return self.ios_path / f'HealthTracker/Views/{screen_name}View.swift'
        
        # Service mappings
        elif 'services/' in path_str:
            service_name = path_str.split('/')[-1].replace('.kt', '')
            return self.ios_path / f'HealthTracker/Services/{service_name}.swift'
        
        return None
    
    def mirror_change_to_android(self, ios_file, android_file):
        """Mirror iOS changes to Android"""
        try:
            # Read iOS content
            with open(ios_file, 'r') as f:
                ios_content = f.read()
            
            # Convert Swift to Kotlin (simplified - would use proper transpiler)
            kotlin_content = self.convert_swift_to_kotlin(ios_content)
            
            # Update Android file
            if android_file.exists():
                # Merge changes intelligently
                with open(android_file, 'r') as f:
                    existing_content = f.read()
                
                merged_content = self.merge_code_changes(existing_content, kotlin_content)
                
                with open(android_file, 'w') as f:
                    f.write(merged_content)
                
                print(f"  ✅ Mirrored to: {android_file.relative_to(self.android_path)}")
            else:
                # Create new file
                android_file.parent.mkdir(parents=True, exist_ok=True)
                with open(android_file, 'w') as f:
                    f.write(kotlin_content)
                
                print(f"  ✅ Created: {android_file.relative_to(self.android_path)}")
            
            # Log sync
            self.log_sync(ios_file, android_file, "ios_to_android")
            
        except Exception as e:
            print(f"  ❌ Error mirroring to Android: {e}")
    
    def mirror_change_to_ios(self, android_file, ios_file):
        """Mirror Android changes to iOS"""
        try:
            # Read Android content
            with open(android_file, 'r') as f:
                kotlin_content = f.read()
            
            # Convert Kotlin to Swift (simplified - would use proper transpiler)
            swift_content = self.convert_kotlin_to_swift(kotlin_content)
            
            # Update iOS file
            if ios_file.exists():
                # Merge changes intelligently
                with open(ios_file, 'r') as f:
                    existing_content = f.read()
                
                merged_content = self.merge_code_changes(existing_content, swift_content)
                
                with open(ios_file, 'w') as f:
                    f.write(merged_content)
                
                print(f"  ✅ Mirrored to: {ios_file.relative_to(self.ios_path)}")
            else:
                # Create new file
                ios_file.parent.mkdir(parents=True, exist_ok=True)
                with open(ios_file, 'w') as f:
                    f.write(swift_content)
                
                print(f"  ✅ Created: {ios_file.relative_to(self.ios_path)}")
            
            # Log sync
            self.log_sync(android_file, ios_file, "android_to_ios")
            
        except Exception as e:
            print(f"  ❌ Error mirroring to iOS: {e}")
    
    def convert_swift_to_kotlin(self, swift_code):
        """Convert Swift code to Kotlin (simplified converter)"""
        kotlin_code = swift_code
        
        # Basic type conversions
        conversions = {
            'let ': 'val ',
            'var ': 'var ',
            'func ': 'fun ',
            'String': 'String',
            'Int': 'Int',
            'Double': 'Double',
            'Bool': 'Boolean',
            'Date': 'Date',
            'UUID': 'UUID',
            'nil': 'null',
            'struct ': 'data class ',
            'protocol ': 'interface ',
            '@Published': '@State',
            '@StateObject': '@State',
            '@ObservedObject': '@State',
            'View {': 'Composable {',
        }
        
        for swift, kotlin in conversions.items():
            kotlin_code = kotlin_code.replace(swift, kotlin)
        
        return kotlin_code
    
    def convert_kotlin_to_swift(self, kotlin_code):
        """Convert Kotlin code to Swift (simplified converter)"""
        swift_code = kotlin_code
        
        # Basic type conversions
        conversions = {
            'val ': 'let ',
            'var ': 'var ',
            'fun ': 'func ',
            'Boolean': 'Bool',
            'null': 'nil',
            'data class ': 'struct ',
            'interface ': 'protocol ',
            '@Composable': '',
            'Modifier': '',
        }
        
        for kotlin, swift in conversions.items():
            swift_code = swift_code.replace(kotlin, swift)
        
        return swift_code
    
    def merge_code_changes(self, existing, new):
        """Merge code changes intelligently"""
        # In a real implementation, use AST parsing for proper merging
        # For now, return new content with a merge marker
        
        merge_marker = f"\n// === Auto-synced from other platform: {datetime.now().isoformat()} ===\n"
        
        if merge_marker in existing:
            # Replace previous sync
            parts = existing.split(merge_marker)
            return parts[0] + merge_marker + new
        else:
            # Append new sync
            return existing + merge_marker + new
    
    def log_sync(self, source_file, target_file, direction):
        """Log synchronization event"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "direction": direction,
            "source": str(source_file),
            "target": str(target_file),
            "hash": hashlib.md5(open(source_file, 'rb').read()).hexdigest()
        }
        
        log_file = Path(__file__).parent / "sync_log.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

class RealtimeSyncManager:
    def __init__(self):
        self.ios_path = Path("/Users/mocha/Development/iOS-Apps/HealthTracker")
        self.android_path = Path("/Users/mocha/Development/Android-Apps/MLHealthAndroid")
        self.sync_config = self.load_sync_config()
        
    def load_sync_config(self):
        """Load synchronization configuration"""
        config_file = Path(__file__).parent / "sync_config.json"
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            # Default configuration
            config = {
                "enabled": True,
                "auto_sync": True,
                "sync_interval": 5,
                "excluded_paths": [".git", "build", "DerivedData"],
                "sync_models": True,
                "sync_views": True,
                "sync_services": True,
                "sync_resources": True
            }
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            return config
    
    def start_watching(self):
        """Start watching both iOS and Android projects"""
        print("🚀 ML Health Real-time Cross-Platform Sync")
        print("=" * 50)
        print(f"iOS Project: {self.ios_path}")
        print(f"Android Project: {self.android_path}")
        print("=" * 50)
        
        # Create event handler
        event_handler = CrossPlatformSyncHandler(
            self.ios_path,
            self.android_path,
            self.sync_config
        )
        
        # Create observers
        ios_observer = Observer()
        ios_observer.schedule(event_handler, str(self.ios_path), recursive=True)
        
        android_observer = Observer()
        android_observer.schedule(event_handler, str(self.android_path), recursive=True)
        
        # Start observers
        ios_observer.start()
        android_observer.start()
        
        print("✅ Watching for changes...")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹ Stopping sync...")
            ios_observer.stop()
            android_observer.stop()
        
        ios_observer.join()
        android_observer.join()
        
        print("👋 Sync stopped")
    
    def run_initial_sync(self):
        """Run initial synchronization check"""
        print("Running initial sync check...")
        
        # Run sync coordinator
        subprocess.run([
            sys.executable,
            str(Path(__file__).parent / "sync_coordinator.py"),
            "--check-parity"
        ])
        
        print("Initial sync check complete\n")

def main():
    # Check if watchdog is installed
    try:
        import watchdog
    except ImportError:
        print("Installing required dependency: watchdog")
        subprocess.run([sys.executable, "-m", "pip", "install", "watchdog"])
        print("Please restart the script")
        sys.exit(1)
    
    manager = RealtimeSyncManager()
    
    # Run initial sync check
    manager.run_initial_sync()
    
    # Start watching
    manager.start_watching()

if __name__ == "__main__":
    main()