"""Unit and Integration Tests for Taher Linux Control Center Services."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from control_center.services.system_monitor import SystemMonitorService
from control_center.services.battery_health import BatteryHealthService
from control_center.services.storage_analyzer import StorageAnalyzerService
from control_center.services.maintenance import SystemMaintenanceService
from control_center.services.backup_manager import BackupManagerService
from control_center.services.clipboard_service import ClipboardService
from control_center.services.app_launcher import AppLauncherService
from control_center.services.network_monitor import NetworkMonitorService

class TestServices(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="tlcc_test_")
        self.temp_path = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_01_system_monitor(self):
        service = SystemMonitorService()
        cpu = service.get_cpu_info()
        self.assertIn("overall_percent", cpu)
        self.assertGreaterEqual(cpu["core_count"], 1)

        mem = service.get_memory_info()
        self.assertIn("ram", mem)
        self.assertIn("swap", mem)
        self.assertGreater(mem["ram"]["total"], 0)

        disks = service.get_disk_info()
        self.assertIsInstance(disks, list)

        temp = service.get_cpu_temperature()
        # Temperature can be float or None depending on sensor access
        if temp is not None:
            self.assertGreater(temp, 0.0)

        uptime = service.get_uptime_string()
        self.assertTrue(len(uptime) > 0)

        procs = service.get_top_processes(limit=5)
        self.assertIsInstance(procs, list)
        self.assertGreater(len(procs), 0)

    def test_02_battery_health(self):
        service = BatteryHealthService()
        details = service.get_battery_details()
        self.assertIn("present", details)
        if details["present"]:
            self.assertIn("health_percent", details)
            self.assertGreater(details["health_percent"], 0.0)
            self.assertIn("model_name", details)
            recs = service.get_care_recommendations(details)
            self.assertGreater(len(recs), 0)

    def test_03_storage_analyzer(self):
        service = StorageAnalyzerService(target_dir=self.temp_path)
        overview = service.get_filesystem_overview()
        self.assertIn("total_bytes", overview)
        self.assertIn("free_bytes", overview)

        # Create dummy file
        test_file = self.temp_path / "big_test_file.bin"
        with open(test_file, "wb") as f:
            f.write(b"0" * (6 * 1024 * 1024)) # 6 MB

        largest = service.find_largest_items(search_dir=self.temp_path, limit=5)
        self.assertEqual(len(largest), 1)
        self.assertEqual(largest[0]["name"], "big_test_file.bin")

        candidates = service.scan_cleanup_candidates()
        self.assertIsInstance(candidates, list)

    def test_04_maintenance(self):
        service = SystemMaintenanceService()
        health_checks = service.check_system_health()
        self.assertIsInstance(health_checks, list)
        self.assertGreater(len(health_checks), 0)

        tasks = service.get_maintenance_tasks()
        self.assertGreater(len(tasks), 0)

        updates = service.check_updates()
        self.assertIn("apt", updates)

    def test_05_backup_manager(self):
        db_file = self.temp_path / "test_backups.db"
        service = BackupManagerService(db_path=db_file)

        # Create source files
        source_folder = self.temp_path / "docs"
        source_folder.mkdir()
        (source_folder / "file1.txt").write_text("Hello Taher Backup")
        (source_folder / "file2.txt").write_text("Testing backup manager integrity")

        dest_folder = self.temp_path / "dest"
        dest_folder.mkdir()

        # Create backup
        res = service.create_backup(
            source_paths=[str(source_folder)],
            destination_dir=str(dest_folder),
            backup_name="my_documents",
            fmt="tar.gz"
        )
        self.assertTrue(os.path.exists(res["backup_file"]))
        self.assertTrue(len(res["sha256"]) == 64)

        # List backups
        all_b = service.list_backups()
        self.assertEqual(len(all_b), 1)
        self.assertEqual(all_b[0]["name"], "my_documents")

        # Verify integrity
        v_res = service.verify_integrity(all_b[0]["id"])
        self.assertTrue(v_res["valid"])

        # Inspect archive
        entries = service.inspect_archive(res["backup_file"])
        self.assertIn("docs/file1.txt", [e.replace("\\", "/") for e in entries])

        # Restore
        restore_dest = self.temp_path / "restored"
        service.restore_backup(res["backup_file"], str(restore_dest))
        self.assertTrue((restore_dest / "docs" / "file1.txt").exists())

    def test_06_clipboard_service(self):
        db_file = self.temp_path / "test_clipboard.db"
        service = ClipboardService(db_path=db_file)

        # By default disabled
        self.assertFalse(service.is_enabled())
        entry_id = service.add_entry("Secret text")
        self.assertIsNone(entry_id)

        # Enable
        service.set_enabled(True)
        id1 = service.add_entry("First clip item")
        id2 = service.add_entry("Second clip item: https://zorin.com")
        self.assertIsNotNone(id1)
        self.assertIsNotNone(id2)

        # Search
        results = service.get_history(query="zorin")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], id2)

        # Delete entry
        del_ok = service.delete_entry(id1)
        self.assertTrue(del_ok)
        self.assertEqual(len(service.get_history()), 1)

        # Clear all
        service.clear_all_history()
        self.assertEqual(len(service.get_history()), 0)

    def test_07_app_launcher(self):
        fav_file = self.temp_path / "favorites.json"
        service = AppLauncherService(favorites_path=fav_file)

        apps = service.scan_applications()
        self.assertIsInstance(apps, list)

        # Toggle favorite
        service.toggle_favorite("dummy.desktop")
        self.assertTrue(service.is_favorite("dummy.desktop"))
        service.toggle_favorite("dummy.desktop")
        self.assertFalse(service.is_favorite("dummy.desktop"))

    def test_08_network_monitor(self):
        service = NetworkMonitorService()
        ifaces = service.get_interfaces()
        self.assertIsInstance(ifaces, list)
        self.assertGreater(len(ifaces), 0)

        metrics = service.get_realtime_metrics()
        self.assertIn("download_speed_kb", metrics)
        self.assertIn("upload_speed_kb", metrics)
        self.assertIn("session_download_mb", metrics)

if __name__ == '__main__':
    unittest.main()
