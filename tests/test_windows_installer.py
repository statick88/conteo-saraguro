from pathlib import Path
import unittest


class WindowsInstallerTests(unittest.TestCase):
    def test_installer_is_profile_scoped_and_creates_local_secret(self):
        script = (Path(__file__).parents[1] / "installers" / "windows" / "install.ps1").read_text()
        self.assertIn("saraguro", script)
        self.assertIn("Docker Desktop", script)
        self.assertIn("CONTEO_DB_PASSWORD", script)
        self.assertIn("CONTEO_SESSION_SECRET", script)
        self.assertIn("CONTEO_BOOTSTRAP_ADMIN_USERNAME", script)
        self.assertIn("CONTEO_BOOTSTRAP_ADMIN_PASSWORD", script)
        self.assertIn("docker compose", script)
        self.assertIn("$env:LOCALAPPDATA", script)


if __name__ == "__main__":
    unittest.main()
